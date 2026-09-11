"""
Extraccion de rasgos de vaina sobre el conjunto balanceado.

    python scripts/procesar_vainas.py
    python scripts/procesar_vainas.py --limite 20     (prueba)

Reanudable: si se interrumpe, al relanzarlo continua con las pendientes.
Sustituye a la corrida anterior, hecha con segmentacion por color verde que
introducia sesgo por madurez.
"""
import argparse
import csv
import os
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
for sub in ["color_calibration", "features", "segmentation", "labeling/general"]:
    p = RAIZ / "src" / sub
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

import calibracion as cal
import efourier
import rasgos_vaina as rv
import segmentar_vaina as sv

METADATA = RAIZ / "metadata"
CARPETA_DE = {"vainas": RAIZ / "vainas", "hojas": RAIZ / "hojas",
              "flores": RAIZ / "flores",
              "recuperadas": RAIZ / "pendientes_clasificar",
              "pendientes_clasificar": RAIZ / "pendientes_clasificar"}


def indexar_cr3():
    idx = {}
    for base in [RAIZ, Path(r"D:\OneDrive - CGIAR\FOTOS CLITORIA")]:
        if base.exists():
            for p in base.rglob("*.CR3"):
                idx.setdefault(p.stem, p)
    return idx


def esta_dentro(rect, x, y, w, h, margen=12):
    if rect is None:
        return False
    X, Y, W, H = rect
    return (x > X-margen and y > Y-margen and x+w < X+W+margen and y+h < Y+H+margen)


def bbox_colorchecker(rgb, sat_min=40, lleno_min=0.70,
                      aspecto=(0.40, 0.70), cierre=25):
    """Cierre de 25 px: con 45 la carta se fusiona con la hoja cuando esta
    queda cerca (aspecto del contorno 1.24-1.27 en vez de 0.51); con 15 o 9
    la carta se fragmenta y ningun trozo pasa el filtro de area.
    Medido en 18 fotos: 25 da 18/18, los otros valores 15/18."""
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 1] > 90) | (hsv[..., 2] < 70)).astype(np.uint8)*255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((cierre, cierre), np.uint8))
    ct, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cands = []
    for c in ct:
        area = cv2.contourArea(c)
        if area < 8000:
            continue
        x, y, w, h = cv2.boundingRect(c)
        s = float(np.median(cv2.cvtColor(rgb[y:y+h, x:x+w],
                                         cv2.COLOR_RGB2HSV)[..., 1]))
        if (s >= sat_min and area/(w*h) >= lleno_min
                and aspecto[0] <= w/max(1, h) <= aspecto[1]):
            cands.append((area, (x, y, w, h)))
    return max(cands, key=lambda t: t[0])[1] if cands else None


def mascara_cuadro(rgb, bbox_cc):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 2] > 195) & (hsv[..., 1] < 42)).astype(np.uint8)*255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    ct, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cands = []
    for c in ct:
        area = cv2.contourArea(c)
        if area < 2000:
            continue
        x, y, w, h = cv2.boundingRect(c)
        if esta_dentro(bbox_cc, x, y, w, h):
            continue
                # 'lleno' = area / area del bounding box. Un cuadrado ROTADO deja
        # esquinas vacias en su bbox: a ~15 grados baja a 0.79 y se descartaba
        # el cuadro real. El aspecto discrimina mejor (0.98 vs 0.52 del
        # candidato falso), asi que se relaja el lleno y se aprieta el aspecto.
        if min(w, h)/max(w, h) > 0.80 and area/(w*h) > 0.68:
            cands.append((area, c))
    return max(cands, key=lambda t: t[0])[1] if cands else None


def grupo_denso(cent, areas, factor=1.9):
    lado = np.sqrt(np.median(areas))
    d = np.linalg.norm(cent[:, None, :] - cent[None, :, :], axis=2)
    ady = d < factor*lado
    n = len(cent); visto = np.zeros(n, bool); grupos = []
    for i in range(n):
        if visto[i]:
            continue
        pila, g = [i], []; visto[i] = True
        while pila:
            j = pila.pop(); g.append(j)
            for k in np.nonzero(ady[j] & ~visto)[0]:
                visto[k] = True; pila.append(k)
        grupos.append(g)
    return max(grupos, key=len)


