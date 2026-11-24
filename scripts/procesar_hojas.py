"""
Extraccion de rasgos de hoja sobre el conjunto balanceado.

    python scripts/procesar_hojas.py
    python scripts/procesar_hojas.py --limite 20

Reanudable: si se interrumpe, al relanzarlo continua con las pendientes.

DECISIONES Y EVIDENCIA (ver notebook 07)

1. La carta se identifica por GEOMETRIA. En fotos de hoja grande el contorno
   mayor es la HOJA (area 324.481 frente a 145.733 de la carta), y la hoja
   tambien supera el umbral de saturacion. Medido en 40 fotos: carta lleno
   0.75-0.83 y aspecto 0.50-0.54 (siempre vertical); hoja lleno 0.49-0.63 y
   aspecto 1.22-1.37.

2. Banda de busqueda con margen del 1.2%, no del 4% como en vainas: la hoja
   es mucho mas ancha y el margen mayor cortaba foliolos.

3. Umbrales HSB del macro de ImageJ validado por el usuario. El filtro "stop"
   en Hue INVIERTE ese canal: el tono aceptado es 0-152.

4. Se conservan TODOS los componentes, no solo el mayor. El raquis es rojizo
   y en algunas fotos no pasa el umbral: la hoja se parte y quedarse con el
   mayor perdia foliolos (CIAT32160 alternaba entre 228 y 1323 mm2).

5. Cierre morfologico de 1.0 mm. Con 2.5 y 4.0 mm aparecen artefactos
   rectangulares entre foliolos que inflan el area hasta un 14%.

6. binary_fill_holes solo en huecos pequenos (<2% del area): el relleno
   completo mete el espacio ENTRE foliolos como si fuera limbo.

7. El foliolo terminal se identifica por su posicion respecto al EJE del
   raquis: los laterales van en pares enfrentados a ambos lados y el terminal
   es el unico sobre el eje. Medido: terminal a 0-3 mm, laterales a 7-15 mm.
"""
import argparse
import csv
import os
import sys
import time
from collections import Counter
from pathlib import Path
import traceback
import numpy as np
import cv2
from PIL import Image
from scipy.ndimage import binary_fill_holes

RAIZ = Path(__file__).resolve().parent.parent
for sub in ["color_calibration", "features", "segmentation"]:
    p = RAIZ / "src" / sub
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

import calibracion as cal
import efourier
import rasgos_vaina as rv

METADATA = RAIZ / "metadata"

IJ_H = (0, 152)
IJ_S = (44, 247)
IJ_B = (35, 212)
# El cuadro de calibracion mide 2 x 2 cm. Los parametros se ajustaron con la
# escala de 1 cm, asi que en milimetros reales valen el doble (longitudes) o
# el cuadruple (areas). Con estos valores la segmentacion es identica en
# pixeles a la validada.
LADO_CUADRO_MM = 20.0
CIERRE_MM = 2.0
APERTURA_MM = 4.0
AREA_MIN_FOL = 60.0
D_EJE_MAX = 8.0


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


# Aspecto hasta 0.80, no 0.70: las 5 fotos de CIAT17768 tienen la carta con
# aspecto 0.71-0.72 y quedaban rechazadas por dos centesimas. La hoja da
# 1.22-1.37, asi que 0.80 sigue separando con margen.
CIERRES_CARTA = [25, 19, 15, 11, 9, 7]


def bbox_colorchecker(rgb, sat_min=40, lleno_min=0.70,
                      aspecto=(0.40, 0.80), cierres=CIERRES_CARTA):
    """Cierre adaptativo: se prueban de mayor a menor y se toma el primero
    que produce un candidato valido.

    Un cierre grande une los parches de la carta entre si, pero si la hoja
    queda cerca tambien la engancha y el contorno abarca ambas (aspecto
    1.01-1.42 en vez de 0.50-0.57). Uno pequeno evita la fusion pero puede
    fragmentar la carta. Cada foto necesita el suyo.

    Medido: con 25 fijo fallaban 18 de 675; con el adaptativo se recuperan 15
    y las que ya funcionaban resuelven todas en el primer intento (30/30 con
    cierre 25), asi que el coste extra recae solo en las problematicas.
    """
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    base = ((hsv[..., 1] > 90) | (hsv[..., 2] < 70)).astype(np.uint8)*255
    for cc in cierres:
        m = cv2.morphologyEx(base, cv2.MORPH_CLOSE, np.ones((cc, cc), np.uint8))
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
        if cands:
            return max(cands, key=lambda t: t[0])[1]
    return None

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
    cent = np.array([c for _, c, _ in cand])
    areas = np.array([a for a, _, _ in cand])
    keep = grupo_denso(cent, areas)
    return cent[keep], [lab == cand[i][2] for i in keep]


