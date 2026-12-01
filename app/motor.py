"""Motor de la página «Medir una flor»: analiza una flor con los cuatro métodos de segmentación y guarda cada paso intermedio.

Reutiliza las funciones y los modelos validados del proyecto, sin entrenar nada: el pipeline clásico (procesar_flores.py,
recalcular_flores.py), el Random Forest final y sus 31 rasgos por píxel (2.1), la U-Net final (2.2), SAM ViT-B con su indicación (2.3)
y las medidas de F-46 de medir_flor.py, calibradas con el factor de cada método (F-48).
"""
import ast
import json
import sys
import time
from pathlib import Path

import cv2
import joblib
import numpy as np
import pandas as pd
import torch
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
import procesar_flores as PF  # noqa: E402
import recalcular_flores as RCF  # noqa: E402
import medir_flor as MF  # noqa: E402

TA = RAIZ / "results" / "tables" / "articulo"
DI = RAIZ / "data" / "interim"
NB = RAIZ / "notebooks" / "articulo"
METODOS = {"clasico": "Reglas", "rf": "Random Forest", "unet": "U-Net", "sam": "SAM"}
EN_TABLAS = {"clasico": "clásico", "rf": "Random Forest", "unet": "U-Net", "sam": "SAM"}
GRUPO = {"purpura oscura": "púrpura oscura", "blanca/crema": "blanca o crema"}


def _celdas(pref):
    nb = json.load(open(next(NB.glob(f"{pref}-*.ipynb")), encoding="utf-8"))
    return ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]


def _extraer(pref, funciones, constantes):
    partes = {}
    for src in _celdas(pref):
        try:
            arbol = ast.parse(src)
        except SyntaxError:
            continue
        for nodo in arbol.body:
            if isinstance(nodo, ast.FunctionDef) and nodo.name in funciones:
                partes[nodo.name] = ast.get_source_segment(src, nodo)
            if isinstance(nodo, ast.Assign):
                for t in nodo.targets:
                    nombres = [t.id] if isinstance(t, ast.Name) else [e.id for e in getattr(t, "elts", []) if isinstance(e, ast.Name)]
                    if any(n in constantes for n in nombres):
                        partes["const_" + "_".join(nombres)] = ast.get_source_segment(src, nodo)
    return partes


def cargar_modelos():
    """Carga una sola vez los modelos, las definiciones originales y las tablas de referencia."""
    import segmentation_models_pytorch as smp
    from segment_anything import SamPredictor, sam_model_registry
    ns_rf = {}
    exec(next(s for s in _celdas("2.1") if s.lstrip().startswith("# 2.1-C00")), ns_rf)
    ns_sam = {"np": np, "ndi": ndi}
    for _, v in sorted(_extraer("2.3", ["indicacion"], ["MARGEN"]).items(), key=lambda kv: not kv[0].startswith("const_")):
        exec(v, ns_sam)
    net = smp.Unet("mobilenet_v2", encoder_weights=None, classes=1)
    net.load_state_dict(torch.load(DI / "unet_modelos" / "unet_final.pt", map_location="cpu"))
    net.eval()
    sam = SamPredictor(sam_model_registry["vit_b"](checkpoint=str(RAIZ / "models" / "sam" / "sam_vit_b_01ec64.pth")))
    vc = pd.read_csv(TA / "3.1-jep-tamano-calibrador" / "validacion_calibrada.csv")
    factores = {k: vc[vc["metodo"] == EN_TABLAS[k]].set_index("descriptor")["factor_final"].to_dict() for k in METODOS}
    cf = pd.read_csv(TA / "3.2-jep-color-rhs" / "color_por_flor.csv")
    cf = cf[(cf["metodo"] == "clásico") & cf["emparejamiento"].isin(["protocolo", "supuesto_confirmatorio"])]
    rhs = pd.read_csv(TA / "0.5-jep-inventario-color" / "rhs_por_flor.csv")
    col = cf.merge(rhs, on=["accesion", "rep"], how="inner").dropna(subset=["petalo_L_primera", "petalo_a_primera", "petalo_b_primera", "codigo_estandarte"])
    f46 = pd.read_csv(TA / "3.1-jep-tamano-calibrador" / "descriptores_f46v2_por_flor.csv")
    return {"ns_rf": ns_rf, "rf": joblib.load(DI / "rf_modelos" / "rf_final.joblib"), "net": net, "sam": sam, "ns_sam": ns_sam,
            "factores": factores, "coleccion": col, "paleta": pd.read_csv(TA / "3.2-jep-color-rhs" / "paleta_global.csv"),
            "f46": f46[f46["metodo"] == "U-Net"]}


