"""
Extraccion de rasgos de vaina sobre el conjunto balanceado.

    python scripts/procesar_vainas.py
    python scripts/procesar_vainas.py --limite 20

Reanudable: si se interrumpe, al relanzarlo continua con las pendientes.

DECISIONES Y EVIDENCIA (ver notebooks 05 y 06)

1. Segmentacion por diferencia con el fondo dentro de la banda entre la carta
   y el cuadro, con el umbral elegido por foto en el gradiente maximo del
   contorno: el halo de penumbra es una transicion suave y el borde del
   tejido un salto brusco. Implementada en src/segmentation/segmentar_vaina.

2. Escala por el cuadro de calibracion de cada foto. EL CUADRO MIDE 2 x 2 cm
   (confirmado fisicamente). Al inicio se supuso 1 cm y todas las medidas
   quedaban a la mitad. Validado frente a calibrador: pendiente del largo de
   vaina 0.97 con r = 0.93 por accesion.

3. Color por cociente al parche foliage de la carta, sobre RAW lineal.

4. Deteccion del cuadro: aspecto > 0.80 y lleno > 0.68. Un cuadrado rotado
   deja esquinas vacias en su caja: con lleno > 0.80 se perdia CIAT17365.
"""
import argparse
import csv
import os
import sys
import time
import traceback
from collections import Counter
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
for sub in ["color_calibration", "features", "segmentation"]:
    p = RAIZ / "src" / sub
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

import calibracion as cal
import efourier
import rasgos_vaina as rv
import segmentar_vaina as sv

METADATA = RAIZ / "metadata"

# El cuadro de calibracion mide 2 x 2 cm (confirmado fisicamente).
LADO_CUADRO_MM = 20.0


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
    return (x > X-margen and y > Y-margen and x+w < X+W+margen
            and y+h < Y+H+margen)


def bbox_colorchecker(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 1] > 90) | (hsv[..., 2] < 70)).astype(np.uint8)*255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((45, 45), np.uint8))
    ct, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    ct = [c for c in ct if cv2.contourArea(c) > 8000]
    return cv2.boundingRect(max(ct, key=cv2.contourArea)) if ct else None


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
        # Un cuadrado ROTADO deja esquinas vacias en su caja: a ~15 grados el
        # lleno baja a 0.79 y se descartaba el cuadro real. El aspecto
        # discrimina mejor (0.98 frente a 0.52 del candidato falso).
        if min(w, h)/max(w, h) > 0.80 and area/(w*h) > 0.68:
            cands.append((area, c))
    return max(cands, key=lambda t: t[0])[1] if cands else None


def grupo_denso(cent, areas, factor=1.9):
    lado = np.sqrt(np.median(areas))
    d = np.linalg.norm(cent[:, None, :] - cent[None, :, :], axis=2)
    ady = d < factor*lado
    n = len(cent)
    visto = np.zeros(n, bool)
    grupos = []
    for i in range(n):
        if visto[i]:
            continue
        pila, g = [i], []
        visto[i] = True
        while pila:
            j = pila.pop()
            g.append(j)
            for k in np.nonzero(ady[j] & ~visto)[0]:
                visto[k] = True
                pila.append(k)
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
    sat = obs.max(1) - obs.min(1)
    lum = obs.mean(1)
    med = {f: np.median(sat[ib == f]) for f in sorted(set(ib.tolist()))}
    idx = cal.indices_referencia(ia, ib, lum, min(med, key=med.get))
    if idx is None:
        return None
    ok = idx >= 0
    return (obs[ok], idx[ok]) if ok.sum() >= 12 else None



def procesar(ruta_cr3, ruta_mascara=None):
    lin, vis = rv.leer_raw_par(ruta_cr3)
    bb = bbox_colorchecker(vis)
    cuadro = mascara_cuadro(vis, bb)
    if cuadro is None:
        return None, "sin cuadro de escala"
    pr = parches_referencia(lin, vis)
    if pr is None:
        return None, "sin parches de la carta"
    obs, idx = pr
    pos = np.where(idx == rv.IDX_FOLIAGE)[0]
    if not len(pos):
        return None, "sin parche foliage"

    mv, k, aviso = sv.segmentar(vis, bb, cuadro)
    if mv is None:
        return None, aviso or "sin mascara"

    (_, _), (wq, hq), _ = cv2.minAreaRect(cuadro)
    px_mm = ((wq + hq) / 2) / LADO_CUADRO_MM
    res = rv.rasgos_forma(mv, px_mm)
    if not res:
        return None, "esqueleto invalido"
    forma, contorno = res

    d = {"px_por_mm": px_mm, "k_umbral": k, "n_parches": len(obs),
         "saturacion_mascara": sv.saturacion_mascara(vis, mv),
         "aviso": aviso}
    d.update(forma)
    coef = efourier.efd(contorno.reshape(-1, 2).astype(float),
                        n=rv.N_ARMONICOS)
    for i in range(rv.N_ARMONICOS):
        for j, nom in enumerate("abcd"):
            d[f"efd_{nom}{i+1}"] = coef[i, j]

    fac = cal.a_lineal(cal.REFERENCIA[rv.IDX_FOLIAGE]) / np.maximum(
        obs[pos[0]], 1e-9)
    px = cal.a_srgb(lin[mv > 0] * fac)
    d.update(rv.indices_color(px))
    if ruta_mascara:
        Image.fromarray(mv).save(ruta_mascara)
    return d, None


def anexar_fila(ruta, fila):
    """Anade una fila respetando la cabecera existente. Si la fila trae
    columnas nuevas, reescribe el archivo con la cabecera ampliada en lugar de
    anadir filas con otra estructura (en flores eso dejo 137 filas
    desalineadas)."""
    fila = {k: ("" if v is None else v) for k, v in fila.items()}
    if not ruta.exists() or ruta.stat().st_size == 0:
        with open(ruta, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(fila.keys()))
            w.writeheader()
            w.writerow(fila)
        return
    with open(ruta, encoding="utf-8", newline="") as fh:
        cab = next(csv.reader(fh))
    nuevas = [k for k in fila if k not in cab]
    if nuevas:
        with open(ruta, encoding="utf-8", newline="") as fh:
            viejas = list(csv.DictReader(fh))
        cab = cab + nuevas
        with open(ruta, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cab)
            w.writeheader()
            w.writerows(viejas)
    with open(ruta, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cab)
        w.writerow({k: fila.get(k, "") for k in cab})
        fh.flush()
        os.fsync(fh.fileno())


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
    print(f"Total {len(conjunto)} | hechas {len(hechas)} | "
          f"pendientes {len(pend)}")
    if not pend:
        print("Nada que hacer.")
        return

    cr3 = indexar_cr3()
    print(f"CR3 indexados: {len(cr3)}\n")

    t0 = time.time()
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
                tb = traceback.format_exc().strip().splitlines()
                ln = [x for x in tb if "procesar_vainas.py" in x]
                donde = ln[-1].split(",")[1].strip() if ln else "?"
                d, err = None, f"{type(e).__name__} en {donde}: {e}"[:150]
            if d is None:
                fila.update(estado="ERROR", nota=err)
                d = {}
            elif d.get("aviso"):
                fila.update(estado="REVISAR", nota=d["aviso"])
        fila.update(d)
        anexar_fila(salida, fila)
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