"""Mide una flor nueva de principio a fin (demostración de inferencia, notebook 5.2).

Uso:  python scripts/medir_flor.py IMG_0545              (nombre de la foto o ruta a un .CR3)
      python scripts/medir_flor.py IMG_0545 --sin-figura (solo el informe y la figura guardada)

Pasos: RAW -> carta de color y cuadro de 2 cm (px/mm, F-05) -> máscara con la U-Net final (2.2) -> extremo del pedúnculo y eje
anatómico (F-46, versión 3, automático; en el estudio, además, se revisaron a mano 99 casos) -> largo sobre el eje y ancho del
estandarte, calibrados con el factor de la U-Net (F-48) -> color calibrado del pétalo (F-09) y grupo de color (F-10). Si la foto es
del ensayo, muestra la medida del calibrador. La figura se guarda en results/figuras/presentacion/inferencia/.
"""
import argparse
import sys
import time
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import segmentation_models_pytorch as smp
import torch
from scipy.ndimage import binary_fill_holes
from skimage.color import rgb2lab
from skimage.morphology import skeletonize

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
import procesar_flores as PF  # noqa: E402
import recalcular_flores as RCF  # noqa: E402

TA = RAIZ / "results" / "tables" / "articulo"
MODELO = RAIZ / "data" / "interim" / "unet_modelos" / "unet_final.pt"
MEDIA = np.array([0.485, 0.456, 0.406], np.float32)
DE = np.array([0.229, 0.224, 0.225], np.float32)
VEC = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0)]
VERDE, AMARILLO, TEXTO = "#2A9F72", "#F4C81E", "#36425A"


def predecir(net, vis):
    """Probabilidad de flor de la U-Net (2.2): normalización de ImageNet y relleno por reflexión a múltiplos de 32."""
    h, w = vis.shape[:2]; H, W = int(np.ceil(h / 32) * 32), int(np.ceil(w / 32) * 32)
    x = np.pad((vis.astype(np.float32) / 255 - MEDIA) / DE, ((0, H - h), (0, W - w), (0, 0)), mode="reflect")
    with torch.no_grad():
        return torch.sigmoid(net(torch.from_numpy(x.transpose(2, 0, 1)[None].copy()).float()))[0, 0, :h, :w].numpy()


def posprocesar(m):
    n, cc, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    return m if n <= 1 else binary_fill_holes(cc == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]))


def eje_anatomico(m, s):
    """3.1-C02b (versión 1): respaldo de eje_anatomico_v3."""
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :].astype(float)
    mo = cv2.moments(m, binaryImage=True); cen = np.array([mo["m10"] / mo["m00"], mo["m01"] / mo["m00"]])
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5); H, W = m.shape
    r = np.linalg.norm(c - cen, axis=1); k0 = r[::2] >= 0.5 * r.max(); cand, rc = c[::2][k0], r[::2][k0]
    pasos = np.linspace(1, 6, 11) * s; esp, dentro = [], []
    for p in cand:
        u = (cen - p) / np.linalg.norm(cen - p)
        q = np.round(p + np.outer(pasos, u)).astype(int); q[:, 0] = q[:, 0].clip(0, W - 1); q[:, 1] = q[:, 1].clip(0, H - 1)
        vals = dt[q[:, 1], q[:, 0]]; dentro.append((vals > 0).mean()); esp.append(2 * np.median(vals) / s)
    esp, dentro = np.array(esp), np.array(dentro)
    ok = dentro == 1.0
    if not ok.any(): ok = dentro >= 0.8
    k = np.flatnonzero(ok)[np.lexsort((-rc[ok], np.round(esp[ok], 1)))[0]]; punta = cand[k]
    u = (cen - punta) / np.linalg.norm(cen - punta); v = np.array([-u[1], u[0]])
    pu, pv = (c - punta) @ u, (c - punta) @ v
    return {"punta": punta, "u": u, "v": v, "pu": pu, "pv": pv, "largo": (pu.max() - pu.min()) / s,
            "ancho_ext": (pv.max() - pv.min()) / s, "grosor_pedunculo_mm": esp[k]}


