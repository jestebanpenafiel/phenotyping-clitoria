"""Página «Medir una flor»: la terminal en vivo con los cuatro métodos y una pestaña interactiva por método y para el color."""
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from skimage.color import lab2rgb

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import estilo as E  # noqa: E402
import motor  # noqa: E402

E.preparar("medir una flor", "Demostración · inferencia", "Medir una flor con cuatro métodos", "De la foto RAW al tamaño y el color, paso a paso")
EJEMPLOS = {"CIAT32175 · IMG_0545 · prueba, error típico": "IMG_0545", "CIAT32213 · IMG_0740 · prueba": "IMG_0740",
            "CIAT19213 · IMG_9974 · prueba, blanca pequeña": "IMG_9974", "CIAT22624 · IMG_0273 · prueba, sin carta": "IMG_0273"}


@st.cache_resource(show_spinner="Cargando los cuatro modelos (una sola vez)…")
def modelos():
    return motor.cargar_modelos()


@st.cache_resource(show_spinner=False)
def indice_raw():
    return motor.PF.indexar_cr3()


c_in, c_btn = st.columns([3, 2])
with c_in:
    fuente = st.radio("Entrada", ["Flor de ejemplo (accesiones de prueba)", "Subir una foto (RAW, JPG o móvil)"], horizontal=True)
    ruta, nombre = None, None
    if fuente.startswith("Flor"):
        stem = EJEMPLOS[st.selectbox("Flor", list(EJEMPLOS))]
        ruta, nombre = indice_raw().get(stem), f"{stem}.CR3"
        st.caption("Accesiones de prueba: nunca se usaron para entrenar ni para elegir hiperparámetros.")
    else:
        up = st.file_uploader("Foto de la flor con la carta de color y el cuadro de 2 cm", type=["cr3", "jpg", "jpeg", "png"])
        if up is not None:
            ruta = Path(tempfile.gettempdir()) / up.name
            ruta.write_bytes(up.getbuffer())
            nombre = up.name
            if not up.name.lower().endswith(".cr3"):
                st.warning("Con JPG o foto de móvil, el color no está calibrado como con el RAW; sin el cuadro de 2 cm, los milímetros no son fiables; "
                           "y los modelos aprendieron con el fondo gris del fotobox, así que en otro fondo pueden fallar.")
with c_btn:
    st.write("")
    st.write("")
    lanzar = st.button("▶ Analizar con los cuatro métodos", type="primary", use_container_width=True, disabled=ruta is None)

caja_terminal = st.empty()
if lanzar:
    M = modelos()
    lineas = []

    def log(texto, seg=None):
        lineas.append(texto + (f' <span class="seg">· {E.num(seg, 1)} s</span>' if seg is not None else ""))
        caja_terminal.markdown(E.terminal(lineas, activo=True), unsafe_allow_html=True)

    st.session_state["R"] = motor.analizar(ruta, M, log, nombre)
    st.session_state["lineas"] = lineas
if "lineas" in st.session_state:
    caja_terminal.markdown(E.terminal(st.session_state["lineas"]), unsafe_allow_html=True)
if "R" not in st.session_state:
    st.stop()

R = st.session_state["R"]
s = R["s"]
O = lambda img, vec=False: motor.orientar(img, R["giro"], vec)  # noqa: E731
base = O(R["vis"])
ref = R["referencia"]
st.markdown("### Resultado")
if ref:
    st.caption(f"{ref['accesion']} · {R['nombre']} · calibrador: largo {E.num(ref['cal_largo'])} mm, ancho {E.num(ref['cal_ancho'])} mm")
cols = st.columns(4)
for c, (k, nom) in zip(cols, motor.METODOS.items()):
    D = R["metodos"][k].get("medidas", {})
    if "largo" in D:
        c.metric(f"{nom} · largo", f"{E.num(D['largo'])} mm", f"{E.num(D['largo'] - ref['cal_largo'])} mm frente al calibrador" if ref else None, delta_color="off")
        c.metric(f"{nom} · ancho", f"{E.num(D['ancho'])} mm", f"{E.num(D['ancho'] - ref['cal_ancho'])} mm frente al calibrador" if ref else None, delta_color="off")
    else:
        c.error(f"{nom}: {R['metodos'][k].get('error', D.get('error', 'sin medida'))}")
juntas = base.copy()
for k in motor.METODOS:
    if "mascara" in R["metodos"][k]:
        juntas = E.contorno(juntas, O(R["metodos"][k]["mascara"], True), E.COL[k], 2)
st.image(juntas, caption="Las cuatro máscaras: reglas (gris), Random Forest (verde claro), U-Net (verde) y SAM (verde oscuro)", width=420)

