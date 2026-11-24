"""
Quita el halo de sombra de las mascaras de flor y recalcula todos los rasgos
de flor, mas el color del petalo.

    python scripts/recalcular_flores.py --validar 15
    python scripts/recalcular_flores.py --limite 20
    python scripts/recalcular_flores.py

Reanudable. Las mascaras corregidas se guardan en una carpeta NUEVA
(data/interim/mascaras_flores_sin_halo); las originales no se tocan.

HALO
Las flores blancas y palidas proyectan una sombra sobre el fondo gris que
entraba en la mascara (CIAT22624: +28% de area). Se quitan los pixeles SIN
COLOR (croma < 8) y NO MAS CLAROS que el fondo (L* < L_fondo + 3), conectados
al borde exterior y a menos de 4 mm de el. El petalo blanco es mas claro que
el fondo, la sombra no; el pedunculo y el petalo pigmentado tienen color.
Si no se quita ningun pixel, la mascara queda intacta.

RASGOS
Mismas definiciones que procesar_flores.procesar: area = todos los pixeles;
perimetro, rectangulo minimo y casco = contorno mayor. Armonicos de Fourier
anclados al pedunculo (el extremo estrecho a la derecha). Color con la
calibracion definitiva (parche gris o fondo, y matriz de la camara).

COLOR DEL PETALO (nuevo)
La mediana de toda la flor incluye caliz verde y centro amarillo, que
desplazan el tono de las flores palidas (CIAT712: tono 130 en una flor
violeta). Aqui: si los pixeles pigmentados (tono 200-360, croma >= 10) son al
menos el 15% de la flor, se usan solo ellos; si no, todos menos los verdes.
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
from scipy import ndimage as ndi
from skimage.color import rgb2lab

RAIZ = Path(__file__).resolve().parent.parent
for sub in ["color_calibration", "features", "segmentation"]:
    p = RAIZ / "src" / sub
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))
sys.path.insert(0, str(RAIZ / "scripts"))

import calibracion as cal
import rasgos_vaina as rv
import efourier
import procesar_vainas as pv
import recalcular_color as rc

T = RAIZ / "results" / "tables"
MASC = RAIZ / "data" / "interim" / "mascaras_flores"
MASC_NUEVA = RAIZ / "data" / "interim" / "mascaras_flores_sin_halo"
C_MAX, DELTA, MAXD_MM = 8.0, 3.0, 4.0
SOMBRA_MAX = 20.0   # una sombra es como mucho 20 L* mas oscura que el fondo
N_ARM = 10

GEOM = ["area_mm2", "perimetro_mm", "largo_mm", "ancho_mm", "razon_LA",
        "area_hull_mm2", "solidez", "circularidad", "n_componentes"]
EFD = [f"efd_{n}{k+1}" for k in range(N_ARM) for n in "abcd"]
PETALO = ["petalo_L", "petalo_a", "petalo_b", "petalo_croma", "petalo_tono",
          "frac_pigmentada", "frac_verde"]
CAMPOS = (["archivo_original", "accesion", "area_original_mm2",
           "cambio_halo_pct", "px_quitados", "fuente_gris", "nota"]
          + GEOM + EFD + rc.CAMPOS_COLOR + rc.CAMPOS_DISP + PETALO)


def quitar_halo(vis, m, px_mm):
    """m booleana. Devuelve (mascara, pixeles quitados). Si no hay halo,
    devuelve la mascara original sin ninguna otra operacion."""
    ys, xs = np.nonzero(m)
    pad = 60
    y0, y1 = max(0, ys.min()-pad), min(m.shape[0], ys.max()+pad)
    x0, x1 = max(0, xs.min()-pad), min(m.shape[1], xs.max()+pad)
    mc = m[y0:y1, x0:x1].astype(np.uint8)
    lab = rgb2lab(vis[y0:y1, x0:x1] / 255.0)
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    anillo = (cv2.dilate(mc, np.ones((31, 31), np.uint8)) > 0) & \
             ~(cv2.dilate(mc, np.ones((11, 11), np.uint8)) > 0)
    L_fondo = np.median(L[anillo])
    dist = ndi.distance_transform_edt(mc)
        # Sombra: sin color y entre algo mas oscura y apenas mas clara que el
    # fondo. Un pedunculo marron oscuro tambien es neutro y oscuro, pero MUCHO
    # mas que una sombra (CIAT7757, CIAT19221): el limite inferior lo protege.
    cand = (mc > 0) & (C < C_MAX) & (L < L_fondo + DELTA) & \
           (L > L_fondo - SOMBRA_MAX) & (dist <= MAXD_MM * px_mm)
    exterior = (mc > 0) & ~(cv2.erode(mc, np.ones((3, 3), np.uint8)) > 0)
    etq, _ = ndi.label(cand, structure=np.ones((3, 3)))
    toca = np.unique(etq[exterior & cand])
    quitar = np.isin(etq, toca[toca > 0])
    if quitar.sum() == 0:
        return m, 0
    nueva = (mc > 0) & ~quitar
    nueva = cv2.morphologyEx(nueva.astype(np.uint8), cv2.MORPH_OPEN,
                             np.ones((3, 3), np.uint8))
    lc, n = ndi.label(nueva)
    if n > 1:
        tam = ndi.sum(nueva, lc, range(1, n+1))
        nueva = (lc == (np.argmax(tam) + 1)).astype(np.uint8)
    nueva = ndi.binary_fill_holes(nueva)
    out = m.copy()
    out[y0:y1, x0:x1] = nueva
    return out, int(m.sum() - out.sum())


def geometria(m8, px_mm):
    cts = cv2.findContours(m8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    c = max(cts, key=cv2.contourArea)
    A = float((m8 > 0).sum())
    P = float(cv2.arcLength(c, True))
    (_, _), (w_, h_), _ = cv2.minAreaRect(c)
    ah = cv2.contourArea(cv2.convexHull(c))
    return {"area_mm2": A/px_mm**2, "perimetro_mm": P/px_mm,
            "largo_mm": max(w_, h_)/px_mm, "ancho_mm": min(w_, h_)/px_mm,
            "razon_LA": max(w_, h_)/max(1e-6, min(w_, h_)),
            "area_hull_mm2": ah/px_mm**2, "solidez": A/max(1e-6, ah),
            "circularidad": 4*np.pi*A/max(1e-6, P**2),
            "n_componentes": len(cts)}, c


def reconstruir(coef, n_pts=600):
    t = np.linspace(0, 1, n_pts, endpoint=False)
    x = np.zeros_like(t); y = np.zeros_like(t)
    for k in range(coef.shape[0]):
        n = k + 1
        x += coef[k, 0]*np.cos(2*np.pi*n*t) + coef[k, 1]*np.sin(2*np.pi*n*t)
        y += coef[k, 2]*np.cos(2*np.pi*n*t) + coef[k, 3]*np.sin(2*np.pi*n*t)
    return x, y


def fourier(c, anclar=True):
    """Armonicos normalizados; anclados = pedunculo (extremo estrecho) a la
    derecha, cambiando el signo de los pares si quedo a la izquierda."""
    coef = efourier.efd(c.reshape(-1, 2).astype(float), n=N_ARM)
    if anclar:
        x, y = reconstruir(coef)
        L = x.max() - x.min()
        der, izq = x > x.max() - 0.2*L, x < x.min() + 0.2*L
        if (y[izq].max() - y[izq].min()) < (y[der].max() - y[der].min()):
            coef = coef.copy()
            coef[1::2] *= -1
    return {f"efd_{n}{k+1}": coef[k, j]
            for k in range(N_ARM) for j, n in enumerate("abcd")}


def color_petalo(lin, m8, g):
    fac = cal.a_lineal(cal.REFERENCIA[rc.IDX_GRIS]) / np.maximum(g, 1e-9)
    me = cv2.erode(m8, np.ones((7, 7), np.uint8))
    usar = me if (me > 0).sum() > 500 else m8
    px = np.clip(cal.a_srgb(np.clip((lin[usar > 0] * fac) @ rc.MATRIZ, 0, None)),
                 0, 255)
    lab = rgb2lab((px/255).reshape(-1, 1, 3)).reshape(-1, 3)
    C = np.hypot(lab[:, 1], lab[:, 2])
    h = np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) % 360
    pig = (C >= 10) & (h >= 200)
    verde = (C >= 15) & (h >= 85) & (h < 170)
    sel = pig if pig.mean() >= 0.15 else ~verde
    if sel.sum() < 50:
        sel = np.ones(len(lab), bool)
    Lp, ap, bp = np.median(lab[sel], axis=0)
    return {"petalo_L": float(Lp), "petalo_a": float(ap), "petalo_b": float(bp),
            "petalo_croma": float(np.hypot(ap, bp)),
            "petalo_tono": float(np.degrees(np.arctan2(bp, ap)) % 360),
            "frac_pigmentada": float(pig.mean()), "frac_verde": float(verde.mean())}


def rasgos(row, enc, corregir=True, anclar=True):
    stem = str(row["archivo_original"]).rsplit(".", 1)[0]
    pm = MASC / f"{stem}.png"
    if stem not in enc or not pm.exists():
        raise FileNotFoundError("sin CR3 o sin mascara")
    m = np.array(Image.open(pm))
    m = (m[..., 0] if m.ndim == 3 else m) > 0
    lin, vis = rv.leer_raw_par(enc[stem])
    if m.shape != lin.shape[:2]:
        m = cv2.resize(m.astype(np.uint8), (lin.shape[1], lin.shape[0]),
                       interpolation=cv2.INTER_NEAREST) > 0
    px_mm = float(row["px_por_mm"])
    area0 = m.sum() / px_mm**2
    quitados = 0
    if corregir:
        m, quitados = quitar_halo(vis, m, px_mm)
    m8 = m.astype(np.uint8) * 255
    d = {"archivo_original": row["archivo_original"], "accesion": row["accesion"],
         "area_original_mm2": area0, "px_quitados": quitados}
    geo, c = geometria(m8, px_mm)
    d.update(geo)
    d["cambio_halo_pct"] = 100*(geo["area_mm2"] - area0)/area0
    d.update(fourier(c, anclar))
    g, fuente = rc.gris_observado(lin, vis)
    d["fuente_gris"] = fuente
    d.update(rc.color_calibrado(lin, m8, g))
    d.update(rc.dispersion(lin, m8, g))
    d.update(color_petalo(lin, m8, g))
    return d, m8


def validar(filas, enc, n):
    """Recalcula con la mascara ORIGINAL y sin anclar: debe coincidir con el
    CSV actual. Comprueba que las definiciones son identicas."""
    rng = np.random.default_rng(1)
    muestra = [filas[i] for i in rng.choice(len(filas), min(n, len(filas)),
                                            replace=False)]
    comp = {k: [] for k in GEOM[:-1] + ["efd", "L_med", "a_med", "b_med", "croma"]}
    for row in muestra:
        d, _ = rasgos(row, enc, corregir=False, anclar=False)
        for k in GEOM[:-1] + ["L_med", "a_med", "b_med", "croma"]:
            v0 = float(row[k])
            comp[k].append(abs(d[k] - v0) / max(abs(v0), 1e-9))
        comp["efd"].append(max(abs(d[e] - float(row[e])) for e in EFD
                               if row.get(e) not in (None, "")))
        print(f"  {row['archivo_original']:14} area CSV {float(row['area_mm2']):8.1f}  "
              f"recalculada {d['area_mm2']:8.1f}")
    print(f"\nDIFERENCIA MAXIMA FRENTE AL CSV ({len(muestra)} flores)")
    for k, v in comp.items():
        print(f"  {k:15} {max(v):.2e}" + ("   (absoluta)" if k == "efd"
                                            else "   (relativa)"))
    print("  Todo cercano a 0 = definiciones identicas: el recalculo solo")
    print("  cambiara por la mascara corregida.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validar", type=int, default=0)
    ap.add_argument("--limite", type=int, default=0)
    args = ap.parse_args()

    with open(T / "rasgos_flores.csv", encoding="utf-8") as fh:
        filas = [r for r in csv.DictReader(fh) if r.get("estado") != "ERROR"]
    print("Indexando CR3...")
    enc = pv.indexar_cr3()
    print(f"  {len(enc)} archivos, {len(filas)} flores\n")

    if args.validar:
        validar(filas, enc, args.validar)
        return

    MASC_NUEVA.mkdir(parents=True, exist_ok=True)
    salida = T / "flores_recalculadas.csv"
    hechas = set()
    if salida.exists():
        with open(salida, encoding="utf-8") as fh:
            hechas = {r["archivo_original"] for r in csv.DictReader(fh)}
    pend = [r for r in filas if r["archivo_original"] not in hechas]
    if args.limite:
        pend = pend[:args.limite]
    print(f"Pendientes: {len(pend)}  (ya hechas: {len(hechas)})")
    if not pend:
        print("Nada que hacer.")
        return

    nuevo = not salida.exists() or salida.stat().st_size == 0
    t0 = time.time()
    with open(salida, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS, extrasaction="ignore")
        if nuevo:
            w.writeheader()
        for i, row in enumerate(pend, 1):
            try:
                d, m8 = rasgos(row, enc)
                stem = str(row["archivo_original"]).rsplit(".", 1)[0]
                Image.fromarray(m8).save(MASC_NUEVA / f"{stem}.png")
                d["nota"] = ""
            except Exception as e:
                tb = traceback.format_exc().strip().splitlines()
                ln = [x for x in tb if "recalcular_flores.py" in x]
                donde = ln[-1].split(",")[1].strip() if ln else "?"
                d = {"archivo_original": row["archivo_original"],
                     "accesion": row["accesion"],
                     "nota": f"{type(e).__name__} en {donde}: {e}"[:150]}
            w.writerow({k: d.get(k, "") for k in CAMPOS})
            fh.flush()
            os.fsync(fh.fileno())
            if i % 50 == 0 or i == len(pend):
                s = time.time() - t0
                print(f"  {i}/{len(pend)}   {s/i:.1f} s/foto   "
                      f"faltan ~{s/i*(len(pend)-i)/60:.0f} min")

    with open(salida, encoding="utf-8") as fh:
        R = list(csv.DictReader(fh))
    ok = [r for r in R if not r["nota"]]
    cam = np.array([float(r["cambio_halo_pct"]) for r in ok])
    print(f"\nGuardado: {salida}   ({len(R)} filas, {len(R)-len(ok)} con error)")
    print(f"\nCAMBIO DE AREA POR EL HALO")
    print(f"  sin cambio: {int((cam == 0).sum())}   pierden > 2%: "
          f"{int((cam < -2).sum())}   > 5%: {int((cam < -5).sum())}   "
          f"> 10%: {int((cam < -10).sum())}")
    acc = Counter()
    for r in ok:
        acc[r["accesion"]] += float(r["cambio_halo_pct"])
    n_acc = Counter(r["accesion"] for r in ok)
    print(f"\n  accesiones con mas cambio medio:")
    for a, s in sorted(acc.items(), key=lambda t: t[1]/n_acc[t[0]])[:8]:
        print(f"    {a:11} {s/n_acc[a]:+6.1f}%")
    err = [r for r in R if r["nota"]]
    if err:
        print(f"\nERRORES: {len(err)}")
        for n, c in Counter(r["nota"][:60] for r in err).most_common(5):
            print(f"  {c:>4}  {n}")


if __name__ == "__main__":
    main()