def eje_anatomico_v3(m, s, vis):
    """3.1-C14: extremo del pedúnculo por las ramas del esqueleto (verde; si no, parda o verde amarillenta); si no hay, versión 1."""
    sk = skeletonize(m > 0); dt = cv2.distanceTransform(m, cv2.DIST_L2, 5); H, W = m.shape
    nb = cv2.filter2D(sk.astype(np.uint8), -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - sk.astype(np.uint8)
    mo = cv2.moments(m, binaryImage=True); cen = np.array([mo["m10"] / mo["m00"], mo["m01"] / mo["m00"]])
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :].astype(float)
    rmax = np.linalg.norm(c - cen, axis=1).max(); cands = []
    for y0, x0 in np.argwhere(sk & (nb == 1)):
        r0 = np.hypot(x0 - cen[0], y0 - cen[1])
        if r0 < 0.4 * rmax: continue
        camino, vis_ = [(y0, x0)], {(y0, x0)}
        for _ in range(int(8 * s)):
            y, x = camino[-1]
            sig = [(y + dy, x + dx) for dy, dx in VEC if 0 <= y + dy < H and 0 <= x + dx < W and sk[y + dy, x + dx] and (y + dy, x + dx) not in vis_]
            if len(sig) != 1: break
            camino.append(sig[0]); vis_.add(sig[0])
        if len(camino) < 2 * s: continue
        P = np.array(camino); lab = rgb2lab(vis[P[:, 0], P[:, 1]][None].astype(float) / 255)[0]
        cands.append({"punto": np.array([x0, y0], float), "r": r0, "grosor": 2 * np.median(dt[P[:, 0], P[:, 1]]) / s,
                      "verde": float((lab[:, 1] < -2).mean()), "pardo": float(((lab[:, 2] > 8) & (lab[:, 0] < 80)).mean())})
    cd = pd.DataFrame(cands); fuente = None
    for col, nombre in (("verde", "v3 verde"), ("pardo", "v3 pardo")):
        ok = cd[(cd[col] >= 0.5) & (cd["grosor"] < 6)] if len(cd) else cd
        if len(ok): el = ok.sort_values("r", ascending=False).iloc[0]; fuente = nombre; break
    if fuente is None:
        e = eje_anatomico(m, s); e["fuente"] = "v1"; return e
    punta = el["punto"]; u = (cen - punta) / np.linalg.norm(cen - punta); v = np.array([-u[1], u[0]]); pu, pv = (c - punta) @ u, (c - punta) @ v
    return {"punta": punta, "u": u, "v": v, "pu": pu, "pv": pv, "largo": (pu.max() - pu.min()) / s, "ancho_ext": (pv.max() - pv.min()) / s,
            "grosor_pedunculo_mm": el["grosor"], "fuente": fuente}


def ancho_estandarte(m, e, s, desde=0.5, hasta=0.98):
    """3.1-C02b: la cuerda más larga perpendicular al eje en la mitad distal (el ancho del estandarte)."""
    H, W = m.shape; t0, L = e["pu"].min(), e["pu"].max() - e["pu"].min()
    vs = np.arange(e["pv"].min() - 3, e["pv"].max() + 3, 1.0); mejor = (0.0, None, None)
    for t in np.arange(t0 + desde * L, t0 + hasta * L, 0.25 * s):
        pts = e["punta"] + e["u"] * t + np.outer(vs, e["v"]); xi, yi = np.round(pts[:, 0]).astype(int), np.round(pts[:, 1]).astype(int)
        val = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H); dentro = np.zeros(len(vs), bool); dentro[val] = m[yi[val], xi[val]] > 0
        d = np.diff(np.r_[0, dentro.astype(int), 0]); ini, fin = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
        if len(ini) == 0: continue
        j = np.argmax(fin - ini)
        if fin[j] - ini[j] > mejor[0]: mejor = (float(fin[j] - ini[j]), pts[ini[j]], pts[fin[j] - 1])
    return mejor[0] / s, mejor[1], mejor[2]