tabs = st.tabs(["Reglas", "Random Forest", "U-Net", "SAM", "Color y carta RHS"])
with tabs[0]:
    D = R["metodos"]["clasico"]
    if "error" in D:
        st.error(D["error"])
    else:
        c1, c2, c3 = st.columns(3)
        c1.image(base, caption="1 · La foto", use_container_width=True)
        c2.image(E.a_color(np.log1p(O(D["dist"])), 0, np.log1p(200)), caption="2 · Distancia a un fondo local (claro = lejos del fondo)", use_container_width=True)
        k = c3.slider("3 · Umbral k (veces la dispersión del fondo)", 2.0, 40.0, float(D["k"]), 1.0)
        mk = motor.mascara_reglas(D["fondo"], R["vis"], k)
        if mk is None:
            c3.warning("Sin máscara con este umbral.")
        else:
            c3.image(E.contorno(base, O(mk, True), E.COL["clasico"]), caption=f"máscara con k = {k:.0f}: {E.num(mk.sum() / s ** 2, 0)} mm²", use_container_width=True)
        fig = go.Figure(go.Scatter(x=[c[0] for c in D["curva"]], y=[c[1] for c in D["curva"]], mode="lines+markers", line=dict(color="#AEB6C0")))
        fig.add_vline(x=D["k"], line_dash="dash", line_color=E.AMARILLO, annotation_text=f"elegido: k = {D['k']:.0f}")
        fig.add_vline(x=k, line_color=E.COL["clasico"])
        fig.update_layout(xaxis_title="umbral k", yaxis_title="área (mm²)")
        st.plotly_chart(E.plotly_oscuro(fig, 260), use_container_width=True)
        st.caption(f"Sin entrenamiento: elige el umbral donde el área deja de caer y retira la sombra pegada al borde ({E.num(D['halo_mm2'], 0)} mm²).")
with tabs[1]:
    D = R["metodos"]["rf"]
    c1, c2, c3 = st.columns(3)
    NOMR = {"L": "luminosidad (L*)", "b": "eje azul-amarillo (b*)", "L_std4": "textura: variación local de L*", "dist_fondo": "distancia al color del fondo"}
    r_ = c1.selectbox(f"1 · Rasgo por píxel (4 de {D['n_rasgos']})", list(D["rasgos"]), format_func=lambda n: NOMR.get(n, n))
    c1.image(E.a_color(O(D["rasgos"][r_])), caption=NOMR.get(r_, r_), use_container_width=True)
    c2.image(E.a_color(O(D["prob"]), 0, 1), caption="2 · Probabilidad de flor: proporción de los 100 árboles que votan «flor»", use_container_width=True)
    u_ = c3.slider("3 · Umbral de probabilidad", 0.05, 0.95, 0.5, 0.05, key="u_rf")
    c3.image(E.contorno(base, O(motor.posprocesar(D["prob"] > u_), True), E.COL["rf"]), caption=f"máscara con umbral {E.num(u_, 2)}", use_container_width=True)
    st.caption("Aprendizaje automático: aprendió de las máscaras del método clásico; hiperparámetros por validación cruzada anidada y agrupada por accesión.")
with tabs[2]:
    D = R["metodos"]["unet"]
    c1, c2, c3 = st.columns(3)
    e_ = c1.slider("1 · Etapa del codificador", 1, len(D["etapas"]), 3)
    c1.image(E.a_color(O(D["etapas"][e_ - 1])), caption=f"etapa {e_}: 1/{2 ** e_} de la resolución, {D['canales'][e_ - 1]} mapas de rasgos", use_container_width=True)
    c2.image(E.a_color(O(D["prob"]), 0, 1), caption="2 · Probabilidad de flor del decodificador", use_container_width=True)
    u_ = c3.slider("3 · Umbral de probabilidad", 0.05, 0.95, 0.5, 0.05, key="u_unet")
    c3.image(E.contorno(base, O(motor.posprocesar(D["prob"] > u_), True), E.COL["unet"]), caption=f"máscara con umbral {E.num(u_, 2)}", use_container_width=True)
    st.caption("Aprendizaje profundo: codificador MobileNetV2 preentrenado en ImageNet y decodificador en U, entrenados en CPU.")