def leer_entrada(ruta):
    """RAW (.CR3): color lineal y visible del pipeline. JPG o PNG: reducido a 1500 px y linealizado (color no calibrado como el RAW)."""
    ruta = Path(ruta)
    if ruta.suffix.lower() == ".cr3":
        lin, vis = PF.rv.leer_raw_par(str(ruta))
        return lin, vis, "RAW"
    img = Image.open(ruta).convert("RGB")
    f = 1500 / max(img.size)
    if f < 1:
        img = img.resize((round(img.width * f), round(img.height * f)), Image.LANCZOS)
    vis = np.ascontiguousarray(np.asarray(img))
    x = vis.astype(np.float32) / 255
    lin = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4).astype(np.float32)
    return lin, vis, "JPG"


def mascara_reglas(fondo, vis, k, cierre=15):
    """La máscara del clásico para un umbral k dado (el mismo paso que segmentar_flor repite de k = 2 a 40)."""
    x0, x1, d, med, mad = fondo
    m = (d > med + k * mad).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((cierre, cierre), np.uint8))
    full = np.zeros(vis.shape[:2], np.uint8)
    full[:, x0:x1] = m
    mm = PF.limpiar_mascara(full, vis, x0, x1)
    return None if mm is None else (np.asarray(mm) > 0)


def posprocesar(m):
    return np.asarray(MF.posprocesar(np.asarray(m))) > 0


def _medidas(m, s, vis, fac):
    m8 = np.asarray(m).astype(np.uint8)
    e = MF.eje_anatomico_v3(m8, s, vis)
    a, q1, q2 = MF.ancho_estandarte(m8, e, s)
    return {"largo": e["largo"] * fac["largo"], "ancho": a * fac["ancho"], "punta": e["punta"], "extremo": e.get("fuente", "")}


def preparar_giro(R):
    """Giro con el pedúnculo abajo (eje de la U-Net) y recorte a la unión de las máscaras; el mismo para todas las capas."""
    try:
        mu = R["metodos"]["unet"]
        m = mu["mascara"].astype(np.uint8)
        punta = np.asarray(mu["medidas"]["punta"], float)
    except (KeyError, TypeError):
        return None
    mo = cv2.moments(m, binaryImage=True)
    cen = np.array([mo["m10"] / mo["m00"], mo["m01"] / mo["m00"]])
    vt = punta - cen
    phi = np.pi / 2 - np.arctan2(vt[1], vt[0])
    Rm = np.array([[np.cos(phi), -np.sin(phi)], [np.sin(phi), np.cos(phi)]])
    H, W = m.shape
    esq = (np.array([[0, 0], [W, 0], [0, H], [W, H]]) - cen) @ Rm.T
    mn = esq.min(0)
    tam = tuple(np.ceil(esq.max(0) - mn).astype(int))
    Mt = np.hstack([Rm, (-Rm @ cen - mn)[:, None]])
    union = np.zeros_like(m)
    for k in METODOS:
        if "mascara" in R["metodos"].get(k, {}):
            union |= R["metodos"][k]["mascara"].astype(np.uint8)
    u = cv2.warpAffine(union, Mt, tam, flags=cv2.INTER_NEAREST)
    yy, xx = np.nonzero(u)
    mg = 40
    return {"M": Mt, "tam": tam, "caja": (max(yy.min() - mg, 0), min(yy.max() + mg + 1, tam[1]), max(xx.min() - mg, 0), min(xx.max() + mg + 1, tam[0]))}


