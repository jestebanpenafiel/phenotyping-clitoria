# destino: app/Inicio.py
"""Aplicación del proyecto final de Sistemas Inteligentes. Ejecutar desde la raíz del repositorio:  streamlit run app/Inicio.py

La portada es un componente HTML con WebGL (app/componentes/flor3d.html): una flor de Clitoria ternatea modelada por procedimiento, con el
color del pétalo tomado de la mediana calibrada de la colección, que se desarma en sus partes con las cifras de cada una. Todas las cifras salen
de docs/cifras_clave.csv (F-21).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilo as E  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
E.preparar("inicio")
CC = pd.read_csv(RAIZ / "docs" / "cifras_clave.csv").set_index("id")
v = lambda i: float(CC.at[i, "valor"])  # noqa: E731
n = E.num


@st.cache_data(show_spinner=False)
def color_petalo():
    """Mediana del color calibrado del pétalo en las flores de color de la colección (reglas, primera foto), en sRGB."""
    try:
        from skimage.color import lab2rgb
        cf = pd.read_csv(RAIZ / "results" / "tables" / "articulo" / "3.2-jep-color-rhs" / "color_por_flor.csv")
        cf = cf[cf["metodo"] == "clásico"].dropna(subset=["petalo_L_primera", "petalo_a_primera", "petalo_b_primera"])
        cf = cf[np.hypot(cf["petalo_a_primera"], cf["petalo_b_primera"]) > 30]
        lab = cf[["petalo_L_primera", "petalo_a_primera", "petalo_b_primera"]].median().to_numpy(float)
        rgb = np.clip(lab2rgb(lab[None, None, :])[0, 0], 0, 1)
        return "#%02x%02x%02x" % tuple(int(round(c * 255)) for c in rgb), len(cf)
    except Exception:
        return "#4B3FA0", 0


hexc, n_col = color_petalo()
DATOS = {
    "ceja": "Sistemas Inteligentes · proyecto final",
    "titulo": "Del calibrador a las <span class=\"acento\">redes neuronales</span>",
    "cuerpo": "Fenotipado por imagen de la colección de <em>Clitoria ternatea</em> del banco de germoplasma de CIAT: cuatro métodos de "
              "segmentación, del color al tamaño, frente a la medida manual. 804 fotos de 126 accesiones.",
    "color_petalo": hexc,
    "nota_color": f"color del pétalo: mediana calibrada de {n_col} flores" if n_col else "color del pétalo de referencia",
    "metricas": [
        {"valor": v("SG-19"), "dec": 3, "pre": "", "suf": "", "etq": "IoU de SAM frente a la referencia (SG-19)"},
        {"valor": v("TM-51"), "dec": 1, "pre": "", "suf": " mm", "etq": "error mediano del largo tras calibrar (TM-51)"},
        {"valor": v("CR-02"), "dec": 2, "pre": "ρ ", "suf": "", "etq": "L* del pétalo frente a la carta RHS (CR-02)"},
        {"valor": v("ES-01"), "dec": 2, "pre": "ARI ", "suf": "", "etq": "estructura de la colección en 4 grupos (ES-01)"},
    ],
    "tarjetas": [
        {"tag": "tamaño · F-46", "titulo": "Estandarte",
         "texto": f"El ancho es la cuerda más larga del estandarte, perpendicular al eje. Tras calibrar, error mediano de <span class=\"num\">{n(v('TM-59'))} mm</span> (TM-59)."},
        {"tag": "partes · F-41", "titulo": "Zona clara",
         "texto": f"La mancha blanca y amarilla: el Random Forest la delimita con IoU <span class=\"num\">{n(v('PT-05'), 2)}</span>, frente a {n(v('PT-04'), 2)} de las reglas."},
        {"tag": "estructura · P-20", "titulo": "Alas",
         "texto": f"La variedad de alas agrandadas: <span class=\"num\">{int(v('VA-85'))} accesiones</span> con el ala más del doble de la mediana (VA-85)."},
        {"tag": "partes · F-41", "titulo": "Cáliz",
         "texto": f"Las partes verdes: IoU <span class=\"num\">{n(v('PT-10'), 2)}</span> con el Random Forest, frente a {n(v('PT-09'), 2)} de las reglas."},
        {"tag": "eje · F-46, F-48", "titulo": "Pedúnculo",
         "texto": f"Del extremo del pedúnculo al centroide sale el eje: largo con error mediano de <span class=\"num\">{n(v('TM-51'))} mm</span>, el {n(v('TM-53'))} % de la flor."},
    ],
}
html = (Path(__file__).resolve().parent / "componentes" / "flor3d.html").read_text(encoding="utf-8")
html = re.sub(r"/\*DATOS\*/.*?/\*FIN\*/", lambda m: "/*DATOS*/" + json.dumps(DATOS, ensure_ascii=False) + "/*FIN*/", html, count=1, flags=re.S)
components.html(html, height=660, scrolling=False)

E.seccion("Explorar")
E.tarjetas_nav([
    ("01 · demostración", "Medir una flor", "Sube una foto o elige una de prueba: los cuatro métodos corren en vivo, paso a paso.", "Medir_una_flor"),
    ("02 · metodología", "Flujos de trabajo", "De la foto a la medida y el diseño sin fuga, en diagramas que se exploran con un clic.", "Flujos_de_trabajo"),
    ("03 · colección", "La colección en 3D", "El espacio de las 126 accesiones por familia de descriptores. Próximamente.", None),
])
E.seccion("La pregunta")
st.markdown("¿Qué método de segmentación —reglas, aprendizaje automático, aprendizaje profundo o un modelo fundacional— produce descriptores de "
            "tamaño y color que reproducen la medida manual, a qué costo, y qué estructura de la colección revelan?")
c = st.columns(3)
for col, (t, d) in zip(c, [("1 · Segmentación", "Cuatro métodos frente a una referencia asistida, con su costo en CPU."),
                            ("2 · Descriptores", "Tamaño frente al calibrador, color frente a la carta RHS y partes de la flor."),
                            ("3 · Colección", "Estructura con descriptores manuales, de imagen y de una red preentrenada.")]):
    col.markdown(f'<div class="objetivo"><b>{t}</b><span>{d}</span></div>', unsafe_allow_html=True)
st.caption("Las cifras salen de docs/cifras_clave.csv (F-21). La flor es un modelo por procedimiento en WebGL, no una foto: arrástrala para girarla y "
           "pasa el cursor (o pulsa el botón) para desarmarla. Repositorio: github.com/jestebanpenafiel/phenotyping-clitoria")
