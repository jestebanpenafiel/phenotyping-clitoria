"""Genera docs/cifras_clave.csv: cada cifra del proyecto con su valor, su fuente y como se calculo.

Regla del proyecto: ninguna cifra de los documentos se escribe a mano; se toma de este archivo.
Volver a correrlo cada vez que cambien las tablas. Para no cambiar los identificadores,
las cifras nuevas se agregan al final de su bloque.
"""
import json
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