def orientar(img, G, vecino=False):
    a = np.asarray(img)
    if a.dtype == bool:
        a, vecino = a.astype(np.uint8), True
    if G is None:
        return a
    g = cv2.warpAffine(a, G["M"], G["tam"], flags=cv2.INTER_NEAREST if vecino else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    y0, y1, x0, x1 = G["caja"]
    return g[y0:y1, x0:x1]


def analizar(ruta, M, log=lambda texto, seg=None: print(texto, seg), nombre=None):
    """Analiza una foto con los cuatro métodos; log(texto, segundos) escribe cada paso en la terminal de la aplicación."""
    R = {"metodos": {}, "nombre": nombre or Path(ruta).name}
    t_ini = time.perf_counter()
    t = time.perf_counter()
    lin, vis, tipo = leer_entrada(ruta)
    H, W = vis.shape[:2]
    R.update(vis=vis, tipo=tipo)
    log(f"leyendo {R['nombre']} ({tipo}): {W} x {H} px", time.perf_counter() - t)
    t = time.perf_counter()
    bb = PF.bbox_colorchecker(vis)
    cu = PF.mascara_cuadro(vis, bb)
    if cu is not None:
        (_, _), (wq, hq), _ = cv2.minAreaRect(cu)
        s, escala = ((wq + hq) / 2) / PF.LADO_CUADRO_MM, "cuadro de 2 cm"
    else:
        s, escala = PF.PX_MM_GLOBAL, "sin cuadro: escala del fotobox, no fiable con otra cámara"
    R.update(bb=bb, cuadro=cu, s=s, escala=escala)
    log(f"carta de color: {'detectada' if bb is not None else 'no detectada'} · escala {s:.2f} px/mm ({escala})", time.perf_counter() - t)
    log("reglas: fondo local (polinomio Lab) y barrido del umbral k = 2…40")
    t = time.perf_counter()
    try:
        x0, x1, d, med, mad = PF.distancia_fondo_local(vis, bb, cu, PF.mascara_referencia(vis, bb, cu))
        m_sel, k_sel, _ = PF.segmentar_flor(vis, bb, cu)
        m_sel = np.asarray(m_sel) > 0
        m_fin, quit = RCF.quitar_halo(vis, m_sel, s)
        m_fin = np.asarray(m_fin) > 0
        dz = np.zeros((H, W), np.float32)
        dz[:, x0:x1] = np.clip((d - med) / (mad + 1e-9), 0, 200)
        fondo = (x0, x1, d, med, mad)
        curva = []
        for k in PF.KS_FONDO:
            mm = mascara_reglas(fondo, vis, float(k))
            if mm is not None:
                curva.append((float(k), float(mm.sum() / s ** 2)))
        R["metodos"]["clasico"] = {"mascara": m_fin, "dist": dz, "fondo": fondo, "k": float(k_sel), "halo_mm2": float(quit / s ** 2), "curva": curva}
        log(f"<span class='ok'>✓</span> reglas: umbral elegido k = {k_sel:.0f} · sombra retirada {quit / s ** 2:.0f} mm²", time.perf_counter() - t)
    except Exception as e:
        R["metodos"]["clasico"] = {"error": f"{type(e).__name__}: {e}"}
        log(f"<span class='err'>✗</span> reglas: {type(e).__name__}", time.perf_counter() - t)
    log("random forest: 31 rasgos por píxel (color, textura, bordes, distancia al fondo)")
    t = time.perf_counter()
    X, nom = M["ns_rf"]["rasgos_pixel_v2"](vis)
    P = M["rf"].predict_proba(X)[:, 1].reshape(H, W).astype(np.float32)
    rasgos = {n: X[:, nom.index(n)].reshape(H, W).astype(np.float32) for n in ("L", "b", "L_std4", "dist_fondo") if n in nom}
    del X
    R["metodos"]["rf"] = {"prob": P, "rasgos": rasgos, "n_rasgos": len(nom), "mascara": posprocesar(P > 0.5)}
    log("<span class='ok'>✓</span> random forest: 100 árboles votan píxel a píxel", time.perf_counter() - t)
    log("u-net: codificador MobileNetV2 (5 etapas) y decodificador en U")
    t = time.perf_counter()
    Hp, Wp = int(np.ceil(H / 32) * 32), int(np.ceil(W / 32) * 32)
    x = np.pad((vis.astype(np.float32) / 255 - MF.MEDIA) / MF.DE, ((0, Hp - H), (0, Wp - W), (0, 0)), mode="reflect")
    xt = torch.from_numpy(x.transpose(2, 0, 1)[None].copy()).float()
    with torch.no_grad():
        feats = M["net"].encoder(xt)
        p = torch.sigmoid(M["net"](xt))[0, 0, :H, :W].numpy().astype(np.float32)
    etapas = [cv2.resize(f[0].abs().mean(0).numpy().astype(np.float32), (Wp, Hp))[:H, :W] for f in feats[1:] if f.dim() == 4]
    canales = [int(f.shape[1]) for f in feats[1:] if f.dim() == 4]
    R["metodos"]["unet"] = {"prob": p, "etapas": etapas, "canales": canales, "mascara": posprocesar(p > 0.5)}
    log("<span class='ok'>✓</span> u-net: probabilidad de flor en cada píxel", time.perf_counter() - t)
    log("sam: codificando la imagen (ViT-B) e indicación tomada de las reglas")
    t = time.perf_counter()
    base_ok = "mascara" in R["metodos"]["clasico"]
    base = R["metodos"]["clasico"]["mascara"] if base_ok else R["metodos"]["unet"]["mascara"]
    caja, punto, _ = M["ns_sam"]["indicacion"](base)
    M["sam"].set_image(vis)
    masks, scores, _ = M["sam"].predict(point_coords=punto, point_labels=np.array([1]), box=caja, multimask_output=True)
    i = int(np.argmax(scores))
    R["metodos"]["sam"] = {"candidatas": [np.asarray(m_) > 0 for m_ in masks], "puntuaciones": [float(v) for v in scores], "elegida": i, "caja": caja,
                           "punto": punto, "indicacion_de": "las reglas" if base_ok else "la U-Net (las reglas fallaron)", "mascara": posprocesar(masks[i])}
    log(f"<span class='ok'>✓</span> sam: 3 candidatas; elegida la {i + 1} (IoU estimada {scores[i]:.3f})", time.perf_counter() - t)
    t = time.perf_counter()
    for k in METODOS:
        D = R["metodos"][k]
        if "mascara" in D:
            try:
                D["medidas"] = _medidas(D["mascara"], s, vis, M["factores"][k])
            except Exception as e:
                D["medidas"] = {"error": f"{type(e).__name__}: {e}"}
    um = R["metodos"]["unet"].get("medidas", {})
    log(f"<span class='ok'>✓</span> medidas (F-46, calibradas F-48): U-Net largo {um.get('largo', float('nan')):.1f} mm · ancho {um.get('ancho', float('nan')):.1f} mm", time.perf_counter() - t)
    t = time.perf_counter()
    m = R["metodos"]["unet"]["mascara"].astype(np.uint8)
    ml = m if m.shape == lin.shape[:2] else cv2.resize(m, (lin.shape[1], lin.shape[0]), interpolation=cv2.INTER_NEAREST)
    g, fuente_g = RCF.rc.gris_observado(lin, vis)
    col = RCF.color_petalo(lin, ml * 255, g)
    fac = RCF.cal.a_lineal(RCF.cal.REFERENCIA[RCF.rc.IDX_GRIS]) / np.maximum(g, 1e-9)
    me = cv2.erode(ml * 255, np.ones((7, 7), np.uint8))
    usar = me if (me > 0).sum() > 500 else ml * 255
    px = np.clip(RCF.cal.a_srgb(np.clip((lin[usar > 0] * fac) @ RCF.rc.MATRIZ, 0, None)), 0, 255)
    lab = rgb2lab((px / 255).reshape(-1, 1, 3)).reshape(-1, 3)
    centros = M["paleta"][["L", "a", "b"]].to_numpy(float)
    asig = np.argmin(((lab[:, None, :] - centros[None]) ** 2).sum(2), 1)
    prop = np.bincount(asig, minlength=len(centros)) / max(len(asig), 1)
    grupo = PF.grupo_de(PF.color_central(lin, vis, bb, cu))
    C = M["coleccion"]
    dE = np.sqrt((C["petalo_L_primera"] - col["petalo_L"]) ** 2 + (C["petalo_a_primera"] - col["petalo_a"]) ** 2 + (C["petalo_b_primera"] - col["petalo_b"]) ** 2)
    R["color"] = {"L": col["petalo_L"], "a": col["petalo_a"], "b": col["petalo_b"], "grupo": GRUPO.get(grupo, grupo), "fuente_gris": fuente_g,
                  "paleta": prop, "vecinos": C.assign(dE=dE).nsmallest(5, "dE")}
    log(f"<span class='ok'>✓</span> color del pétalo: L* {col['petalo_L']:.0f} · a* {col['petalo_a']:.0f} · b* {col['petalo_b']:.0f} · {GRUPO.get(grupo, grupo)}", time.perf_counter() - t)
    foto = Path(R["nombre"]).stem.upper() + ".JPG"
    ref = M["f46"][M["f46"]["primera_foto"].str.upper() == foto]
    R["referencia"] = None if ref.empty else {"accesion": ref.iloc[0]["accesion"], "cal_largo": float(ref.iloc[0]["cal_largo"]), "cal_ancho": float(ref.iloc[0]["cal_ancho"])}
    R["giro"] = preparar_giro(R)
    R["total"] = time.perf_counter() - t_ini
    log(f"<span class='ok'>listo</span> en {R['total']:.1f} s", None)
    return R