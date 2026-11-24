"""
Recalcula los rasgos de color de los tres organos con la calibracion
definitiva. No toca la segmentacion ni los rasgos de forma y tamano: usa las
mascaras ya validadas.

    python scripts/recalcular_color.py
    python scripts/recalcular_color.py --organo flor --limite 20

Reanudable: al relanzarlo continua con las pendientes.

POR QUE
La imagen lineal se decodifica en el espacio nativo del sensor
(output_color=raw) y nunca se aplicaba la matriz de color de la camara: los
colores salian con el 41% del croma real (dE2000 ~12 frente a la carta).
Ademas, vainas y hojas se normalizaban por el parche FOLIAGE, que es verde y
actua como un balance de blancos teñido: su error era de 19 a 22 unidades.

CALIBRACION DEFINITIVA (ver metadata/calibracion_color.json)
1. Normalizar por el PARCHE GRIS (indice 20) de la carta, que es neutro.
   En las 515 fotos de flor sin carta, el gris se estima desde el fondo:
   gris = fondo_lineal * [1.2145, 1.1772, 1.1582]. Esa razon se midio en 120
   fotos de flor con carta (CV 1.5-2.2%) y cuesta solo +0.18 dE.
2. Aplicar una MATRIZ 3x3 GLOBAL a los tres organos. Por organo empeora 0.71
   dE de media: con 20 fotos cada una, el ajuste individual se sobreajusta.
Error resultante: 3.38 (vainas), 3.54 (hojas), 2.84 (flores con carta) y
3.02 (flores sin carta), frente a 19-22 del metodo anterior.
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
sys.path.insert(0, str(RAIZ / "scripts"))

import calibracion as cal
import rasgos_vaina as rv
import procesar_vainas as pv
import procesar_flores as pf

T = RAIZ / "results" / "tables"
IDX_GRIS = 20
MATRIZ = np.load(RAIZ / "metadata" / "matriz_color_gris_global.npy")
RAZON_GRIS_FONDO = np.array([1.2145447243748864, 1.1771507187116166,
                             1.1581518065694238])
# Columnas fijas para los tres organos: las de flor incluyen dispersion, asi
# que si la cabecera se tomara de la primera fila (una vaina) las filas de
# flor quedarian desalineadas.
CAMPOS_BASE = ["organo", "clave", "accesion", "archivo_original",
               "fuente_gris", "nota"]
CAMPOS_COLOR = list(rv.indices_color(np.full((10, 3), 128.0)).keys())
CAMPOS_DISP = ["L_iqr", "croma_sd", "croma_iqr", "L_p90_p10", "croma_p90_p10"]
CAMPOS = CAMPOS_BASE + CAMPOS_COLOR + CAMPOS_DISP
ORGANOS = {
    "vaina": (T/"rasgos_vainas.csv", RAIZ/"data"/"interim"/"mascaras",
              "nombre_estandarizado"),
    "hoja":  (T/"rasgos_hojas.csv", RAIZ/"data"/"interim"/"mascaras_hojas",
              "nombre_estandarizado"),
    "flor":  (T/"rasgos_flores.csv", RAIZ/"data"/"interim"/"mascaras_flores",
              "archivo_original"),
}


def gris_observado(lin, vis):
    """RGB lineal del parche gris. Desde la carta si se detecta; si no, desde
    el fondo con la razon medida. La deteccion de parches puede fallar con
    excepcion en las fotos sin carta (no solo devolver None), asi que se
    captura: para esas fotos la ruta correcta es el fondo."""
    try:
        pr = pv.parches_referencia(lin, vis)
    except Exception:
        pr = None
    if pr is not None:
        obs, idx = pr
        if IDX_GRIS in idx:
            return obs[idx == IDX_GRIS][0], "carta"
    return pf.fondo_lineal(lin, vis) * RAZON_GRIS_FONDO, "fondo"


def color_calibrado(lin, mascara, lin_gris):
    """Rasgos de color del interior de la mascara, normalizados por el gris y
    con la matriz de la camara aplicada."""
    fac = cal.a_lineal(cal.REFERENCIA[IDX_GRIS]) / np.maximum(lin_gris, 1e-9)
    me = cv2.erode(mascara, np.ones((7, 7), np.uint8))
    usar = me if (me > 0).sum() > 500 else mascara
    px = cal.a_srgb(np.clip((lin[usar > 0] * fac) @ MATRIZ, 0, None))
    return rv.indices_color(px)


def dispersion(lin, mascara, lin_gris):
    """Solo en flores: medidas de heterogeneidad cromatica."""
    from skimage.color import rgb2lab
    fac = cal.a_lineal(cal.REFERENCIA[IDX_GRIS]) / np.maximum(lin_gris, 1e-9)
    me = cv2.erode(mascara, np.ones((7, 7), np.uint8))
    usar = me if (me > 0).sum() > 500 else mascara
    px = np.clip(cal.a_srgb(np.clip((lin[usar > 0] * fac) @ MATRIZ, 0, None)),
                 0, 255)
    lab = rgb2lab((px/255).reshape(-1, 1, 3)).reshape(-1, 3)
    L, cro = lab[:, 0], np.hypot(lab[:, 1], lab[:, 2])
    return {"L_iqr": float(np.percentile(L, 75)-np.percentile(L, 25)),
            "croma_sd": float(cro.std()),
            "croma_iqr": float(np.percentile(cro, 75)-np.percentile(cro, 25)),
            "L_p90_p10": float(np.percentile(L, 90)-np.percentile(L, 10)),
            "croma_p90_p10": float(np.percentile(cro, 90)-np.percentile(cro, 10))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--organo", choices=list(ORGANOS) + ["todos"],
                    default="todos")
    ap.add_argument("--limite", type=int, default=0)
    args = ap.parse_args()

    salida = T / "color_recalculado.csv"
    hechas = set()
    if salida.exists():
        with open(salida, encoding="utf-8") as fh:
            hechas = {(r["organo"], r["clave"]) for r in csv.DictReader(fh)}

    print("Indexando CR3...")
    enc = pv.indexar_cr3()
    print(f"  {len(enc)} archivos\n")

    orgs = list(ORGANOS) if args.organo == "todos" else [args.organo]
    pend = []
    for org in orgs:
        csvp, carp, col = ORGANOS[org]
        with open(csvp, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r.get("estado") == "ERROR":
                    continue
                if (org, r[col]) in hechas:
                    continue
                pend.append((org, carp, col, r))
    if args.limite:
        pend = pend[:args.limite]
    print(f"Pendientes: {len(pend)}  (ya hechas: {len(hechas)})")
    if not pend:
        print("Nada que hacer.")
        return

    t0 = time.time()
    nuevo = not salida.exists() or salida.stat().st_size == 0
    with open(salida, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS, extrasaction="ignore")
        if nuevo:
            w.writeheader()
        for i, (org, carp, col, r) in enumerate(pend, 1):
            fila = {"organo": org, "clave": r[col], "accesion": r["accesion"],
                    "archivo_original": r["archivo_original"],
                    "fuente_gris": "", "nota": ""}
            try:
                stem = str(r["archivo_original"]).rsplit(".", 1)[0]
                pm = carp / str(r[col]).replace(".JPG", ".png")
                if stem not in enc or not pm.exists():
                    raise FileNotFoundError("sin CR3 o sin mascara")
                m = np.array(Image.open(pm))
                m = ((m[..., 0] if m.ndim == 3 else m) > 0).astype(np.uint8)*255
                lin, vis = rv.leer_raw_par(enc[stem])
                if m.shape != lin.shape[:2]:
                    m = cv2.resize(m, (lin.shape[1], lin.shape[0]),
                                   interpolation=cv2.INTER_NEAREST)
                g, fuente = gris_observado(lin, vis)
                fila["fuente_gris"] = fuente
                fila.update(color_calibrado(lin, m, g))
                if org == "flor":
                    fila.update(dispersion(lin, m, g))
            except Exception as e:
                tb = traceback.format_exc().strip().splitlines()
                ln = [x for x in tb if "recalcular_color.py" in x]
                donde = ln[-1].split(",")[1].strip() if ln else "?"
                fila["nota"] = f"{type(e).__name__} en {donde}: {e}"[:150]
            w.writerow({k: fila.get(k, "") for k in CAMPOS})
            fh.flush()
            os.fsync(fh.fileno())
            if i % 50 == 0 or i == len(pend):
                s = time.time() - t0
                print(f"  {i}/{len(pend)}   {s/i:.1f} s/foto   "
                      f"faltan ~{s/i*(len(pend)-i)/60:.0f} min")

    with open(salida, encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    print(f"\nGuardado: {salida}   ({len(filas)} filas)")
    print("\nPOR ORGANO Y FUENTE DEL GRIS")
    for k, n in Counter((f["organo"], f["fuente_gris"] or "ERROR")
                        for f in filas).most_common():
        print(f"  {k[0]:6} {k[1]:8} {n:>5}")
    err = [f for f in filas if f["nota"]]
    if err:
        print(f"\nERRORES: {len(err)}")
        for n, c in Counter(f["nota"][:60] for f in err).most_common(8):
            print(f"  {c:>4}  {n}")
    print("\nCROMA MEDIANO POR ORGANO (antes la coleccion daba ~21 en flor)")
    for org in orgs:
        v = [float(f["croma"]) for f in filas
             if f["organo"] == org and f.get("croma") and not f["nota"]]
        if v:
            print(f"  {org:6} {np.median(v):>6.1f}   (n = {len(v)})")


if __name__ == "__main__":
    main()