with tabs[3]:
    D = R["metodos"]["sam"]
    c1, c2, c3 = st.columns(3)
    ind = np.ascontiguousarray(R["vis"].copy())
    cj, pt = D["caja"], D["punto"]
    cv2.rectangle(ind, (int(cj[0]), int(cj[1])), (int(cj[2]), int(cj[3])), (255, 255, 255), 8)
    cv2.rectangle(ind, (int(cj[0]), int(cj[1])), (int(cj[2]), int(cj[3])), (11, 99, 83), 4)
    cv2.circle(ind, (int(pt[0, 0]), int(pt[0, 1])), 16, (255, 255, 255), -1)
    cv2.circle(ind, (int(pt[0, 0]), int(pt[0, 1])), 11, (11, 99, 83), -1)
    c1.image(O(ind), caption=f"1 · La indicación: recuadro y punto, tomados de {D['indicacion_de']}", use_container_width=True)
    i_ = c2.radio("2 · Candidata", [1, 2, 3], index=D["elegida"], horizontal=True, format_func=lambda i: f"{i} · IoU est. {E.num(D['puntuaciones'][i - 1], 3)}")
    c2.image(E.contorno(base, O(D["candidatas"][i_ - 1], True), E.COL["sam"]), caption=f"candidata {i_}", use_container_width=True)
    c3.image(E.contorno(base, O(D["mascara"], True), E.COL["sam"]), caption=f"3 · La elegida: la de mayor IoU estimada ({D['elegida'] + 1})", use_container_width=True)
    st.caption("Modelo fundacional: no se entrena con nuestras flores; segmenta lo que se le indica.")
with tabs[4]:
    C = R["color"]
    if R["tipo"] != "RAW":
        st.warning("Foto JPG: el color se estimó sin el RAW; no es comparable con el de la colección.")
    rgb = np.clip(lab2rgb(np.array([[[C["L"], C["a"], C["b"]]]]))[0, 0], 0, 1)
    hexc = "#%02x%02x%02x" % tuple(int(v * 255) for v in rgb)
    c1, c2 = st.columns([1, 2])
    c1.markdown(f'<div class="muestra" style="background:{hexc}"></div>', unsafe_allow_html=True)
    c1.markdown(f"**Pétalo** (calibrado con {C['fuente_gris']}): L\\* {E.num(C['L'], 0)} · a\\* {E.num(C['a'], 0)} · b\\* {E.num(C['b'], 0)}  \n**Grupo de color:** {C['grupo']}")
    pal = modelos()["paleta"].reset_index(drop=True)
    fig = go.Figure()
    for j, r in pal.iterrows():
        fig.add_bar(y=["esta flor", "media de la colección"], x=[C["paleta"][j], r["proporcion_media"]], orientation="h", marker_color=r["hex"], name=str(r.get("interpretacion", r["color"])))
    fig.update_layout(barmode="stack", xaxis_tickformat=".0%", legend=dict(orientation="h", y=-0.35))
    c2.markdown("**Paleta de la flor en los cuatro colores comunes de la colección (F-52)**")
    c2.plotly_chart(E.plotly_oscuro(fig, 200), use_container_width=True)
    st.markdown("**Flores de la colección con el color más parecido, y su código RHS anotado a mano**")
    v = C["vecinos"][["accesion", "rep", "codigo_estandarte", "grupo_carta", "petalo_L_primera", "petalo_a_primera", "petalo_b_primera", "dE"]].copy()
    v.columns = ["accesión", "repetición", "código RHS", "grupo de la carta", "L*", "a*", "b*", "diferencia de color (ΔE)"]
    st.dataframe(v.round(1), hide_index=True, use_container_width=True)
    col = modelos()["coleccion"]
    va = col[col["grupo_carta"] == "violeta azulado"]
    rng = np.random.default_rng(0)
    fig2 = go.Figure(go.Scatter(x=va["numero"] + rng.uniform(-0.2, 0.2, len(va)), y=va["petalo_L_primera"], mode="markers", marker=dict(color="#2A9F72", size=6, opacity=0.5),
                                text=va["codigo_estandarte"] + " · " + va["accesion"], hovertemplate="%{text}<br>L* %{y:.0f}<extra></extra>", name="colección"))
    vv = C["vecinos"]
    fig2.add_scatter(x=vv["numero"], y=vv["petalo_L_primera"], mode="markers", marker=dict(color=E.AMARILLO, size=12, line=dict(color="white", width=1)), name="las 5 más parecidas")
    fig2.add_hline(y=C["L"], line_dash="dash", line_color=E.AMARILLO, annotation_text="L* de esta flor")
    fig2.update_layout(xaxis_title="número RHS del estandarte (violeta azulado)", yaxis_title="L* del pétalo")
    st.plotly_chart(E.plotly_oscuro(fig2, 340), use_container_width=True)
    st.info("No es una conversión al código RHS: la tabla de equivalencias entre la carta y CIELAB no está disponible (P-05). Son las flores de la colección "
            "con el color calibrado más parecido y el código que se les anotó a mano.")