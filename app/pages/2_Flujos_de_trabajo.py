"""Página «Flujos de trabajo»: diagramas interactivos de Archify (HTML autocontenido, generado desde app/flujos/*.json)."""
import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import estilo as E  # noqa: E402

E.preparar("flujos de trabajo", "Metodología · interactiva", "Los flujos de trabajo, paso a paso",
           "Haz clic en cualquier paso para ver su explicación, su decisión (F-xx) y sus cifras")
D = Path(__file__).resolve().parents[1] / "flujos"
FLUJOS = {"De la foto a la medida: una flor, cuatro métodos": "foto_medida.html",
          "Cómo evaluamos sin fuga: partición, ajuste y validación": "diseno_sin_fuga.html"}
sel = st.radio("Flujo", list(FLUJOS), horizontal=True)
ruta = D / FLUJOS[sel]
if not ruta.exists():
    st.error(f"Falta {ruta.name} en app/flujos/.")
    st.stop()
components.html(ruta.read_text(encoding="utf-8"), height=860, scrolling=True)
st.caption("Diagramas generados con Archify (github.com/tt-a1i/archify, Apache-2.0) desde app/flujos/*.json. Dentro del diagrama: "
           "clic en un paso para su explicación · / buscar · R seguir una ruta · F modo presentación · T tema claro u oscuro · E exportar.")