"""Genera docs/cifras_clave.csv: cada cifra del proyecto con su valor, su fuente y como se calculo.

Regla del proyecto: ninguna cifra de los documentos se escribe a mano; se toma de este archivo.
Volver a correrlo cada vez que cambien las tablas. Para no cambiar los identificadores,
las cifras nuevas se agregan al final de su bloque.
"""
import json
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1]
T = R / "results" / "tables"
M = R / "metadata"
OUT = R / "docs" / "cifras_clave.csv"
PREFIJO = {"coleccion": "CO", "cobertura": "CB", "color": "CL", "halo": "HA",
           "repetibilidad": "RP", "validacion": "VA", "integracion": "IN"}
contador, filas = {}, []


def add(bloque, cifra, valor, unidad, fuente, calculo=""):
    contador[bloque] = contador.get(bloque, 0) + 1
    if isinstance(valor, (float, np.floating)):
        valor = round(float(valor), 3)
    elif isinstance(valor, np.integer):
        valor = int(valor)
    filas.append({"id": f"{PREFIJO[bloque]}-{contador[bloque]:02d}", "bloque": bloque, "cifra": cifra,
                  "valor": valor, "unidad": unidad, "fuente": fuente, "calculo": calculo})


def bloque(nombre, funcion):
    try:
        funcion()
    except Exception as e:
        add(nombre, "ERROR al calcular este bloque", f"{type(e).__name__}: {e}", "", "", "revisar el script")


def es_verdadero(serie):
    return serie.astype(str).str.strip().str.lower().isin(["true", "1", "1.0", "si", "sí"])


acc = pd.read_csv(T / "tabla_accesiones_media.csv")


def coleccion():
    pais = acc["origin_country"].dropna()
    add("coleccion", "Accesiones en la tabla final", len(acc), "accesiones", "tabla_accesiones_media.csv", "filas")
    add("coleccion", "Accesiones con pais de origen en el pasaporte", len(pais), "accesiones",
        "tabla_accesiones_media.csv:origin_country", "valores no nulos")
    add("coleccion", "Paises de origen distintos", pais.nunique(), "paises",
        "tabla_accesiones_media.csv:origin_country", "valores unicos")


def cobertura():
    reps = {"vaina": 5, "hoja": 5, "flor": 3}
    rasgos = {"vaina": "rasgos_vainas.csv", "hoja": "rasgos_hojas.csv", "flor": "rasgos_flores.csv"}
    manual = {"vaina": "vaina_man_pod_length_mm", "hoja": "hoja_man_leaf_length_mm", "flor": "flor_man_flower_length_mm"}
    for org in ["vaina", "hoja", "flor"]:
        col = f"n_{org}_imagen"
        add("cobertura", f"Accesiones con fotos de {org}", int((acc[col].fillna(0) > 0).sum()), "accesiones",
            f"tabla_accesiones_media.csv:{col}", "> 0")
        add("cobertura", f"Accesiones con medida manual de {org}", int(acc[manual[org]].notna().sum()), "accesiones",
            f"tabla_accesiones_media.csv:{manual[org]}", "valores no nulos")
        add("cobertura", f"Fotos procesadas de {org}", len(pd.read_csv(T / rasgos[org], usecols=[0])), "fotos",
            rasgos[org], "filas")
        ind = pd.read_csv(T / f"individuos_{org}.csv", usecols=["accesion"])
        bal = pd.read_csv(T / f"balanceado_{org}.csv", usecols=["accesion"])
        add("cobertura", f"Individuos de {org} tras depurar", len(ind), "individuos", f"individuos_{org}.csv", "filas")
        add("cobertura", f"Individuos de {org} en el conjunto balanceado", len(bal), "individuos",
            f"balanceado_{org}.csv", "filas")
        k = bal.groupby("accesion").size()
        add("cobertura", f"Accesiones con {reps[org]} individuos de {org} en el balanceado", int((k == reps[org]).sum()),
            "accesiones", f"balanceado_{org}.csv", f"accesiones con {reps[org]} filas")


