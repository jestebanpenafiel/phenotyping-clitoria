# destino: web/servidor.py
"""Sitio web del proyecto (FastAPI): portada con la flor real en 3D, la colección en un mapamundi y los flujos de trabajo.

Ejecutar desde la raíz del repositorio:  python web/servidor.py      (abre http://127.0.0.1:8000)

No recalcula nada validado: lee las tablas de results/, las cifras de docs/cifras_clave.csv (F-21), las fotos y máscaras de data/interim/ y el
pasaporte de metadata/. Lo que genera (recortes de fotos, texturas de la flor 3D) va a web/cache/, que no se versiona. Si una tabla o una
columna no está, la API lo dice en /api/diagnostico y sigue con lo demás.
"""
import asyncio
import base64
import io
import threading
import time
import uuid
from contextlib import asynccontextmanager
import json
import math
import re
import sys
import unicodedata
import webbrowser
import zlib
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
WEB = Path(__file__).resolve().parent
ESTATICO = WEB / "static"
CACHE = WEB / "cache"
CACHE.mkdir(exist_ok=True)
T = RAIZ / "results" / "tables"
TA = T / "articulo"
DI = RAIZ / "data" / "interim"
sys.path.insert(0, str(RAIZ / "scripts"))
DIAG = {}
FLOR_PORTADA = "IMG_0469"   # CIAT32162: de la muestra (5.0) y con anotación manual de partes (1.3)
PEQUENAS = {"CIAT19213", "CIAT32197", "CIAT19212", "CIAT32196", "CIAT19221"}   # blancas pequeñas (4.2, 5.4-C02)
ESTADO_MCPD = {100: "silvestre", 110: "silvestre natural", 120: "silvestre seminatural", 130: "silvestre seminatural, hábitat sembrado",
               200: "maleza", 300: "cultivar tradicional o variedad local", 400: "material de mejoramiento o investigación",
               410: "línea de mejoramiento", 500: "cultivar mejorado", 999: "otro"}

MODELOS = {"estado": "sin cargar", "M": None, "error": None}


def precargar_modelos():
    """Carga una sola vez los cuatro modelos de app/motor.py (reglas, Random Forest, U-Net y SAM), en segundo plano al arrancar."""
    if MODELOS["estado"] in ("cargando", "listos"):
        return
    MODELOS["estado"] = "cargando"
    try:
        sys.path.insert(0, str(RAIZ / "app"))
        import motor
        MODELOS["M"] = motor.cargar_modelos()
        MODELOS["estado"] = "listos"
    except Exception as e:
        MODELOS["estado"], MODELOS["error"] = "error", f"{type(e).__name__}: {e}"


@asynccontextmanager
async def ciclo(app_):
    threading.Thread(target=precargar_modelos, daemon=True).start()
    yield


app = FastAPI(title="Clitoria ternatea · fenotipado por imagen", version="1.1", lifespan=ciclo,
              description="API del proyecto final de Sistemas Inteligentes: colección, fotos, flor 3D y medición de una flor con cuatro métodos.")


# ---------------------------------------------------------------- utilidades
def leer(p, **kw):
    try:
        return pd.read_csv(p, encoding="utf-8-sig", low_memory=False, **kw)
    except Exception as e:
        DIAG[str(Path(p).relative_to(RAIZ))] = f"no se pudo leer: {type(e).__name__}: {e}"
        return None


def norm_id(s):
    return re.sub(r"[\s\-_.]", "", str(s).upper())


