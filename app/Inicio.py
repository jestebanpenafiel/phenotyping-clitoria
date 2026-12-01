"""Aplicación del proyecto final de Sistemas Inteligentes. Ejecutar desde la raíz del repositorio:  streamlit run app/Inicio.py"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilo as E  # noqa: E402

E.preparar("inicio", "Sistemas Inteligentes · proyecto final", "Fenotipado por imagen de <i>Clitoria ternatea</i>",
           "Del calibrador a las redes neuronales: 804 fotos, 126 accesiones del banco de germoplasma de CIAT")
CC = pd.read_csv(Path(__file__).resolve().parents[1] / "docs" / "cifras_clave.csv").set_index("id")
v = lambda i: float(CC.at[i, "valor"])  # noqa: E731
c = st.columns(5)
c[0].metric("IoU de las máscaras", f"{E.num(v('SG-13'), 3)} a {E.num(v('SG-19'), 3)}", "U-Net a SAM, frente a la referencia", delta_color="off")
c[1].metric("Error mediano del largo", f"{E.num(v('TM-51'), 1)} mm", f"{E.num(v('TM-53'), 1)} % de la flor, tras calibrar", delta_color="off")
c[2].metric("La imagen ordena la carta RHS", f"ρ = {E.num(v('CR-02'), 2)}", "L* del pétalo frente al número RHS", delta_color="off")
c[3].metric("Partes: zona clara", f"{E.num(v('PT-05'), 2)}", f"Random Forest (reglas: {E.num(v('PT-04'), 2)})", delta_color="off")
c[4].metric("Estructura de la colección", f"ARI {E.num(v('ES-01'), 2)}", "dos niveles, tres tipos y un continuo", delta_color="off")
st.markdown("### La pregunta")
st.markdown("¿Qué método de segmentación —reglas, aprendizaje automático, aprendizaje profundo o un modelo fundacional— produce descriptores de "
            "tamaño y color que reproducen la medida manual, a qué costo, y qué estructura de la colección revelan?")
c1, c2, c3 = st.columns(3)
c1.markdown("**1 · Segmentación**  \nCuatro métodos frente a una referencia asistida, con su costo en CPU.")
c2.markdown("**2 · Descriptores**  \nTamaño frente al calibrador, color frente a la carta RHS y partes de la flor.")
c3.markdown("**3 · Colección**  \nEstructura con descriptores manuales, de imagen y de una red preentrenada.")
st.markdown("### Explorar")
st.page_link("pages/1_Medir_una_flor.py", label="Medir una flor con los cuatro métodos", icon="🌸")
st.page_link("pages/2_Flujos_de_trabajo.py", label="Los flujos de trabajo, paso a paso", icon="🧭")
st.caption("Las cifras salen de docs/cifras_clave.csv (F-21). Repositorio: github.com/jestebanpenafiel/phenotyping-clitoria")