def ajustar_rejilla(cent):
    p = cent - cent.mean(0)
    u = np.linalg.svd(p, full_matrices=False)[2]
    a, b = p @ u[0], p @ u[1]
    if np.ptp(a) < np.ptp(b):
        a, b = b, a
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


def banda_hoja(rgb, bbox_cc, cuadro, margen=0.012):
    H, W = rgb.shape[:2]
    x0, x1 = 0, W
    if bbox_cc is not None:
        x, y, w, h = bbox_cc
        x0, x1 = (max(x0, x+w), x1) if x+w/2 < W/2 else (x0, min(x1, x))
    if cuadro is not None:
        xq, yq, wq, hq = cv2.boundingRect(cuadro)
        x0, x1 = (max(x0, xq+wq), x1) if xq+wq/2 < W/2 else (x0, min(x1, xq))
    m = int(W*margen)
    return max(0, x0+m), min(W, x1-m)


def rellenar_pequenos(m, frac_max=0.02):
    lleno = binary_fill_holes(m > 0).astype(np.uint8)*255
    huecos = cv2.subtract(lleno, m)
    if huecos.max() == 0:
        return m
    n, lc, st, _ = cv2.connectedComponentsWithStats(huecos, 8)
    area_obj = (m > 0).sum()
    out = m.copy()
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < frac_max*area_obj:
            out[lc == i] = 255
    return out


def mascara_hoja(rgb, bbox_cc, cuadro, px_mm, area_min_mm2=AREA_MIN_FOL):
    x0, x1 = banda_hoja(rgb, bbox_cc, cuadro)
    if x1 - x0 < 80:
        return None, {}
    hsv = cv2.cvtColor(rgb[:, x0:x1], cv2.COLOR_RGB2HSV)
    H = hsv[..., 0].astype(float)*255/179
    S = hsv[..., 1].astype(float)
    B = hsv[..., 2].astype(float)
    m = ((H >= IJ_H[0]) & (H <= IJ_H[1]) & (S >= IJ_S[0]) & (S <= IJ_S[1]) &
         (B >= IJ_B[0]) & (B <= IJ_B[1])).astype(np.uint8)*255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    kk = max(3, int(CIERRE_MM*px_mm)) | 1
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((kk, kk), np.uint8))
    n, lc, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return None, {}
    amin = area_min_mm2 * px_mm**2
    piezas = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= amin]
    if not piezas:
        return None, {}
    out = np.zeros(m.shape, np.uint8)
    for i in piezas:
        out[lc == i] = 255
    full = np.zeros(rgb.shape[:2], np.uint8)
    full[:, x0:x1] = out
    full = rellenar_pequenos(full)
    col = np.nonzero(full.any(axis=0))[0]
    return full, {"n_comp": len(piezas),
                  "toca_borde": bool(col.min() <= x0+2 or col.max() >= x1-2)}


def separar_foliolos(m, px_mm, apertura_mm=APERTURA_MM,
                     area_min_mm2=AREA_MIN_FOL):
    """Rompe el raquis con una apertura en mm: mide ~1-2 mm de ancho y los
    foliolos 15-30. No depende de si el raquis se capturo o no."""
    kk = max(3, int(apertura_mm*px_mm)) | 1
    er = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((kk, kk), np.uint8))
    n, lc, st, cen = cv2.connectedComponentsWithStats(er, 8)
    amin = area_min_mm2 * px_mm**2
    fol = []
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < amin:
            continue
        pieza = cv2.bitwise_and(
            cv2.dilate((lc == i).astype(np.uint8)*255,
                       np.ones((kk, kk), np.uint8)), m)
        ct = cv2.findContours(pieza, cv2.RETR_EXTERNAL,
                              cv2.CHAIN_APPROX_SIMPLE)[0]
        if not ct:
            continue
        c = max(ct, key=cv2.contourArea)
        (_, _), (w_, h_), _ = cv2.minAreaRect(c)
        fol.append({"mask": pieza, "cont": c, "centro": cen[i],
                    "area_mm2": cv2.contourArea(c)/px_mm**2,
                    "largo_mm": max(w_, h_)/px_mm,
                    "ancho_mm": min(w_, h_)/px_mm})
    fol.sort(key=lambda d: -d["area_mm2"])
    return fol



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
    px_mm = ((wq + hq) / 2) / LADO_CUADRO_MM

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

    # n_foliolos NO es fiable: subestima sistematicamente (14 hojas dan 1 y
    # 49 dan 2, imposible en Clitoria; el 21% da 4, por encima de 3 y de 7).
    # Verificado que NO afecta a los demas rasgos: corr(n_foliolos, area) =
    # -0.013 y las mascaras son correctas en inspeccion visual. Se conserva
    # como diagnostico, no como rasgo, y ya no genera aviso.
    avisos = []
    if info["toca_borde"]:
        avisos.append("BORDE")
    if d["solidez"] < 0.35 or d["solidez"] > 0.85:
        avisos.append(f"SOLIDEZ_HOJA:{d['solidez']:.2f}")
    d["aviso"] = "; ".join(avisos)

    
    if ruta_mascara:
        Image.fromarray(m).save(ruta_mascara)
    return d, None

    if ruta_mascara:
        Image.fromarray(m).save(ruta_mascara)
    return d, None