def color():
    cal = json.loads((M / "calibracion_color.json").read_text(encoding="utf-8"))
    for k, v in cal["error_dE2000"].items():
        add("color", f"Error de color frente a la carta: {k}", v, "dE2000",
            "metadata/calibracion_color.json:error_dE2000", "registrado al calibrar")
    fr = pd.read_csv(T / "flores_recalculadas.csv", usecols=["fuente_gris"])
    for k, v in fr["fuente_gris"].value_counts().items():
        add("color", f"Fotos de flor normalizadas con: {k}", v, "fotos", "flores_recalculadas.csv:fuente_gris", "conteo")
    rf = pd.read_csv(T / "rasgos_flores.csv", usecols=["grupo_color"])
    for k, v in rf["grupo_color"].value_counts().items():
        add("color", f"Fotos de flor del grupo {k}", v, "fotos", "rasgos_flores.csv:grupo_color", "conteo")
    for k, v in acc["flor_grupo_dominante"].value_counts().items():
        add("color", f"Accesiones con grupo dominante {k}", v, "accesiones",
            "tabla_accesiones_media.csv:flor_grupo_dominante", "conteo")
    add("color", "Accesiones con flor polimorfica en color", int(es_verdadero(acc["flor_polimorfica"]).sum()),
        "accesiones", "tabla_accesiones_media.csv:flor_polimorfica", "verdaderos")
    add("color", "Accesiones que segregan flor blanca", int(es_verdadero(acc["flor_segrega_blanco"]).sum()),
        "accesiones", "tabla_accesiones_media.csv:flor_segrega_blanco", "verdaderos")


def halo():
    fr = pd.read_csv(T / "flores_recalculadas.csv",
                     usecols=["archivo_original", "accesion", "area_original_mm2", "area_mm2", "cambio_halo_pct"])
    add("halo", "Mediana del cambio de area por quitar el halo, todas las flores", fr["cambio_halo_pct"].median(), "%",
        "flores_recalculadas.csv:cambio_halo_pct", "mediana")
    gr = pd.read_csv(T / "rasgos_flores.csv", usecols=["archivo_original", "grupo_color"])
    g = fr.merge(gr, on="archivo_original")
    for k, v in g.groupby("grupo_color")["cambio_halo_pct"].median().items():
        add("halo", f"Mediana del cambio de area por el halo, grupo {k}", v, "%",
            "flores_recalculadas.csv + rasgos_flores.csv", "mediana por grupo de color")
    c = fr[fr["accesion"] == "CIAT22624"]
    add("halo", "CIAT22624: area media antes de quitar el halo", c["area_original_mm2"].mean(), "mm2",
        "flores_recalculadas.csv:area_original_mm2", "media de sus fotos")
    add("halo", "CIAT22624: area media despues de quitar el halo", c["area_mm2"].mean(), "mm2",
        "flores_recalculadas.csv:area_mm2", "media de sus fotos")


def repetibilidad():
    rep = pd.read_csv(T / "repetibilidad_final.csv")
    rep["util_b"] = es_verdadero(rep["util"])
    rep["familia"] = np.where(rep["rasgo"].str.contains("efd", case=False), "Fourier", "otros")
    f = "repetibilidad_final.csv"
    add("repetibilidad", "Rasgos de imagen evaluados", len(rep), "rasgos", f, "filas")
    add("repetibilidad", "Rasgos utiles (limite inferior del IC >= 0.6)", int(rep["util_b"].sum()), "rasgos", f, "util")
    for org, d in rep.groupby("organo"):
        add("repetibilidad", f"Rasgos utiles de {org}", f"{int(d['util_b'].sum())} de {len(d)}", "rasgos", f, "util por organo")
    for (tipo, fam), d in rep.groupby(["tipo", "familia"]):
        add("repetibilidad", f"Rasgos utiles: {tipo}, {fam}", f"{int(d['util_b'].sum())} de {len(d)}", "rasgos", f,
            "util por tipo y familia; Fourier = nombre con efd")
    robusto = rep["util_b"]
    cautela = ~rep["util_b"] & (rep["r_media"] >= 0.6)
    add("repetibilidad", "Nivel robusto: IC inferior >= 0.6", int(robusto.sum()), "rasgos", f, "util")
    add("repetibilidad", "Nivel con cautela: estimacion >= 0.6, IC inferior < 0.6", int(cautela.sum()), "rasgos", f,
        "no util y r_media >= 0.6")
    add("repetibilidad", "Nivel exploratorio: estimacion < 0.6", int((rep["r_media"] < 0.6).sum()), "rasgos", f,
        "r_media < 0.6")
    # Agregado 2026-11-24: desglose por organo (RP-12 en adelante)
    for (org, fam), d in rep.groupby(["organo", "familia"]):
        etiqueta = "coeficientes de Fourier" if fam == "Fourier" else "color y forma clasica"
        add("repetibilidad", f"Rasgos utiles de {org}: {etiqueta}", f"{int(d['util_b'].sum())} de {len(d)}", "rasgos", f,
            "util por organo y familia; Fourier = nombre con efd")
    for org, d in rep.groupby("organo"):
        cau = ~d["util_b"] & (d["r_media"] >= 0.6)
        add("repetibilidad", f"Nivel robusto, {org}", int(d["util_b"].sum()), "rasgos", f, "util")
        add("repetibilidad", f"Nivel con cautela, {org}", int(cau.sum()), "rasgos", f, "no util y r_media >= 0.6")
        add("repetibilidad", f"Nivel exploratorio, {org}", int((d["r_media"] < 0.6).sum()), "rasgos", f, "r_media < 0.6")