def num(x, d=1):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def medir(ruta, mostrar=True):
    T, t = {}, time.perf_counter()
    def marca(nombre):
        nonlocal t; T[nombre] = time.perf_counter() - t; t = time.perf_counter()
    lin, vis = PF.rv.leer_raw_par(str(ruta)); marca("lectura del RAW")
    bb = PF.bbox_colorchecker(vis); cuadro = PF.mascara_cuadro(vis, bb)
    if cuadro is not None:
        (_, _), (wq, hq), _ = cv2.minAreaRect(cuadro); s = ((wq + hq) / 2) / PF.LADO_CUADRO_MM; escala = "cuadro de 2 cm"
    else:
        s = PF.PX_MM_GLOBAL; escala = "valor global (cuadro no detectado)"
    marca("carta y escala")
    net = smp.Unet("mobilenet_v2", encoder_weights=None, classes=1); net.load_state_dict(torch.load(MODELO, map_location="cpu")); net.eval()
    m = posprocesar(predecir(net, vis) > 0.5).astype(np.uint8); marca("máscara (U-Net)")
    e = eje_anatomico_v3(m, s, vis); a_est, q1, q2 = ancho_estandarte(m, e, s); marca("eje y medidas")
    vc = pd.read_csv(TA / "3.1-jep-tamano-calibrador" / "validacion_calibrada.csv"); fac = vc[vc["metodo"] == "U-Net"].set_index("descriptor")["factor_final"]
    largo, ancho = e["largo"] * fac["largo"], a_est * fac["ancho"]
    ml = m if m.shape == lin.shape[:2] else cv2.resize(m, (lin.shape[1], lin.shape[0]), interpolation=cv2.INTER_NEAREST)
    g, fuente_gris = RCF.rc.gris_observado(lin, vis); col = RCF.color_petalo(lin, ml * 255, g)
    grupo = PF.grupo_de(PF.color_central(lin, vis, bb, cuadro)); marca("color")
    grupo = {"purpura oscura": "púrpura oscura", "blanca/crema": "blanca o crema"}.get(grupo, grupo)
    foto = Path(ruta).stem.upper() + ".JPG"; ref = None
    f46 = pd.read_csv(TA / "3.1-jep-tamano-calibrador" / "descriptores_f46v2_por_flor.csv")
    r_ = f46[(f46["metodo"] == "U-Net") & (f46["primera_foto"].str.upper() == foto)]
    if len(r_): ref = r_.iloc[0]
    acc = ref["accesion"] if ref is not None else "flor nueva"
    print(f"\n{acc} · {foto}")
    print(f"  escala: {num(s, 2)} px/mm ({escala}) · carta de color: {'sí' if bb is not None else 'no'} ({fuente_gris})")
    print(f"  extremo del pedúnculo: {e['fuente']}")
    linea = lambda n, v, c_: f"  {n}: {num(v)} mm" + (f"   calibrador {num(c_)} mm   (error {num(v - c_)} mm)" if c_ is not None and not pd.isna(c_) else "")
    print(linea("largo", largo, ref["cal_largo"] if ref is not None else None)); print(linea("ancho del estandarte", ancho, ref["cal_ancho"] if ref is not None else None))
    print(f"  pétalo: L* {num(col['petalo_L'])}, a* {num(col['petalo_a'])}, b* {num(col['petalo_b'])} · grupo de color: {grupo}")
    print("  tiempos: " + " · ".join(f"{k} {num(v, 1)} s" for k, v in T.items()) + f" · total {num(sum(T.values()), 1)} s")
    plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11})
    fig = plt.figure(figsize=(14, 5.2)); gs = fig.add_gridspec(1, 3, width_ratios=[1.35, 0.75, 0.9]); fig.patch.set_facecolor("white")
    a1 = fig.add_subplot(gs[0]); a1.imshow(vis); a1.axis("off"); a1.set_title("1 · Foto: carta de color y cuadro de 2 cm", loc="left", color=TEXTO)
    if bb is not None:
        x, y, w, h = bb; a1.add_patch(plt.Rectangle((x, y), w, h, fill=False, ec=AMARILLO, lw=2))
    if cuadro is not None: a1.plot(*np.vstack([cuadro[:, 0, :], cuadro[:1, 0, :]]).T, color=AMARILLO, lw=2)
    cs = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :]; a1.plot(cs[:, 0], cs[:, 1], color=VERDE, lw=1.2)
    a2 = fig.add_subplot(gs[1])
    mo = cv2.moments(m, binaryImage=True); cen = np.array([mo["m10"] / mo["m00"], mo["m01"] / mo["m00"]])
    vt = e["punta"] - cen; phi = np.pi / 2 - np.arctan2(vt[1], vt[0]); R = np.array([[np.cos(phi), -np.sin(phi)], [np.sin(phi), np.cos(phi)]])
    H_, W_ = m.shape; esq = (np.array([[0, 0], [W_, 0], [0, H_], [W_, H_]]) - cen) @ R.T; mn = esq.min(0); tam = tuple(np.ceil(esq.max(0) - mn).astype(int))
    M_ = np.hstack([R, (-R @ cen - mn)[:, None]]); rot = lambda P: (np.asarray(P, float) - cen) @ R.T - mn
    vis_r = cv2.warpAffine(vis, M_, tam, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    cs_r = rot(cs); x0, y0 = np.maximum((cs_r.min(0) - 25).astype(int), 0); x1, y1 = (cs_r.max(0) + 25).astype(int)
    a2.imshow(vis_r[y0:y1, x0:x1], extent=(x0, x1, y1, y0)); a2.axis("off"); a2.plot(cs_r[:, 0], cs_r[:, 1], color=VERDE, lw=1.8)
    fin = e["punta"] + e["u"] * (e["pu"].max() - e["pu"].min()); pr, fr = rot(e["punta"]), rot(fin)
    a2.plot([pr[0], fr[0]], [pr[1], fr[1]], color=AMARILLO, lw=2, ls="--")
    if q1 is not None:
        q1r, q2r = rot(q1), rot(q2); a2.plot([q1r[0], q2r[0]], [q1r[1], q2r[1]], color=AMARILLO, lw=2)
    a2.plot(*pr, "o", color=AMARILLO, mec=TEXTO, ms=7); a2.set_title("2 · Máscara (U-Net), eje y ancho", loc="left", color=TEXTO)
    a3 = fig.add_subplot(gs[2]); a3.axis("off"); a3.set_title("3 · Medidas", loc="left", color=TEXTO)
    filas = [("Largo (eje)", f"{num(largo)} mm", f"{num(ref['cal_largo'])} mm" if ref is not None else "—"),
             ("Ancho (estandarte)", f"{num(ancho)} mm", f"{num(ref['cal_ancho'])} mm" if ref is not None else "—"),
             ("Pétalo L* a* b*", f"{num(col['petalo_L'], 0)} · {num(col['petalo_a'], 0)} · {num(col['petalo_b'], 0)}", ""),
             ("Grupo de color", grupo, ""), ("Escala", f"{num(s, 2)} px/mm", ""), ("Tiempo total", f"{num(sum(T.values()), 1)} s", "")]
    a3.text(0.0, 0.93, f"{acc} · {foto}", fontsize=13, fontweight="bold", color=TEXTO, transform=a3.transAxes)
    a3.text(0.42, 0.83, "imagen", color=VERDE, fontweight="bold", transform=a3.transAxes); a3.text(0.75, 0.83, "calibrador", color=TEXTO, fontweight="bold", transform=a3.transAxes)
    for i, (n_, v_, c_) in enumerate(filas):
        yy = 0.72 - i * 0.11; a3.text(0.0, yy, n_, color=TEXTO, transform=a3.transAxes); a3.text(0.42, yy, v_, color=VERDE, transform=a3.transAxes); a3.text(0.75, yy, c_, color=TEXTO, transform=a3.transAxes)
    plt.tight_layout(); dsal = RAIZ / "results" / "figuras" / "presentacion" / "inferencia"; dsal.mkdir(parents=True, exist_ok=True)
    ruta_fig = dsal / f"medir_{Path(ruta).stem}.png"; fig.savefig(ruta_fig, dpi=150); print(f"  figura: {ruta_fig.relative_to(RAIZ)}")
    if mostrar: plt.show()
    plt.close(fig)
    return {"accesion": acc, "foto": foto, "largo_mm": largo, "ancho_mm": ancho, **col, "grupo": grupo, "px_mm": s, "tiempos_s": T, "figura": str(ruta_fig)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Mide una flor nueva de principio a fin (U-Net, F-46, F-48).")
    ap.add_argument("foto", help="nombre de la foto (IMG_0545) o ruta a un .CR3")
    ap.add_argument("--sin-figura", action="store_true", help="no abre la ventana de la figura (la guarda igualmente)")
    a = ap.parse_args()
    ruta = Path(a.foto)
    if not ruta.exists():
        ruta = PF.indexar_cr3().get(Path(a.foto).stem)
        if ruta is None: sys.exit(f"No se encontró el RAW de {a.foto}")
    medir(ruta, mostrar=not a.sin_figura)