def main():

    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, default=0)
    args = ap.parse_args()

    salida = RAIZ / "results" / "tables" / "rasgos_hojas.csv"
    salida.parent.mkdir(parents=True, exist_ok=True)
    mascaras = RAIZ / "data" / "interim" / "mascaras_hojas"
    mascaras.mkdir(parents=True, exist_ok=True)

    with open(METADATA / "conjunto_balanceado.csv", encoding="utf-8") as fh:
        conjunto = [r for r in csv.DictReader(fh) if r["organo"] == "hoja"]

    hechas = set()
    if salida.exists():
        with open(salida, encoding="utf-8") as fh:
            hechas = {r["nombre_estandarizado"] for r in csv.DictReader(fh)}
    pend = [r for r in conjunto if r["nombre_estandarizado"] not in hechas]
    if args.limite:
        pend = pend[:args.limite]
    print(f"Total {len(conjunto)} | hechas {len(hechas)} | pendientes {len(pend)}")
    if not pend:
        print("Nada que hacer.")
        return

    cr3 = indexar_cr3()
    print(f"CR3 indexados: {len(cr3)}\n")

    t0 = time.time()
    campos, w = None, None
    with open(salida, "a", newline="", encoding="utf-8") as fh:
        for i, r in enumerate(pend, 1):
            fila = {k: r[k] for k in ["nombre_estandarizado", "accesion",
                                      "organo", "rep", "archivo_original",
                                      "surco", "celda", "es_duplicado"]}
            fila.update(estado="OK", nota="")
            p = cr3.get(r["archivo_original"].replace(".JPG", ""))
            if p is None:
                fila.update(estado="ERROR", nota="sin CR3")
                d = {}
            else:
                nom_m = r["nombre_estandarizado"].replace(".JPG", ".png")
                try:
                    d, err = procesar(p, mascaras / nom_m)
                except Exception as e:
                    # Se registra la LINEA del fallo: un TypeError sin
                    # contexto no dice que funcion lo produjo.
                    tb = traceback.format_exc().strip().splitlines()
                    ln = [x for x in tb if "procesar_hojas.py" in x]
                    donde = ln[-1].split(",")[1].strip() if ln else "?"
                    d, err = None, f"{type(e).__name__} en {donde}: {e}"[:150]
                if d is None:
                    fila.update(estado="ERROR", nota=err)
                    d = {}
                elif d.get("aviso"):
                    fila.update(estado="REVISAR", nota=d["aviso"])
            fila.update(d)
            if w is None:
                campos = list(fila.keys())
                w = csv.DictWriter(fh, fieldnames=campos)
                if not hechas:
                    w.writeheader()
            w.writerow({k: fila.get(k, "") for k in campos})
            fh.flush()
            os.fsync(fh.fileno())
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
    print("\nERRORES")
    for a, n in Counter(f["nota"] for f in filas
                        if f["estado"] == "ERROR").most_common():
        print(f"  {n:>4}  {a}")
    print("\nAVISOS (agrupados)")
    tipos = Counter()
    for f in filas:
        if f["estado"] != "REVISAR":
            continue
        for t in ["PAR", "SOLIDEZ", "BORDE"]:
            if t in f["nota"]:
                tipos[t] += 1
    for t, n in tipos.most_common():
        print(f"  {n:>4}  {t}")


if __name__ == "__main__":
    main()