def parches_planos(rgb, umbral_grad=25):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    mag = cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0, 3),
                        cv2.Sobel(g, cv2.CV_32F, 0, 1, 3))
    plano = cv2.erode((mag < umbral_grad).astype(np.uint8)*255,
                      np.ones((7, 7), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(plano, 8)
    if n < 20:
        return None, None
    cand = []
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        w, h = st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT]
        if w == 0 or h == 0 or min(w, h)/max(w, h) < 0.35:
            continue
        cand.append((a, cen[i], i))
    if len(cand) < 20:
        return None, None
    cand.sort(key=lambda t: -t[0])
    med = np.median([a for a, _, _ in cand[:40]])
    cand = [t for t in cand if 0.35*med < t[0] < 2.5*med][:34]
    if len(cand) < 20:
        return None, None
    cent = np.array([c for _, c, _ in cand]); areas = np.array([a for a, _, _ in cand])
    keep = grupo_denso(cent, areas)
    return cent[keep], [lab == cand[i][2] for i in keep]


def ajustar_rejilla(cent):
    p = cent - cent.mean(0)
    u = np.linalg.svd(p, full_matrices=False)[2]
    a, b = p @ u[0], p @ u[1]
    if np.ptp(a) < np.ptp(b):
        u = u[::-1]; a, b = b, a
    return (np.round((a-a.min())/(np.ptp(a)/5)).astype(int),
            np.round((b-b.min())/(np.ptp(b)/3)).astype(int))


def parches_referencia(lin, vis):
    cent, masks = parches_planos(vis)
    if cent is None:
        return None
    ia, ib = ajustar_rejilla(cent)
    obs = np.array([np.median(lin[m], axis=0) for m in masks])
    sat = obs.max(1) - obs.min(1); lum = obs.mean(1)
    med = {f: np.median(sat[ib == f]) for f in sorted(set(ib.tolist()))}
    idx = cal.indices_referencia(ia, ib, lum, min(med, key=med.get))
    if idx is None:
        return None
    ok = idx >= 0
    return (obs[ok], idx[ok]) if ok.sum() >= 12 else None


def procesar(ruta_cr3, ruta_mascara=None):
    """Rasgos de hoja completa. NO se extraen rasgos del foliolo terminal:
    dependen de separar foliolos, que resulto fragil (8 de 9 hojas con fusion
    no detectada) y requeriria una referencia manual para calibrar. El area
    foliar sale directa de la mascara, que si esta validada.
    'n_foliolos' se conserva como dato con su aviso, pero no deriva nada."""
    lin, vis = rv.leer_raw_par(ruta_cr3)
    bb = bbox_colorchecker(vis)
    if bb is None:
        return None, "sin carta de color"
    cuadro = mascara_cuadro(vis, bb)
    if cuadro is None:
        return None, "sin cuadro de escala"
    (_, _), (wq, hq), _ = cv2.minAreaRect(cuadro)
    px_mm = ((wq + hq) / 2) / 10.0

    m, info = mascara_hoja(vis, bb, cuadro, px_mm)
    if m is None:
        return None, "sin mascara"
    cts = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    if not cts:
        return None, "sin contorno"

    # Sobre TODOS los componentes: usar solo el mayor daba bbox imposibles
    # (31.5x8.2 mm con 434 mm2 de area) cuando la hoja quedaba partida.
    pts = np.vstack([c.reshape(-1, 2) for c in cts]).reshape(-1, 1, 2)
    hull = cv2.convexHull(pts)
    (_, _), (w_, h_), _ = cv2.minAreaRect(pts)
    A = float((m > 0).sum())
    P = float(sum(cv2.arcLength(c, True) for c in cts))

    fol = separar_foliolos(m, px_mm)
    sols = []
    for f in fol:
        hh = cv2.convexHull(f["cont"])
        sols.append(cv2.contourArea(f["cont"])/max(1e-6, cv2.contourArea(hh)))

    d = {"px_por_mm": px_mm,
         "n_componentes": len(cts),
         "toca_borde": int(info["toca_borde"]),
         "area_mm2": A/px_mm**2,
         "perimetro_mm": P/px_mm,
         "largo_bbox_mm": max(w_, h_)/px_mm,
         "ancho_bbox_mm": min(w_, h_)/px_mm,
         "razon_bbox": max(w_, h_)/max(1e-6, min(w_, h_)),
         "area_hull_mm2": cv2.contourArea(hull)/px_mm**2,
         # Solidez de hoja compuesta: descriptor de ARQUITECTURA, mide cuanto
         # encierra el casco convexo frente al limbo real
         "solidez": A/max(1e-6, cv2.contourArea(hull)),
         "circularidad": 4*np.pi*A/max(1e-6, P**2),
         "n_foliolos": len(fol),
         "sol_min_foliolo": min(sols) if sols else float("nan"),
         }
    try:
        c_may = max(cts, key=cv2.contourArea)
        coef = efourier.efd(c_may.reshape(-1, 2).astype(float), n=10)
        for k in range(10):
            for j, nom in enumerate("abcd"):
                d[f"efd_{nom}{k+1}"] = coef[k, j]
    except Exception:
        pass

    pr = parches_referencia(lin, vis)
    if pr is None:
        return None, "sin parches de la carta"
    obs, idx = pr
    pos = np.where(idx == rv.IDX_FOLIAGE)[0]
    if not len(pos):
        return None, "sin parche foliage"
    fac = cal.a_lineal(cal.REFERENCIA[rv.IDX_FOLIAGE]) / np.maximum(
        obs[pos[0]], 1e-9)
    me = cv2.erode(m, np.ones((7, 7), np.uint8))
    usar = me if (me > 0).sum() > 500 else m
    d.update(rv.indices_color(cal.a_srgb(lin[usar > 0] * fac)))

    # Avisos independientes, para poder filtrarlos por separado.
    # El numero par de foliolos indica fusion: verificado contra conteo
    # manual en 9 hojas, los valores reales eran siempre 5 o 7.
    avisos = []
    if len(fol) % 2 == 0:
        avisos.append(f"PAR:{len(fol)}")
    if sols and min(sols) < 0.90:
        avisos.append(f"SOLIDEZ:{min(sols):.2f}")
    if info["toca_borde"]:
        avisos.append("BORDE")
    d["aviso"] = "; ".join(avisos)

    if ruta_mascara:
        Image.fromarray(m).save(ruta_mascara)
    return d, None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, default=0)
    args = ap.parse_args()

    salida = RAIZ / "results" / "tables" / "rasgos_vainas.csv"
    salida.parent.mkdir(parents=True, exist_ok=True)
    mascaras = RAIZ / "data" / "interim" / "mascaras"
    mascaras.mkdir(parents=True, exist_ok=True)

    with open(METADATA / "conjunto_balanceado.csv", encoding="utf-8") as fh:
        conjunto = [r for r in csv.DictReader(fh) if r["organo"] == "vaina"]

    hechas = set()
    if salida.exists():
        with open(salida, encoding="utf-8") as fh:
            hechas = {r["nombre_estandarizado"] for r in csv.DictReader(fh)}
    pend = [r for r in conjunto if r["nombre_estandarizado"] not in hechas]
    if args.limite:
        pend = pend[:args.limite]
    print(f"Total {len(conjunto)} | hechas {len(hechas)} | pendientes {len(pend)}")
    if not pend:
        print("Nada que hacer."); return

    cr3 = indexar_cr3()
    print(f"CR3 indexados: {len(cr3)}\n")

    t0 = time.time()
    campos = None
    w = None
    with open(salida, "a", newline="", encoding="utf-8") as fh:
        for i, r in enumerate(pend, 1):
            fila = {k: r[k] for k in ["nombre_estandarizado", "accesion", "organo",
                                      "rep", "archivo_original", "surco", "celda",
                                      "es_duplicado"]}
            fila.update(estado="OK", nota="")
            p = cr3.get(r["archivo_original"].replace(".JPG", ""))
            if p is None:
                fila.update(estado="ERROR", nota="sin CR3")
                d = {}
            else:
                try:
                    d, err = procesar(
                        p, mascaras / f"{r['nombre_estandarizado'].replace('.JPG','.png')}")
                except Exception as e:
                    d, err = None, f"{type(e).__name__}: {e}"[:150]
                if d is None:
                    fila.update(estado="ERROR", nota=err); d = {}
                elif d.get("aviso"):
                    fila.update(estado="REVISAR", nota=d["aviso"])
            fila.update(d)
            if w is None:
                campos = list(fila.keys())
                w = csv.DictWriter(fh, fieldnames=campos)
                if not hechas:
                    w.writeheader()
            w.writerow({k: fila.get(k, "") for k in campos})
            fh.flush(); os.fsync(fh.fileno())
            if i % 25 == 0 or i == len(pend):
                s = time.time() - t0
                print(f"  {i}/{len(pend)}   {s/i:.1f} s/foto   "
                      f"faltan ~{s/i*(len(pend)-i)/60:.0f} min")

    with open(salida, encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    print(f"\nGuardado: {salida}   ({len(filas)} filas)")
    print("\nESTADO")
    for e, n in Counter(f["estado"] for f in filas).most_common():
        print(f"  {e:10} {n:>4}")
    for f in filas:
        if f["estado"] != "OK":
            print(f"    {f['nombre_estandarizado']}: {f['nota']}")


if __name__ == "__main__":
    main()