def norm_txt(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def pref(df, nombres):
    """La columna cuyo nombre coincide mejor con alguno de los nombres (exacto, después prefijo, después contenido)."""
    if df is None:
        return None
    cols = {c.lower(): c for c in df.columns}
    for regla in (lambda c, n: c == n, lambda c, n: c.startswith(n), lambda c, n: n in c):
        for n in nombres:
            for cl, c in cols.items():
                if regla(cl, n):
                    return c
    return None


def mejor_id(df, ids):
    """La columna de texto cuyos valores, normalizados, coinciden con más accesiones del proyecto."""
    mejor, n_mejor = None, 0
    for c in df.columns:
        if pd.api.types.is_numeric_dtype(df[c]) or pd.api.types.is_bool_dtype(df[c]):
            continue
        n = df[c].dropna().map(norm_id).isin(ids).sum()
        if n > n_mejor:
            mejor, n_mejor = c, n
    return mejor


def limpio(x):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return None
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if np.isnan(x) else float(x)
    return x


def lab_a_hex(L, a, b):
    from skimage.color import lab2rgb
    rgb = np.clip(lab2rgb(np.array([[[L, a, b]]], float))[0, 0], 0, 1)
    return "#%02x%02x%02x" % tuple(int(round(c * 255)) for c in rgb)


def png_b64(arr):
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


# ---------------------------------------------------------------- países (centroides para las accesiones sin coordenadas)
@lru_cache
def paises():
    p = ESTATICO / "vendor" / "paises.js"
    if not p.exists():
        DIAG["web/static/vendor/paises.js"] = "no existe: no hay centroides de país"
        return {}
    txt = p.read_text(encoding="utf-8")
    g = json.loads(txt[txt.index("{"): txt.rindex("}") + 1])
    idx = {}
    for f in g["features"]:
        pr = f["properties"]
        for k in ("ISO_A3", "ADM0_A3", "NAME", "NAME_LONG", "NAME_ES", "NAME_EN"):
            if pr.get(k) and pr[k] != "-99":
                idx[norm_txt(pr[k])] = (pr.get("NAME_ES") or pr.get("NAME"), pr.get("LABEL_X"), pr.get("LABEL_Y"))
    return idx


# ---------------------------------------------------------------- la colección
@lru_cache
def coleccion():
    acc = leer(T / "tabla_accesiones_media.csv")
    ca = pref(acc, ["accesion", "accession"])
    base = pd.DataFrame({"accesion": acc[ca].astype(str).values})
    base["_id"] = base["accesion"].map(norm_id)
    ids = set(base["_id"])
    # pasaporte
    ps = leer(RAIZ / "metadata" / "ternatea_con_pasaporte.csv")
    campos = {"lat": ["declatitude", "latitude", "latitud", "lat_dec", "lat"], "lon": ["declongitude", "longitude", "longitud", "lon_dec", "long", "lon"],
              "elevacion": ["elevation", "elevacion", "elev", "altitude", "altitud"], "fecha_colecta": ["colldate", "collection_date", "fecha_colecta", "colldate"],
              "fecha_adquisicion": ["acqdate", "acquisition_date"], "sitio": ["collsite", "collection_site", "sitio", "locality"],
              "estado": ["sampstat", "biological_status", "estado_biologico", "sample_status"], "nombre": ["accename", "accession_name", "nombre"],
              "donante": ["donorname", "donor_name", "donor"], "pais_pasaporte": ["origcty", "origin_country", "orig_cty", "country", "pais"],
              "instituto": ["instcode", "institute"], "genero_especie": ["taxon", "species", "genus"]}
    encontrados = {}
    if ps is not None:
        idc = mejor_id(ps, ids)
        DIAG["pasaporte: columna de accesión"] = idc
        if idc:
            ps = ps.assign(_id=ps[idc].map(norm_id)).drop_duplicates("_id").set_index("_id")
            for k, nombres in campos.items():
                c = pref(ps.drop(columns=[idc]), nombres)
                encontrados[k] = c
                base[k] = base["_id"].map(ps[c]) if c else None
    DIAG["pasaporte: columnas usadas"] = encontrados
    if "origin_country" in acc.columns:
        base["pais_tabla"] = acc["origin_country"].values
    # coordenadas: del pasaporte; si no, centro del país (aproximada)
    idx = paises()
    lat = pd.to_numeric(base.get("lat"), errors="coerce") if "lat" in base else pd.Series(np.nan, index=base.index)
    lon = pd.to_numeric(base.get("lon"), errors="coerce") if "lon" in base else pd.Series(np.nan, index=base.index)
    ok = lat.between(-90, 90) & lon.between(-180, 180) & ~((lat == 0) & (lon == 0))
    base["lat"], base["lon"] = lat.where(ok), lon.where(ok)
    base["coord_fuente"] = np.where(ok, "pasaporte", None)
    pais_txt = []
    for i, r in base.iterrows():
        cand = [r.get("pais_tabla"), r.get("pais_pasaporte")]
        p = next((idx[norm_txt(c)] for c in cand if c is not None and not (isinstance(c, float) and math.isnan(c)) and norm_txt(c) in idx), None)
        pais_txt.append(p[0] if p else next((c for c in cand if isinstance(c, str) and c.strip()), None))
        if not ok.iloc[i] and p and p[1] is not None:
            h = (zlib.crc32(r["_id"].encode()) % 1000) / 1000.0
            base.at[i, "lat"] = p[2] + 1.2 * math.sin(h * 6.283)
            base.at[i, "lon"] = p[1] + 1.2 * math.cos(h * 6.283)
            base.at[i, "coord_fuente"] = "centro del país (aproximada)"
    base["pais"] = pais_txt
    # descriptores manuales y de imagen (medias por accesión)
    for k, c in {"largo_manual": "flor_man_flower_length_mm", "ancho_manual": "flor_man_flower_width_mm",
                 "largo_imagen": "flor_largo_mm", "ancho_imagen": "flor_ancho_mm"}.items():
        base[k] = acc[c].values if c in acc.columns else None
    # factores (4.1): grupo de color F-10 y alas agrandadas; tipo floral (4.2)
    fa = leer(TA / "4.1-jep-descriptores-accesion" / "factores_accesion.csv")
    if fa is not None:
        fa = fa.assign(_id=fa[pref(fa, ["accesion"])].map(norm_id)).set_index("_id")
        base["grupo_color"] = base["_id"].map(fa["grupo_color_F10"]) if "grupo_color_F10" in fa else None
        base["alas_agrandadas"] = base["_id"].map(fa["alas_agrandadas"].astype(str).str.lower().eq("true")) if "alas_agrandadas" in fa else False
    def tipo(r):
        if r["_id"] in PEQUENAS:
            return "blanca pequeña"
        if str(r.get("grupo_color")) == "blanca/crema":
            return "blanca grande"
        if bool(r.get("alas_agrandadas")) is True:
            return "alas agrandadas"
        return "de color" if r.get("grupo_color") is not None else None
    base["tipo"] = base.apply(tipo, axis=1)
    # color del pétalo (3.2, reglas, primera foto) y código RHS (0.5)
    cf = leer(TA / "3.2-jep-color-rhs" / "color_por_flor.csv")
    if cf is not None:
        cf = cf[cf["metodo"] == "clásico"]
        med = cf.groupby(cf["accesion"].map(norm_id))[["petalo_L_primera", "petalo_a_primera", "petalo_b_primera"]].median()
        base = base.join(med, on="_id")
    rh = leer(TA / "0.5-jep-inventario-color" / "rhs_por_flor.csv")
    if rh is not None:
        moda = lambda s: s.dropna().mode().iloc[0] if s.dropna().size else None  # noqa: E731
        g = rh.groupby(rh["accesion"].map(norm_id))
        base["rhs_codigo"] = base["_id"].map(g["codigo_estandarte"].agg(moda)) if "codigo_estandarte" in rh else None
        base["rhs_grupo"] = base["_id"].map(g["grupo_carta"].agg(moda)) if "grupo_carta" in rh else None
    # fotos (primera foto de cada flor, 3.1) y conjunto de la partición (1.0)
    f46 = leer(TA / "3.1-jep-tamano-calibrador" / "descriptores_f46v2_por_flor.csv")
    if f46 is not None:
        u = f46[f46["metodo"] == "U-Net"]
        fotos = u.groupby(u["accesion"].map(norm_id))["primera_foto"].apply(lambda s: [str(x)[:-4] for x in s.dropna()])
        base["fotos"] = base["_id"].map(fotos)
    pa = leer(TA / "1.0-jep-particion-accesion" / "particion_accesiones.csv")
    if pa is not None:
        base["conjunto"] = base["_id"].map(pa.assign(_id=pa[pref(pa, ["accesion"])].map(norm_id)).set_index("_id")[pref(pa, ["conjunto"])])
    DIAG["colección"] = {"accesiones": len(base), "con coordenadas del pasaporte": int((base["coord_fuente"] == "pasaporte").sum()),
                         "con centro del país": int((base["coord_fuente"] == "centro del país (aproximada)").sum()),
                         "sin origen": int(base["coord_fuente"].isna().sum())}
    return base


def ficha(r):
    d = {k: limpio(r.get(k)) for k in ("accesion", "lat", "lon", "coord_fuente", "pais", "sitio", "elevacion", "fecha_colecta", "fecha_adquisicion", "nombre",
                                        "donante", "instituto", "tipo", "grupo_color", "rhs_codigo", "rhs_grupo", "conjunto", "largo_manual", "ancho_manual",
                                        "largo_imagen", "ancho_imagen")}
    est = limpio(r.get("estado"))
    try:
        d["estado"] = ESTADO_MCPD.get(int(float(est)), str(est)) if est is not None else None
    except (TypeError, ValueError):
        d["estado"] = est
    L, a, b = (limpio(r.get(k)) for k in ("petalo_L_primera", "petalo_a_primera", "petalo_b_primera"))
    d["color"] = {"L": L, "a": a, "b": b, "hex": lab_a_hex(L, a, b)} if None not in (L, a, b) else None
    d["fotos"] = r.get("fotos") if isinstance(r.get("fotos"), list) else []
    d["alas_agrandadas"] = bool(r.get("alas_agrandadas")) if r.get("alas_agrandadas") is not None else None
    return d


# ---------------------------------------------------------------- fotos orientadas (pedúnculo abajo)
@lru_cache
def escalas():
    rf = leer(T / "rasgos_flores.csv")
    if rf is None:
        return {}
    return dict(zip(rf["archivo_original"].astype(str).str[:-4], rf["px_por_mm"]))


def cargar_foto(stem):
    pv = DI / "cache_flores" / "vis" / f"{stem}.png"
    pm = DI / "mascaras_metodos" / "unet" / f"{stem}.png"
    if not pv.exists() or not pm.exists():
        raise HTTPException(404, f"no hay foto o máscara para {stem}")
    vis = cv2.cvtColor(cv2.imread(str(pv)), cv2.COLOR_BGR2RGB)
    m = (cv2.imread(str(pm), cv2.IMREAD_GRAYSCALE) > 0).astype(np.uint8)
    if m.shape != vis.shape[:2]:
        m = cv2.resize(m, (vis.shape[1], vis.shape[0]), interpolation=cv2.INTER_NEAREST)
    return vis, m


def giro(stem, vis, m):
    """Matriz afín que gira la foto con el pedúnculo abajo (eje anatómico de 3.1, F-46) y recorta a la flor con margen."""
    s = float(escalas().get(stem, 7.6245))
    try:
        import medir_flor as MF
        punta = np.asarray(MF.eje_anatomico_v3(m, s, vis)["punta"], float)
    except Exception:
        punta = None
    mo = cv2.moments(m, binaryImage=True)
    cen = np.array([mo["m10"] / mo["m00"], mo["m01"] / mo["m00"]])
    phi = 0.0 if punta is None else math.pi / 2 - math.atan2(punta[1] - cen[1], punta[0] - cen[0])
    R = np.array([[math.cos(phi), -math.sin(phi)], [math.sin(phi), math.cos(phi)]])
    H, W = m.shape
    esq = (np.array([[0, 0], [W, 0], [0, H], [W, H]]) - cen) @ R.T
    mn = esq.min(0)
    tam = tuple(int(x) for x in np.ceil(esq.max(0) - mn))
    M = np.hstack([R, (-R @ cen - mn)[:, None]])
    mr = cv2.warpAffine(m, M, tam, flags=cv2.INTER_NEAREST)
    yy, xx = np.nonzero(mr)
    mg = int(0.08 * max(np.ptp(yy), np.ptp(xx)))
    caja = (max(yy.min() - mg, 0), min(yy.max() + mg + 1, tam[1]), max(xx.min() - mg, 0), min(xx.max() + mg + 1, tam[0]))
    return M, tam, caja, s


def aplicar(img, M, tam, caja, vecino=False):
    g = cv2.warpAffine(img, M, tam, flags=cv2.INTER_NEAREST if vecino else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    y0, y1, x0, x1 = caja
    return g[y0:y1, x0:x1]


@app.get("/api/foto/{stem}", summary="Foto de una flor, girada con el pedúnculo abajo y recortada (JPEG)")
def foto(stem: str, tam: int = 520):
    stem = re.sub(r"[^\w]", "", stem)
    destino = CACHE / f"foto_{stem}_{tam}.jpg"
    if not destino.exists():
        vis, m = cargar_foto(stem)
        M, t, caja, _ = giro(stem, vis, m)
        rec = aplicar(vis, M, t, caja)
        f = tam / max(rec.shape[:2])
        rec = cv2.resize(rec, (round(rec.shape[1] * f), round(rec.shape[0] * f)), interpolation=cv2.INTER_AREA)
        Image.fromarray(rec).save(destino, quality=88)
    return FileResponse(destino, media_type="image/jpeg")


# ---------------------------------------------------------------- flor 3D: textura real, relieve de la máscara y capas de las partes
def partes_referencia(stem):
    """La anotación manual de partes (1.3), si existe: 1 pigmentado, 3 zona clara, 4 verde (F-41)."""
    for p in DI.rglob(f"{stem}*.png"):
        ruta = str(p.relative_to(RAIZ)).lower()
        if "parte" not in ruta:
            continue
        a = np.array(Image.open(p))
        a = a[..., 0] if a.ndim == 3 else a
        vals = set(np.unique(a).tolist())
        if vals <= {0, 1, 2, 3, 4, 255} and len(vals - {0}) >= 2:
            DIAG[f"partes de {stem}"] = str(p.relative_to(RAIZ))
            return a
    return None


def partes_reglas(vis, m):
    """Si no hay anotación: las reglas de color de recalcular_flores.color_petalo (pigmentado: croma ≥ 10 y tono ≥ 200; verde: croma ≥ 15 y tono 85-170)."""
    from skimage.color import rgb2lab
    lab = rgb2lab(vis.astype(float) / 255)
    C = np.hypot(lab[..., 1], lab[..., 2])
    h = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    out = np.where((C >= 15) & (h >= 85) & (h < 170), 4, np.where((C >= 10) & (h >= 200), 1, 3)).astype(np.uint8)
    return out * m


def medidas_accesion(acc):
    """Medias del calibrador para la flor de la portada: largo y ancho de la flor (tabla de accesiones) y largo y ancho del ala (archivo manual)."""
    out = {}
    b = coleccion()
    r = b[b["_id"] == norm_id(acc)]
    if len(r):
        out["largo_cal"], out["ancho_cal"] = limpio(r.iloc[0].get("largo_manual")), limpio(r.iloc[0].get("ancho_manual"))
    try:
        fl = pd.read_excel(RAIZ / "metadata" / "DATOS_CLITORIA_REVISADO.xlsx", sheet_name="Flowers")
        ca = pref(fl, ["accession number", "accession"])
        g = fl[fl[ca].map(norm_id) == norm_id(acc)]
        for k, nombres in (("ala_ancho_cal", ["wing width"]), ("ala_largo_cal", ["wing length"]), ("estandarte_ancho_cal", ["standard width", "banner width"]),
                           ("estandarte_largo_cal", ["standard length", "banner length"])):
            c = pref(fl, nombres)
            if c is not None:
                out[k] = limpio(pd.to_numeric(g[c], errors="coerce").mean())
        out["n_flores_cal"] = int(len(g))
    except Exception as e:
        DIAG["medidas de la portada"] = f"{type(e).__name__}: {e}"
    return out


def poligono_ala(xc, yb, W, Hs, lado):
    """Contorno de un ala (obovado-oblongo, como en las floras), en píxeles de la foto girada: nace junto a la base del estandarte y sube abriéndose."""
    s = np.linspace(0, 1, 40)
    largo, ancho = 0.54 * Hs, 0.13 * W
    medio = ancho * (0.30 + 0.70 * np.sin(np.pi * np.clip(s, 0, 1) ** 0.75))
    ang = np.radians(10) * lado
    eje = np.stack([xc + lado * 0.08 * W + np.sin(ang) * largo * s, yb - 0.04 * Hs - np.cos(ang) * largo * s], 1)
    nrm = np.array([np.cos(ang), np.sin(ang)])
    izq, der = eje - medio[:, None] * nrm, eje + medio[:, None] * nrm
    return np.vstack([izq, der[::-1]]).astype(np.int32)


@app.get("/api/flor3d/{stem}", summary="Datos del modelo botánico de la flor: texturas, máscaras de los órganos, colores y medidas")
def flor3d(stem: str = FLOR_PORTADA, lado: int = 640):
    """El modelo 3D se arma en el navegador con cinco órganos (estandarte, dos alas, quilla, cáliz con bractéolas y pedúnculo). Aquí se preparan:
    la foto girada con el pedúnculo abajo (textura), la misma foto con las alas y la quilla rellenadas (para el estandarte cuando se separan), una
    imagen con las máscaras de cada órgano (R estandarte, G alas y quilla, B cáliz y pedúnculo), los colores de las caras que no se ven y las medidas
    del calibrador. La silueta, el tamaño y el color son medidos; la curvatura y las piezas ocultas siguen la descripción botánica."""
    stem = re.sub(r"[^\w]", "", stem)
    destino = CACHE / f"flor3d_v6_{stem}_{lado}.json"
    if destino.exists():
        return JSONResponse(json.loads(destino.read_text(encoding="utf-8")))
    vis, m = cargar_foto(stem)
    M, t_, caja, s = giro(stem, vis, m)
    pr = partes_referencia(stem)
    fuente = "anotación manual de partes (1.3)"
    if pr is None or pr.shape != m.shape:
        pr, fuente = partes_reglas(vis, m), "reglas de color (sin anotación manual)"
    rv, rm, rp = aplicar(vis, M, t_, caja), aplicar(m, M, t_, caja, True), aplicar(pr, M, t_, caja, True)
    f = lado / max(rv.shape[:2])
    nuevo = (round(rv.shape[1] * f), round(rv.shape[0] * f))
    rv = cv2.resize(rv, nuevo, interpolation=cv2.INTER_AREA)
    rm = cv2.resize(rm, nuevo, interpolation=cv2.INTER_NEAREST)
    rp = cv2.resize(rp, nuevo, interpolation=cv2.INTER_NEAREST) * rm
    verde = ((rp == 4) & (rm > 0)).astype(np.uint8)
    nv, ccv, stv, cenv = cv2.connectedComponentsWithStats(verde)
    if nv > 1:   # el cáliz y el pedúnculo: el componente verde mayor, en la mitad inferior; los píxeles verdes sueltos vuelven al pétalo
        k = 1 + np.argmax(stv[1:, cv2.CC_STAT_AREA])
        verde = (ccv == k).astype(np.uint8) if cenv[k][1] > 0.5 * rm.shape[0] else np.zeros_like(verde)
    petalo = ((rm > 0) & (verde == 0)).astype(np.uint8)
    n, cc, st, _ = cv2.connectedComponentsWithStats(petalo)
    if n > 1:
        petalo = (cc == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    ys, xs = np.nonzero(petalo)
    y_apice, y_fondo = int(ys.min()), int(ys.max())
    yv = np.nonzero(verde.any(axis=1))[0]
    y_base = int(yv.min()) if len(yv) else y_fondo
    W, Hs = float(xs.max() - xs.min()), float(max(y_base - y_apice, 1))
    xc = float(xs[ys > y_apice + 0.5 * Hs].mean()) if (ys > y_apice + 0.5 * Hs).any() else float(xs.mean())
    organos = np.zeros_like(rm)
    for lado_, cod in ((-1, 85), (1, 170)):
        capa = np.zeros_like(rm)
        cv2.fillPoly(capa, [poligono_ala(xc, y_base, W, Hs, lado_)], 1)
        organos[(capa > 0) & (petalo > 0)] = cod
    quilla = np.zeros_like(rm)
    cv2.ellipse(quilla, (int(xc), int(y_base - 0.13 * Hs)), (max(int(0.06 * W), 2), max(int(0.14 * Hs), 2)), 0, 0, 360, 1, -1)
    organos[(quilla > 0) & (petalo > 0)] = 255
    # bajo las alas y la quilla, el estandarte continúa su mancha central blanca y amarilla hasta la uña (así lo describen las floras)
    oculto = cv2.dilate((organos > 0).astype(np.uint8), np.ones((7, 7), np.uint8))
    clara = rv[(rp == 3) & (petalo > 0)]
    c_mancha = np.median(clara, axis=0) if len(clara) > 50 else np.array([238, 236, 226], float)
    c_base = 0.65 * c_mancha + 0.35 * np.array([236, 214, 118], float)
    yy_ = np.arange(rv.shape[0], dtype=np.float32)[:, None, None]
    yo = np.nonzero(oculto.any(axis=1))[0]
    v_ = np.clip((yy_ - (yo.min() if len(yo) else 0)) / max(float(np.ptp(yo)) if len(yo) else 1.0, 1.0), 0, 1)
    relleno = (1 - v_) * c_mancha + v_ * c_base
    xx_ = np.arange(rv.shape[1], dtype=np.float32)[None, :]
    ang_ = np.arctan2(xx_ - xc, (y_base + 0.05 * Hs) - yy_[..., 0])
    venas = np.abs(np.cos(ang_ * 26)) ** 18 * np.clip((y_base - yy_[..., 0]) / Hs, 0, 1)    # nervaduras que convergen en la garganta
    pig = np.median(rv[(rp == 1) & (petalo > 0)], axis=0) if ((rp == 1) & (petalo > 0)).any() else np.array([75, 65, 170], float)
    relleno = relleno * (1 - 0.35 * venas[..., None]) + pig * 0.35 * venas[..., None]
    a_ = np.clip(cv2.GaussianBlur(oculto.astype(np.float32), (0, 0), 8) * 1.25, 0, 0.92)[..., None]
    est = np.clip(rv * (1 - a_) + relleno * a_, 0, 255).astype(np.uint8)
    suave_ = lambda a: np.clip(cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.0) * 255, 0, 255).astype(np.uint8)  # noqa: E731
    tex = np.dstack([rv, suave_(rm)]).astype(np.uint8)
    tex_est = np.dstack([est, suave_(petalo)]).astype(np.uint8)
    masc = np.dstack([petalo * 255, organos, verde * 255]).astype(np.uint8)
    med = lambda sel: "#%02x%02x%02x" % tuple(int(v) for v in np.median(rv[sel], axis=0)) if sel.any() else None  # noqa: E731
    colores = {"verde": med(verde > 0) or "#6E9A3A", "ala": med(organos == 85) or "#5A4FB0", "quilla": med(organos == 255) or "#E8E4D8",
               "dorso": med((rp == 1) & (petalo > 0)) or "#3F3A93"}
    acc = None
    b = coleccion()
    fila = b[b["fotos"].map(lambda x: isinstance(x, list) and stem in x)] if "fotos" in b else b.iloc[:0]
    if len(fila):
        acc = fila["accesion"].iloc[0]
    area = {k: float((rp == v_).sum() / max(rm.sum(), 1)) for k, v_ in (("pigmentado", 1), ("zona_clara", 3), ("verde", 4))}
    res = {"foto": stem, "accesion": acc, "ancho": int(nuevo[0]), "alto": int(nuevo[1]), "mm_por_px": float(1 / (s * f)), "fuente_partes": fuente,
           "geometria": {"y_apice": y_apice, "y_base": y_base, "x_centro": xc, "ancho_estandarte_px": W, "alto_estandarte_px": Hs},
           "colores": colores, "proporcion": area, "medidas": medidas_accesion(acc) if acc else {},
           "textura": png_b64(tex), "textura_estandarte": png_b64(tex_est), "mascaras": png_b64(masc)}
    destino.write_text(json.dumps(res), encoding="utf-8")
    return JSONResponse(res)


# ---------------------------------------------------------------- cifras, colección y diagnóstico
@app.get("/api/resumen", summary="Cifras clave del proyecto (docs/cifras_clave.csv, F-21)")
def resumen():
    cc = leer(RAIZ / "docs" / "cifras_clave.csv")
    cif = {} if cc is None else {r["id"]: {"valor": limpio(pd.to_numeric(r["valor"], errors="coerce")), "cifra": r["cifra"], "unidad": limpio(r.get("unidad"))}
                                 for _, r in cc.iterrows()}
    b = coleccion()
    fila = b[b["fotos"].map(lambda x: isinstance(x, list) and FLOR_PORTADA in x)] if "fotos" in b else b.iloc[:0]
    return {"cifras": cif, "flor_portada": {"foto": FLOR_PORTADA, "accesion": fila["accesion"].iloc[0] if len(fila) else None},
            "coleccion": DIAG.get("colección")}


@app.get("/api/coleccion", summary="Todas las accesiones, con coordenadas, origen, colecta, tipo floral y descriptores")
def api_coleccion():
    b = coleccion()
    return {"accesiones": [ficha(r) for _, r in b.iterrows()], "resumen": DIAG.get("colección")}


@app.get("/api/accesion/{acc}", summary="Ficha de una accesión")
def api_accesion(acc: str):
    b = coleccion()
    r = b[b["_id"] == norm_id(acc)]
    if r.empty:
        raise HTTPException(404, f"no existe la accesión {acc}")
    return ficha(r.iloc[0])


@app.get("/api/diagnostico", summary="Qué datos encontró la API y qué columnas usó")
def diagnostico():
    coleccion(); paises()
    return DIAG



# ---------------------------------------------------------------- medir una flor (los cuatro métodos de app/motor.py, en un hilo, con registro en vivo)
EJEMPLOS = [{"foto": "IMG_0545", "accesion": "CIAT32175", "nota": "prueba, error típico"}, {"foto": "IMG_0740", "accesion": "CIAT32213", "nota": "prueba"},
            {"foto": "IMG_9974", "accesion": "CIAT19213", "nota": "prueba, blanca pequeña"}, {"foto": "IMG_0273", "accesion": "CIAT22624", "nota": "prueba, sin carta"}]
TRABAJOS, CERROJO = {}, threading.Lock()
COL_MET = {"clasico": (138, 147, 160), "rf": (143, 190, 65), "unet": (42, 159, 114), "sam": (11, 99, 83)}


def rampa(m, vmin=None, vmax=None):
    from matplotlib.colors import LinearSegmentedColormap
    cm = LinearSegmentedColormap.from_list("rampa", ["#2B3542", "#0B6353", "#2A9F72", "#8FBE41", "#C7CC38", "#F4C81E"])
    m = np.asarray(m, np.float32)
    vmin = np.nanpercentile(m, 1) if vmin is None else vmin
    vmax = np.nanpercentile(m, 99) if vmax is None else vmax
    return (cm(np.clip((m - vmin) / (vmax - vmin + 1e-9), 0, 1))[..., :3] * 255).astype(np.uint8)


def reducir(img, lado=560, vecino=False):
    f = lado / max(img.shape[:2])
    if f >= 1:
        return img
    return cv2.resize(img, (round(img.shape[1] * f), round(img.shape[0] * f)), interpolation=cv2.INTER_NEAREST if vecino else cv2.INTER_AREA)


def contorno(img, mask, color, grosor=3):
    out = np.ascontiguousarray(img.copy())
    cs, _ = cv2.findContours((np.asarray(mask) > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(out, cs, -1, (255, 255, 255), grosor + 2)
    cv2.drawContours(out, cs, -1, color, grosor)
    return out


def jpg_b64(arr, calidad=86):
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="JPEG", quality=calidad)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def ruta_raw(stem):
    try:
        import procesar_flores as PF
        if "indice" not in MODELOS:
            MODELOS["indice"] = PF.indexar_cr3()
        return MODELOS["indice"].get(stem)
    except Exception as e:
        raise HTTPException(500, f"no se pudo buscar el RAW: {type(e).__name__}: {e}")


def correr(tid, ruta, nombre):
    tr = TRABAJOS[tid]
    try:
        while MODELOS["estado"] in ("sin cargar", "cargando"):
            if MODELOS["estado"] == "sin cargar":
                threading.Thread(target=precargar_modelos, daemon=True).start()
            tr["log"].append(["cargando los cuatro modelos (solo la primera vez)…", None])
            while MODELOS["estado"] == "cargando":
                time.sleep(0.5)
        if MODELOS["estado"] == "error":
            raise RuntimeError("no se pudieron cargar los modelos: " + str(MODELOS["error"]))
        import motor
        with CERROJO:
            R = motor.analizar(ruta, MODELOS["M"], lambda texto, seg=None: tr["log"].append([texto, seg]), nombre)
        tr["R"], tr["resultado"] = R, armar_resultado(R)
        tr["estado"] = "listo"
    except Exception as e:
        tr["log"].append([f"<span class='err'>✗ {type(e).__name__}: {e}</span>", None])
        tr["estado"], tr["error"] = "error", f"{type(e).__name__}: {e}"


def armar_resultado(R):
    import motor
    O = lambda img, vec=False: reducir(motor.orientar(img, R["giro"], vec), vecino=vec)  # noqa: E731
    base = O(R["vis"])
    ref = R.get("referencia")
    res = {"nombre": R["nombre"], "tipo": R["tipo"], "escala": R["s"], "escala_fuente": R.get("escala"), "total_s": R["total"], "referencia": ref,
           "base": jpg_b64(base), "ancho": int(base.shape[1]), "alto": int(base.shape[0]), "metodos": {}}
    juntas = base.copy()
    for k, nom in motor.METODOS.items():
        D = R["metodos"].get(k, {})
        if "mascara" not in D:
            res["metodos"][k] = {"nombre": nom, "error": D.get("error", "sin máscara")}
            continue
        mk = O(D["mascara"], True)
        juntas = contorno(juntas, mk, COL_MET[k], 2)
        md = D.get("medidas", {})
        item = {"nombre": nom, "contorno": jpg_b64(contorno(base, mk, COL_MET[k])), "mascara": png_b64((mk > 0).astype(np.uint8) * 255),
                "largo": md.get("largo"), "ancho": md.get("ancho"), "extremo": md.get("extremo"), "error_medida": md.get("error")}
        if ref and md.get("largo") is not None:
            item["error_largo"], item["error_ancho"] = md["largo"] - ref["cal_largo"], md["ancho"] - ref["cal_ancho"]
        res["metodos"][k] = item
    res["juntas"] = jpg_b64(juntas)
    C = R["metodos"].get("clasico", {})
    if "dist" in C:
        res["metodos"]["clasico"].update({"distancia": jpg_b64(rampa(np.log1p(O(C["dist"])), 0, np.log1p(200))), "k": C["k"], "curva": C["curva"], "sombra_mm2": C["halo_mm2"]})
    F_ = R["metodos"]["rf"]
    res["metodos"]["rf"].update({"prob": png_b64((np.clip(O(F_["prob"]), 0, 1) * 255).astype(np.uint8)), "n_rasgos": F_["n_rasgos"],
                                 "rasgos": {n: jpg_b64(rampa(O(v))) for n, v in F_["rasgos"].items()}})
    U = R["metodos"]["unet"]
    res["metodos"]["unet"].update({"prob": png_b64((np.clip(O(U["prob"]), 0, 1) * 255).astype(np.uint8)), "canales": U["canales"],
                                   "etapas": [jpg_b64(rampa(O(e))) for e in U["etapas"]]})
    S_ = R["metodos"]["sam"]
    ind = np.ascontiguousarray(R["vis"].copy())
    cj, pt = S_["caja"], S_["punto"]
    cv2.rectangle(ind, (int(cj[0]), int(cj[1])), (int(cj[2]), int(cj[3])), (255, 255, 255), 9)
    cv2.rectangle(ind, (int(cj[0]), int(cj[1])), (int(cj[2]), int(cj[3])), (244, 200, 30), 5)
    cv2.circle(ind, (int(pt[0, 0]), int(pt[0, 1])), 16, (255, 255, 255), -1)
    cv2.circle(ind, (int(pt[0, 0]), int(pt[0, 1])), 11, (244, 200, 30), -1)
    res["metodos"]["sam"].update({"indicacion": jpg_b64(O(ind)), "indicacion_de": S_["indicacion_de"], "elegida": S_["elegida"], "puntuaciones": S_["puntuaciones"],
                                  "candidatas": [png_b64((O(c, True) > 0).astype(np.uint8) * 255) for c in S_["candidatas"]]})
    Cc, M = R["color"], MODELOS["M"]
    pal = M["paleta"].reset_index(drop=True)
    col = M["coleccion"]
    va = col[col["grupo_carta"] == "violeta azulado"]
    res["color"] = {"L": Cc["L"], "a": Cc["a"], "b": Cc["b"], "hex": lab_a_hex(Cc["L"], Cc["a"], Cc["b"]), "grupo": Cc["grupo"], "fuente_gris": Cc["fuente_gris"],
                    "paleta": [{"hex": r["hex"], "nombre": str(r.get("interpretacion", r.get("color", ""))), "flor": float(Cc["paleta"][j]), "coleccion": float(r.get("proporcion_media", 0))}
                               for j, r in pal.iterrows()],
                    "vecinos": [{k: limpio(v) for k, v in r.items()} for r in Cc["vecinos"][["accesion", "rep", "codigo_estandarte", "grupo_carta", "numero", "petalo_L_primera", "petalo_a_primera", "petalo_b_primera", "dE"]].to_dict("records")],
                    "nube": [{"n": limpio(r["numero"]), "L": limpio(r["petalo_L_primera"]), "c": r["codigo_estandarte"], "a": r["accesion"]} for _, r in va.iterrows()]}
    return res


@app.get("/api/medir/estado", summary="Estado de los modelos y flores de ejemplo")
def medir_estado():
    return {"modelos": MODELOS["estado"], "error": MODELOS["error"], "ejemplos": EJEMPLOS}


@app.post("/api/medir", summary="Lanza la medición de una flor (foto subida o ejemplo) con los cuatro métodos; devuelve el id del trabajo")
async def medir(ejemplo: str | None = Form(None), archivo: UploadFile | None = File(None)):
    if any(t_["estado"] == "corriendo" for t_ in TRABAJOS.values()):
        raise HTTPException(409, "ya hay una flor midiéndose; espera a que termine")
    if archivo is not None and archivo.filename:
        nombre = re.sub(r"[^\w.\-]", "_", archivo.filename)
        if Path(nombre).suffix.lower() not in (".cr3", ".jpg", ".jpeg", ".png"):
            raise HTTPException(400, "formatos admitidos: CR3, JPG, PNG")
        ruta = CACHE / "subidas" / nombre
        ruta.parent.mkdir(exist_ok=True)
        ruta.write_bytes(await archivo.read())
    elif ejemplo:
        stem = re.sub(r"[^\w]", "", ejemplo)
        ruta = ruta_raw(stem)
        if ruta is None:
            raise HTTPException(404, f"no se encontró el RAW de {stem}")
        nombre = f"{stem}.CR3"
    else:
        raise HTTPException(400, "envía un archivo o el nombre de una flor de ejemplo")
    tid = uuid.uuid4().hex[:10]
    TRABAJOS[tid] = {"estado": "corriendo", "log": [], "R": None, "resultado": None, "error": None, "inicio": time.time()}
    threading.Thread(target=correr, args=(tid, ruta, nombre), daemon=True).start()
    return {"id": tid}


@app.get("/api/medir/{tid}/eventos", summary="Registro en vivo del análisis (Server-Sent Events)")
async def medir_eventos(tid: str):
    if tid not in TRABAJOS:
        raise HTTPException(404, "trabajo desconocido")

    async def flujo():
        i, tr = 0, TRABAJOS[tid]
        while True:
            while i < len(tr["log"]):
                yield "data: " + json.dumps(tr["log"][i], ensure_ascii=False) + "\n\n"
                i += 1
            if tr["estado"] != "corriendo":
                yield "event: fin\ndata: " + json.dumps({"estado": tr["estado"], "error": tr["error"]}, ensure_ascii=False) + "\n\n"
                return
            await asyncio.sleep(0.15)
    return StreamingResponse(flujo(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/api/medir/{tid}", summary="Resultado completo de una medición: imágenes de cada paso, medidas y color")
def medir_resultado(tid: str):
    tr = TRABAJOS.get(tid)
    if tr is None:
        raise HTTPException(404, "trabajo desconocido")
    if tr["estado"] != "listo":
        return JSONResponse({"estado": tr["estado"], "error": tr["error"]}, status_code=202 if tr["estado"] == "corriendo" else 500)
    return tr["resultado"]


@app.get("/api/medir/{tid}/reglas/{k}", summary="Máscara de las reglas para un umbral k (2 a 40), como imagen")
def medir_reglas(tid: str, k: float):
    tr = TRABAJOS.get(tid)
    if tr is None or tr["R"] is None or "fondo" not in tr["R"]["metodos"].get("clasico", {}):
        raise HTTPException(404, "sin resultado de las reglas")
    import motor
    R = tr["R"]
    mk = motor.mascara_reglas(R["metodos"]["clasico"]["fondo"], R["vis"], float(min(max(k, 2), 40)))
    base = reducir(motor.orientar(R["vis"], R["giro"]))
    img = base if mk is None else contorno(base, reducir(motor.orientar(mk, R["giro"], True), vecino=True), COL_MET["clasico"])
    area = None if mk is None else float(mk.sum() / R["s"] ** 2)
    buf = io.BytesIO()
    Image.fromarray(img).save(buf, format="JPEG", quality=86)
    return Response(buf.getvalue(), media_type="image/jpeg", headers={"X-Area-mm2": "" if area is None else f"{area:.0f}"})

# ---------------------------------------------------------------- páginas
if (RAIZ / "app" / "flujos").exists():
    app.mount("/flujos", StaticFiles(directory=RAIZ / "app" / "flujos", html=True), name="flujos")
app.mount("/static", StaticFiles(directory=ESTATICO), name="static")


@app.get("/", include_in_schema=False)
def inicio():
    return FileResponse(ESTATICO / "index.html")


if __name__ == "__main__":
    import uvicorn
    print("Sitio: http://127.0.0.1:8000   ·   API: http://127.0.0.1:8000/docs   ·   Ctrl+C para cerrar")
    webbrowser.open("http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