def validacion():
    pares = [("vaina", "largo", "vaina_largo_eje_mm", "vaina_man_pod_length_mm"),
             ("vaina", "ancho medio", "vaina_ancho_medio_mm", "vaina_man_pod_width_mm"),
             ("vaina", "ancho maximo", "vaina_ancho_max_mm", "vaina_man_pod_width_mm"),
             ("hoja", "largo", "hoja_largo_bbox_mm", "hoja_man_leaf_length_mm"),
             ("hoja", "ancho", "hoja_ancho_bbox_mm", "hoja_man_leaf_width_mm"),
             ("flor", "largo", "flor_largo_mm", "flor_man_flower_length_mm"),
             ("flor", "ancho", "flor_ancho_mm", "flor_man_flower_width_mm")]
    ind_f = pd.read_csv(T / "individuos_flor.csv")
    uv = es_verdadero(ind_f["usar_en_validacion"])
    fuera_flor = set(ind_f.loc[~uv, "accesion"]) - set(ind_f.loc[uv, "accesion"])   # F-03 paso 3; F-30
    col_acc = next(c for c in acc.columns if "acces" in c.lower())
    usados = {}
    for org, rasgo, ci, cm in pares:
        base = acc[~acc[col_acc].isin(fuera_flor)] if org == "flor" else acc
        d = base[[ci, cm]].dropna()
        x, y = d[ci], d[cm]
        dif = x - y
        r = np.corrcoef(x, y)[0, 1]
        ccc = 2 * np.cov(x, y, ddof=0)[0, 1] / (x.var(ddof=0) + y.var(ddof=0) + (x.mean() - y.mean()) ** 2)
        sesgo, sd = dif.mean(), dif.std(ddof=1)
        fuente = f"tabla_accesiones_media.csv:{ci} frente a {cm}" + (
            "; sin accesiones elegidas con el instrumento (F-30)" if org == "flor" else "")
        usados[(org, rasgo)] = (d, fuente)
        nombre = f"{org}, {rasgo}"
        add("validacion", f"{nombre}: accesiones comparadas", len(d), "accesiones", fuente, "medias por accesion")
        add("validacion", f"{nombre}: media imagen", x.mean(), "mm", fuente, "media")
        add("validacion", f"{nombre}: media calibrador", y.mean(), "mm", fuente, "media")
        add("validacion", f"{nombre}: sesgo (imagen - calibrador)", sesgo, "mm", fuente, "Bland-Altman")
        add("validacion", f"{nombre}: limite de acuerdo inferior", sesgo - 1.96 * sd, "mm", fuente, "sesgo - 1.96 DE")
        add("validacion", f"{nombre}: limite de acuerdo superior", sesgo + 1.96 * sd, "mm", fuente, "sesgo + 1.96 DE")
        add("validacion", f"{nombre}: correlacion de Pearson", r, "r", fuente, "")
        add("validacion", f"{nombre}: concordancia de Lin", ccc, "CCC", fuente, "")
    for (org, rasgo), (d, fuente) in usados.items():   # F-30: al final del bloque, para no mover VA-01 a VA-56
        ci, cm = d.columns
        dif, nombre = d[ci] - d[cm], f"{org}, {rasgo}"
        add("validacion", f"{nombre}: MAE", dif.abs().mean(), "mm", fuente, "media de |imagen - calibrador|")
        add("validacion", f"{nombre}: RMSE", np.sqrt((dif ** 2).mean()), "mm", fuente, "raiz de la media de (imagen - calibrador)^2")
        add("validacion", f"{nombre}: MAPE", 100 * (dif.abs() / d[cm]).mean(), "%", fuente, "media de |imagen - calibrador| / calibrador")
        add("validacion", f"{nombre}: MAE sin sesgo", (dif - dif.mean()).abs().mean(), "mm", fuente, "media de |dif - sesgo|")    # F-32: criterios y validaciones principales, al final del bloque para no mover VA-01 a VA-84
    fl = pd.read_excel(M / "DATOS_CLITORIA_REVISADO.xlsx", sheet_name="Flowers")
    ala = pd.to_numeric(fl["Wing Width (mm)"], errors="coerce").groupby(fl["Accession Number"]).mean()
    alas = set(ala.index[ala > 2 * ala.median()])
    excl_cal = set(pd.read_csv(T / "articulo" / "0.3-jep-validacion-repetibilidad" / "exclusiones_calibrador.csv")["accesion"])
    add("validacion", "accesiones con ala agrandada (ancho de ala manual > 2 x la mediana)", len(alas), "accesiones",
        "DATOS_CLITORIA_REVISADO.xlsx:Flowers", "F-32")
    add("validacion", "accesiones excluidas del ancho de vaina del calibrador", len(excl_cal), "accesiones",
        "exclusiones_calibrador.csv", "F-32")
    sens = [("flor", "ancho", "flor_ancho_mm", "flor_man_flower_width_mm", fuera_flor | alas,
             "sin alas agrandadas", "sin accesiones del instrumento ni de ala agrandada (F-32)"),
            ("vaina", "ancho maximo", "vaina_ancho_max_mm", "vaina_man_pod_width_mm", excl_cal,
             "sin lote erroneo", "sin las accesiones de exclusiones_calibrador.csv (F-32)"),
            ("vaina", "ancho medio", "vaina_ancho_medio_mm", "vaina_man_pod_width_mm", excl_cal,
             "sin lote erroneo", "sin las accesiones de exclusiones_calibrador.csv (F-32)")]
    for org, rasgo, ci, cm, quitar, corto, nota in sens:
        d = acc[~acc[col_acc].isin(quitar)][[ci, cm]].dropna()
        x, y = d[ci], d[cm]
        dif = x - y
        r = np.corrcoef(x, y)[0, 1]
        ccc = 2 * np.cov(x, y, ddof=0)[0, 1] / (x.var(ddof=0) + y.var(ddof=0) + (x.mean() - y.mean()) ** 2)
        sesgo, sd = dif.mean(), dif.std(ddof=1)
        fuente = f"tabla_accesiones_media.csv:{ci} frente a {cm}; {nota}"
        nombre = f"{org}, {rasgo}, {corto}"
        add("validacion", f"{nombre}: accesiones comparadas", len(d), "accesiones", fuente, "medias por accesion")
        add("validacion", f"{nombre}: media imagen", x.mean(), "mm", fuente, "media")
        add("validacion", f"{nombre}: media calibrador", y.mean(), "mm", fuente, "media")
        add("validacion", f"{nombre}: sesgo (imagen - calibrador)", sesgo, "mm", fuente, "Bland-Altman")
        add("validacion", f"{nombre}: limite de acuerdo inferior", sesgo - 1.96 * sd, "mm", fuente, "sesgo - 1.96 DE")
        add("validacion", f"{nombre}: limite de acuerdo superior", sesgo + 1.96 * sd, "mm", fuente, "sesgo + 1.96 DE")
        add("validacion", f"{nombre}: correlacion de Pearson", r, "r", fuente, "")
        add("validacion", f"{nombre}: concordancia de Lin", ccc, "CCC", fuente, "")
        add("validacion", f"{nombre}: MAE", dif.abs().mean(), "mm", fuente, "media de |imagen - calibrador|")
        add("validacion", f"{nombre}: RMSE", np.sqrt((dif ** 2).mean()), "mm", fuente, "raiz de la media de (imagen - calibrador)^2")
        add("validacion", f"{nombre}: MAPE", 100 * (dif.abs() / y).mean(), "%", fuente, "media de |imagen - calibrador| / calibrador")
        add("validacion", f"{nombre}: MAE sin sesgo", (dif - dif.mean()).abs().mean(), "mm", fuente, "media de |dif - sesgo|")


def integracion():
    s = pd.read_csv(T / "integracion" / "I03_seleccion_final.csv")
    add("integracion", "Rasgos seleccionados para la integracion", len(s), "rasgos",
        "integracion/I03_seleccion_final.csv", "filas")


for nombre, funcion in [("coleccion", coleccion), ("cobertura", cobertura), ("color", color), ("halo", halo),
                        ("repetibilidad", repetibilidad), ("validacion", validacion), ("integracion", integracion)]:
    bloque(nombre, funcion)

commit = subprocess.run(["git", "-C", str(R), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
sucio = subprocess.run(["git", "-C", str(R), "status", "--porcelain", "results", "metadata"],
                       capture_output=True, text=True).stdout.strip()

# ---------------------------------------------------------------------------------------------------------------------------------------------
# Bloques añadidos en 5.4 (2026-11-30): cifras de la presentación y los artículos, desde las tablas de la serie articulo/.
TA_ = T / "articulo"
PREFIJO.update({"segmentacion": "SG", "hiperparametros": "HP", "tamano": "TM", "color_rhs": "CR", "partes": "PT", "estructura": "ES"})
NOMBRE_MET = {"clasico": "reglas", "rf": "Random Forest", "unet": "U-Net", "sam": "SAM"}
ORDEN_MET = ["clasico", "rf", "unet", "sam"]


def _clave(m):
    m = str(m).lower()
    return "clasico" if "cl" in m else "rf" if "random" in m else "unet" if ("u-net" in m or "unet" in m) else "sam" if "sam" in m else m


def _boot_mediana(df, col, B=2000, semilla=2026):
    rng = np.random.default_rng(semilla); accs = df["accesion"].unique(); g = {a: df.loc[df["accesion"] == a, col].to_numpy() for a in accs}
    bs = [np.median(np.concatenate([g[a] for a in rng.choice(accs, len(accs))])) for _ in range(B)]
    return np.median(df[col]), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def segmentacion():
    f = TA_ / "2.4-jep-evaluacion-mascaras" / "metricas_por_flor.csv"; mf = pd.read_csv(f); mf["k"] = mf["metodo"].map(_clave)
    for k in ORDEN_MET:
        for col, uni in (("IoU", "IoU"), ("HD95_mm", "mm")):
            med, lo, hi = _boot_mediana(mf[mf["k"] == k], col); fu = f"{f.name}:{col}"
            add("segmentacion", f"{NOMBRE_MET[k]}: {col} mediano frente a la referencia", med, uni, fu, "mediana de las 50 flores de prueba")
            add("segmentacion", f"{NOMBRE_MET[k]}: {col}, IC 95 % inferior", lo, uni, fu, "percentil 2,5 de 2000 remuestreos de accesiones (semilla 2026)")
            add("segmentacion", f"{NOMBRE_MET[k]}: {col}, IC 95 % superior", hi, uni, fu, "percentil 97,5 de 2000 remuestreos de accesiones (semilla 2026)")
    f = TA_ / "2.4-jep-evaluacion-mascaras" / "costos_metodos.csv"; cm = pd.read_csv(f); cm["k"] = cm["metodo"].map(_clave); cm = cm.set_index("k")
    for k in ORDEN_MET:
        add("segmentacion", f"{NOMBRE_MET[k]}: entrenamiento", cm.at[k, "entrenamiento_h"], "h", f.name, "CPU")
        add("segmentacion", f"{NOMBRE_MET[k]}: desarrollo", cm.at[k, "desarrollo_jornadas"], "jornadas", f.name, "")
        add("segmentacion", f"{NOMBRE_MET[k]}: inferencia por foto", cm.at[k, "inferencia_s_mediana"], "s", f.name, "mediana en CPU sobre las 804 fotos")


def hiperparametros():
    d21 = TA_ / "2.1-jep-random-forest-pixel"; rb = pd.read_csv(d21 / "rf_busqueda.csv"); rh = pd.read_csv(d21 / "rf_hiperparametros.csv")
    es_pl = rh["pliegue"].astype(str).str.isdigit(); fin = rh.loc[~es_pl, "combinacion"].iloc[0]
    res = rb.groupby("combinacion")["f1_media"].agg(["mean", "std"]).sort_values("mean", ascending=False)
    hp = pd.read_csv(TA_ / "5.1-jep-figuras-cifras" / "hiperparametros_resumen.csv"); esp = hp[hp["modelo"] == "Random Forest"]["espacio"].astype(str)
    add("hiperparametros", "Random Forest: combinaciones del espacio de búsqueda", int(np.prod([len(s.split(", ")) for s in esp])), "combinaciones", "hiperparametros_resumen.csv", "producto de los valores de cada hiperparámetro")
    add("hiperparametros", "Random Forest: combinaciones probadas", rb["combinacion"].nunique(), "combinaciones", "rf_busqueda.csv", "ParameterSampler, semilla 2026")
    add("hiperparametros", "Random Forest: pliegues externos", rb["pliegue"].nunique(), "pliegues", "rf_busqueda.csv", "StratifiedGroupKFold por accesión")
    add("hiperparametros", "Random Forest: pliegues que eligen la combinación del modelo final", int((rh.loc[es_pl, "combinacion"] == fin).sum()), "pliegues", "rf_hiperparametros.csv", "")
    add("hiperparametros", "Random Forest: F1 interno de la combinación elegida (media entre pliegues)", 100 * res.at[fin, "mean"], "F1 (%)", "rf_busqueda.csv", "GroupKFold(3) dentro de cada pliegue")
    add("hiperparametros", "Random Forest: F1 interno de la combinación elegida (DE entre pliegues)", 100 * res.at[fin, "std"], "F1 (%)", "rf_busqueda.csv", "")
    add("hiperparametros", "Random Forest: F1 interno de la segunda mejor combinación", 100 * res["mean"].iloc[1], "F1 (%)", "rf_busqueda.csv", "media entre pliegues")
    d22 = TA_ / "2.2-jep-unet-mobilenetv2"; ur = pd.read_csv(d22 / "unet_rejilla.csv"); ue = pd.read_csv(d22 / "unet_entrenamiento.csv")
    add("hiperparametros", "U-Net: puntos de la rejilla (tasa x épocas)", len(ur), "puntos", "unet_rejilla.csv", "20 accesiones de validación")
    add("hiperparametros", "U-Net: IoU de validación de la combinación elegida", ur["IoU_val_media"].max(), "IoU", "unet_rejilla.csv", "tasa 0,001 y 8 épocas")
    add("hiperparametros", "U-Net: IoU de validación mínimo de la rejilla", ur["IoU_val_media"].min(), "IoU", "unet_rejilla.csv", "")
    h = ue.groupby("modelo")["segundos"].sum() / 3600; pl = h[[m for m in h.index if "pliegue" in str(m)]]
    add("hiperparametros", "U-Net: horas de CPU por pliegue (media)", pl.mean(), "h", "unet_entrenamiento.csv", "suma de las épocas")
    add("hiperparametros", "U-Net: horas de CPU del modelo final", h[[m for m in h.index if "final" in str(m)]].sum(), "h", "unet_entrenamiento.csv", "")
    add("hiperparametros", "U-Net: horas de CPU en total (rejilla, pliegues y final)", h.sum(), "h", "unet_entrenamiento.csv", "")


def tamano():
    d31 = TA_ / "3.1-jep-tamano-calibrador"; vc = pd.read_csv(d31 / "validacion_calibrada.csv"); vc["k"] = vc["metodo"].map(_clave)
    for desc in ("largo", "ancho"):
        for k in ORDEN_MET:
            r = vc[(vc["descriptor"] == desc) & (vc["k"] == k)].iloc[0]; n = f"{desc}, {NOMBRE_MET[k]}"
            add("tamano", f"{n}: factor de calibración", r["factor_final"], "factor", "validacion_calibrada.csv", "imagen x factor = calibrador (F-48)")
            add("tamano", f"{n}: MAE sin calibrar", r["MAE_sin_calibrar"], "mm", "validacion_calibrada.csv", "358 flores por protocolo")
            add("tamano", f"{n}: MAE calibrado", r["MAE_calibrado"], "mm", "validacion_calibrada.csv", "")
            add("tamano", f"{n}: MAE calibrado, IC 95 % inferior", r["MAE_IC_inf"], "mm", "validacion_calibrada.csv", "")
            add("tamano", f"{n}: MAE calibrado, IC 95 % superior", r["MAE_IC_sup"], "mm", "validacion_calibrada.csv", "")
            add("tamano", f"{n}: concordancia de Lin calibrada", r["Lin_calibrado"], "CCC", "validacion_calibrada.csv", "")
    f = pd.read_csv(d31 / "descriptores_f46v2_por_flor.csv"); f["k"] = f["metodo"].map(_clave)
    for desc, ci, cc_ in (("largo", "largo_eje_mm_primera", "cal_largo"), ("ancho", "ancho_estandarte_mm_primera", "cal_ancho")):
        u = f[(f["k"] == "unet") & (f["emparejamiento"] == "protocolo")].dropna(subset=[ci, cc_])
        fac = vc[(vc["descriptor"] == desc) & (vc["k"] == "unet")]["factor_final"].iloc[0]; e0 = (u[ci] - u[cc_]).abs(); dif = u[ci] * fac - u[cc_]; e = dif.abs()
        fu = f"descriptores_f46v2_por_flor.csv:{ci} frente a {cc_}; U-Net, protocolo; factor global"
        add("tamano", f"{desc}, U-Net: flores emparejadas", len(u), "flores", fu, "")
        add("tamano", f"{desc}, U-Net: mediana del error sin calibrar", e0.median(), "mm", fu, "|imagen - calibrador|")
        add("tamano", f"{desc}, U-Net: mediana del error calibrado", e.median(), "mm", fu, "|imagen x factor global - calibrador|; 3.1 usa factores fuera de pliegue (F-48)")
        add("tamano", f"{desc}, U-Net: percentil 90 del error calibrado", e.quantile(0.9), "mm", fu, "")
        add("tamano", f"{desc}, U-Net: mediana del error calibrado relativo", (e / u[cc_] * 100).median(), "%", fu, "respecto al calibrador")
        add("tamano", f"{desc}, U-Net: sesgo calibrado (Bland-Altman)", dif.mean(), "mm", fu, "")
        add("tamano", f"{desc}, U-Net: límite de acuerdo inferior calibrado", dif.mean() - 1.96 * dif.std(ddof=1), "mm", fu, "sesgo - 1,96 DE")
        add("tamano", f"{desc}, U-Net: límite de acuerdo superior calibrado", dif.mean() + 1.96 * dif.std(ddof=1), "mm", fu, "sesgo + 1,96 DE")
    rm = pd.read_csv(TA_ / "3.3-jep-mascara-descriptor" / "relaciones_mascara_descriptor.csv")
    for desc in ("largo", "ancho"):
        r = rm[(rm["analisis"] == "2 · colección (consenso)") & (rm["metodo"] == "cuatro juntos") & (rm["descriptor"] == desc)].iloc[0]
        for c_, et in (("rho", "Spearman"), ("IC_inf", "IC 95 % inferior"), ("IC_sup", "IC 95 % superior")):
            add("tamano", f"{desc}: calidad de la máscara frente al error calibrado, {et}", r[c_], "rho", "relaciones_mascara_descriptor.csv", "colección, IoU con el consenso, cuatro métodos (F-49)")


def color_rhs():
    d32 = TA_ / "3.2-jep-color-rhs"; vo = pd.read_csv(d32 / "validacion_rhs_orden.csv"); vo = vo[vo["metodo"].map(_clave) == "clasico"]
    add("color_rhs", "flores del violeta azulado con código RHS", int(vo["n"].iloc[0]), "flores", "validacion_rhs_orden.csv", "protocolo y confirmatorias")
    for col, nom in (("petalo_L", "L* del pétalo"), ("petalo_tono", "tono del pétalo"), ("petalo_croma", "croma del pétalo")):
        for fr in ("número RHS", "letra RHS"):
            r = vo[(vo["color"] == col) & (vo["frente_a"] == fr)].iloc[0]
            for c_, et in (("rho", "Spearman"), ("IC_inf", "IC 95 % inferior"), ("IC_sup", "IC 95 % superior")):
                add("color_rhs", f"{nom} frente al {fr}: {et}", r[c_], "rho", "validacion_rhs_orden.csv", "reglas; idéntico con los cuatro métodos")
    vg = pd.read_csv(d32 / "validacion_rhs_grupo.csv")
    add("color_rhs", "blanco frente a color: exactitud balanceada mínima", vg["exactitud_balanceada"].min(), "exactitud balanceada", "validacion_rhs_grupo.csv", "regresión logística y Random Forest, cuatro métodos")
    add("color_rhs", "blanco frente a color: exactitud balanceada máxima", vg["exactitud_balanceada"].max(), "exactitud balanceada", "validacion_rhs_grupo.csv", "")
    de = pd.read_csv(d32 / "sensibilidad_metodo_deltaE.csv"); de = de[de["zona"] == "pétalo"]; de["k"] = de["metodo"].map(_clave)
    for k in ("rf", "unet", "sam"):
        v = de.loc[de["k"] == k, "deltaE2000"]
        add("color_rhs", f"ΔE2000 del pétalo, {NOMBRE_MET[k]} frente a las reglas: mediana", v.median(), "ΔE2000", "sensibilidad_metodo_deltaE.csv", "")
        add("color_rhs", f"ΔE2000 del pétalo, {NOMBRE_MET[k]} frente a las reglas: percentil 95", v.quantile(0.95), "ΔE2000", "sensibilidad_metodo_deltaE.csv", "")
        add("color_rhs", f"ΔE2000 del pétalo, {NOMBRE_MET[k]} frente a las reglas: flores por debajo de 1", 100 * (v < 1).mean(), "%", "sensibilidad_metodo_deltaE.csv", "1 = límite de lo perceptible")


def partes():
    d25 = TA_ / "2.5-jep-partes-flor"; rr = pd.read_csv(d25 / "reglas_vs_referencia.csv"); rf = pd.read_csv(d25 / "rf_validacion_cruzada.csv"); te = pd.read_csv(d25 / "techo_anotadoras.csv")
    for parte in ("pigmentado", "zona clara", "verde"):
        col = f"IoU_{parte}"
        for tipo, et in (("color", "flores de color"), ("blanca", "flores blancas")):
            if parte == "pigmentado" and tipo == "blanca": continue
            a = rr.loc[rr["tipo"] == tipo, col].dropna(); b = rf.loc[rf["tipo"] == tipo, col].dropna()
            add("partes", f"{parte}, {et}: IoU mediano con las reglas", a.median(), "IoU", "reglas_vs_referencia.csv", f"{len(a)} flores de prueba")
            add("partes", f"{parte}, {et}: IoU mediano con el Random Forest", b.median(), "IoU", "rf_validacion_cruzada.csv", "validación cruzada agrupada por accesión")
        add("partes", f"{parte}: IoU mediano entre las dos anotadoras", te[parte].dropna().median(), "IoU", "techo_anotadoras.csv", "10 flores anotadas por las dos personas")


def estructura():
    f = TA_ / "5.4-jep-cifras-clave" / "estructura_resumen.csv"
    for r in pd.read_csv(f).itertuples(): add("estructura", r.cifra, r.valor, r.unidad, f.name, r.calculo)


for _n, _f in (("segmentacion", segmentacion), ("hiperparametros", hiperparametros), ("tamano", tamano), ("color_rhs", color_rhs), ("partes", partes), ("estructura", estructura)):
    bloque(_n, _f)
# ---------------------------------------------------------------------------------------------------------------------------------------------

df = pd.DataFrame(filas)
df["generado"] = datetime.now().strftime("%Y-%m-%d %H:%M")
df["commit"] = commit + (" (con cambios sin guardar en results o metadata)" if sucio else "")
OUT.parent.mkdir(exist_ok=True)
df.to_csv(OUT, index=False, encoding="utf-8-sig")

for b, d in df.groupby("bloque", sort=False):
    print(f"\n== {b}")
    for row in d.itertuples():
        print(f"  {row.id}  {row.cifra}: {row.valor} {row.unidad}")
print(f"\n{len(df)} cifras en {OUT}  (commit {df['commit'].iloc[0]})")
