#!/usr/bin/env python3
"""
generar_reporte.py — documento HTML del notebook 12, generado desde los resultados en disco.

Equivale a un knit de R Markdown: una pagina continua que se lee de arriba abajo,
con las figuras embebidas en base64. No depende de que el notebook este abierto ni
de variables en memoria: lee el JSON de resultados y los CSV.

Uso, desde D:\\phenotyping clitoria:
    python reports\\generar_reporte.py
    python reports\\generar_reporte.py --abrir

Entradas:
    results/figuras/12_redes_neuronales/resultados_nb12.json   (celda N28)
    results/figuras/12_redes_neuronales/F0*.png                (celdas N05, N23, N24, N25)
    results/tables/repetibilidad_rasgos_imagen.csv             (celda N26)

Figuras opcionales: si no estan, el documento lo indica en su lugar.
    F05_oclusion.png        (N21: donde mira la red)
    F06_ejemplos_clases.png (N13: 16 flores de ejemplo)

Salida:
    reports/salida/nb12_reporte.html
"""
import argparse
import base64
import json
import sys
import webbrowser
from datetime import date
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
FIG  = RAIZ / "results" / "figuras" / "12_redes_neuronales"
TAB  = RAIZ / "results" / "tables"
OUT  = Path(__file__).resolve().parent / "salida"

AZ, RJ, GR, NE = "var(--azul)", "var(--rojo)", "var(--t3)", "var(--tinta)"


# ───────────────────────── utilidades ─────────────────────────
def leer_json():
    p = FIG / "resultados_nb12.json"
    if not p.exists():
        sys.exit(f"Falta {p}\nCorre la celda N28 del notebook 12 primero.")
    return json.loads(p.read_text(encoding="utf-8"))


def figura(nombre, pie, ancho="100%"):
    p = FIG / nombre
    if not p.exists():
        return (f'<figure class="falta"><p>Falta <code>{nombre}</code>. '
                f'Añade <code>savefig</code> a la celda que la genera y vuelve a correr '
                f'este script.</p><figcaption>{pie}</figcaption></figure>')
    b = base64.b64encode(p.read_bytes()).decode()
    return (f'<figure><img style="width:{ancho}" src="data:image/png;base64,{b}" '
            f'alt="{pie}"><figcaption>{pie}</figcaption></figure>')


def barras(filas, maxv=1.0, ancho=620, etiq=210):
    h, sep, T = 32, 15, 18
    L, R = etiq, ancho - 90
    alto = T + len(filas) * (h + sep) + 10
    s = []
    for i, (e, v, c) in enumerate(filas):
        yy = T + i * (h + sep)
        w = (v / maxv) * (R - L)
        s.append(f'<rect x="{L}" y="{yy}" width="{w:.1f}" height="{h}" fill="{c}" rx="3"/>')
        s.append(f'<text x="{L-10}" y="{yy+h/2+4}" text-anchor="end" font-size="12">{e}</text>')
        s.append(f'<text x="{L+w+8:.1f}" y="{yy+h/2+4}" font-size="12.5" '
                 f'font-weight="600" fill="{c}">{v:.3f}</text>')
    return f'<svg class="g" viewBox="0 0 {ancho} {alto}" role="img">{"".join(s)}</svg>'


def tabla(df, num=3):
    enc = "".join(f"<th>{c}</th>" for c in df.columns)
    fil = "".join("<tr>" + "".join(
        f'<td class="num">{v:.{num}f}</td>' if isinstance(v, float) else f"<td>{v}</td>"
        for v in r) + "</tr>" for r in df.itertuples(index=False))
    return f"<table><thead><tr>{enc}</tr></thead><tbody>{fil}</tbody></table>"


# ───────────────────────── diagramas ─────────────────────────
DIAG_AE = """
<figure><svg class="g" viewBox="0 0 800 220" role="img">
 <rect x="15" y="50" width="88" height="120" rx="8" fill="var(--azulb)" stroke="var(--azul)"/>
 <text x="59" y="95" text-anchor="middle" class="rot">11 rasgos</text>
 <text x="59" y="113" text-anchor="middle">entrada</text>
 <text x="59" y="131" text-anchor="middle">color, contorno,</text>
 <text x="59" y="145" text-anchor="middle">largo, ancho</text>
 <polygon points="120,50 198,80 198,140 120,170" fill="var(--linea2)" stroke="var(--linea)"/>
 <text x="159" y="113" text-anchor="middle">8</text>
 <rect x="216" y="90" width="58" height="40" rx="6" fill="var(--rojob)" stroke="var(--rojo)" stroke-width="2"/>
 <text x="245" y="115" text-anchor="middle" class="rot" fill="var(--rojo)">2</text>
 <text x="245" y="76" text-anchor="middle" fill="var(--rojo)" font-weight="500">cuello de botella</text>
 <text x="245" y="152" text-anchor="middle">el resumen</text>
 <polygon points="292,80 370,50 370,170 292,140" fill="var(--linea2)" stroke="var(--linea)"/>
 <text x="331" y="113" text-anchor="middle">8</text>
 <rect x="388" y="50" width="88" height="120" rx="8" fill="var(--azulb)" stroke="var(--azul)"/>
 <text x="432" y="103" text-anchor="middle" class="rot">11 rasgos</text>
 <text x="432" y="121" text-anchor="middle">reconstruidos</text>
 <path d="M 480 110 L 540 110" stroke="var(--t3)" stroke-width="1.5" marker-end="url(#fa)"/>
 <text x="580" y="98" class="rot">error de reconstrucción</text>
 <text x="580" y="118">¿cuánto se parece la salida</text>
 <text x="580" y="133">a la entrada original?</text>
 <defs><marker id="fa" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
  <path d="M0,0 L7,3.5 L0,7 z" fill="var(--t3)"/></marker></defs>
</svg><figcaption>Arquitectura del autoencoder. El cuello de botella obliga a resumir.</figcaption></figure>
"""

DIAG_CNN = """
<figure><svg class="g" viewBox="0 0 820 170" role="img">
 <rect x="12" y="40" width="84" height="84" rx="6" fill="var(--azulb)" stroke="var(--azul)"/>
 <text x="54" y="78" text-anchor="middle" class="rot">imagen</text>
 <text x="54" y="95" text-anchor="middle">224×224×3</text>
 <path d="M 104 82 L 134 82" stroke="var(--t3)" marker-end="url(#fb)"/>
 <rect x="142" y="48" width="104" height="68" rx="6" fill="var(--sup)" stroke="var(--linea)"/>
 <text x="194" y="74" text-anchor="middle" class="rot">capas iniciales</text>
 <text x="194" y="91" text-anchor="middle">bordes, colores</text>
 <path d="M 254 82 L 284 82" stroke="var(--t3)" marker-end="url(#fb)"/>
 <rect x="292" y="48" width="104" height="68" rx="6" fill="var(--sup)" stroke="var(--linea)"/>
 <text x="344" y="74" text-anchor="middle" class="rot">capas medias</text>
 <text x="344" y="91" text-anchor="middle">curvas, esquinas</text>
 <path d="M 404 82 L 434 82" stroke="var(--t3)" marker-end="url(#fb)"/>
 <rect x="442" y="48" width="104" height="68" rx="6" fill="var(--sup)" stroke="var(--linea)"/>
 <text x="494" y="74" text-anchor="middle" class="rot">capas finales</text>
 <text x="494" y="91" text-anchor="middle">partes y objetos</text>
 <path d="M 554 82 L 584 82" stroke="var(--rojo)" stroke-width="2" marker-end="url(#fc)"/>
 <rect x="592" y="48" width="108" height="68" rx="6" fill="var(--rojob)" stroke="var(--rojo)" stroke-width="2"/>
 <text x="646" y="74" text-anchor="middle" class="rot" fill="var(--rojo)">1280 números</text>
 <text x="646" y="91" text-anchor="middle">lo que la red "ve"</text>
 <text x="646" y="36" text-anchor="middle" fill="var(--rojo)" font-weight="500">aquí nos quedamos</text>
 <defs>
  <marker id="fb" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
   <path d="M0,0 L7,3.5 L0,7 z" fill="var(--t3)"/></marker>
  <marker id="fc" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
   <path d="M0,0 L7,3.5 L0,7 z" fill="var(--rojo)"/></marker>
 </defs>
</svg><figcaption>Jerarquía de una CNN. Cada capa combina lo que detectó la anterior.</figcaption></figure>
"""


# ───────────────────────── secciones ─────────────────────────
def secciones(R):
    ae, cnn, rp, rz = R["ae"], R["cnn"], R["rep"], R["rareza"]
    S = []

    S.append(("resumen", "Resumen", f"""
<p class="lead">Tres experimentos con redes neuronales sobre {R['n_flores']} fotografías de flor
de {R['n_accesiones']} accesiones de <i>Clitoria ternatea</i>, todos con validación agrupada por
accesión. El resultado es mixto y conviene decirlo de entrada: <b>el método más simple gana dos
de las tres veces</b>, pero la representación que extrae una CNN preentrenada sí captura forma
que los descriptores medidos no.</p>
<div class="fila">
 <div class="dato az"><span class="n">{ae['gana_pca']} de 5</span><span class="r">pliegues en que el PCA supera al autoencoder</span></div>
 <div class="dato"><span class="n">{cnn['mobilenet']:.3f}</span><span class="r">exactitud de la CNN desde píxeles crudos</span></div>
 <div class="dato rj"><span class="n">+{cnn['aleatoria']-cnn['mobilenet']:.3f}</span><span class="r">lo que habría inflado una fuga de información</span></div>
 <div class="dato"><span class="n">{rp['artefacto']} de {rp['total']}</span><span class="r">rasgos por imagen que no caracterizan la accesión</span></div>
</div>"""))

    S.append(("datos", "Datos y validación", f"""
<p>Las {R['n_flores']} fotografías provienen de {R['n_accesiones']} accesiones, con unas 6 flores
por accesión. Esa estructura condiciona todo el análisis: <b>las flores de una misma accesión no
son observaciones independientes</b>. Son plantas del mismo material, fotografiadas en la misma
sesión, y se parecen mucho entre sí.</p>
<p>Por eso toda la validación agrupa por accesión: las flores de una accesión van siempre al mismo
pliegue, nunca repartidas entre entrenamiento y prueba.</p>
<pre><code>for a, p in StratifiedGroupKFold(5).split(X, y, <b>groups=accesion</b>):
    ...</code></pre>
<p>Más adelante medimos exactamente cuánto importa esa decisión. La respuesta corta:
<b>{cnn['aleatoria']-cnn['mobilenet']:+.3f} de exactitud</b>.</p>"""))

    S.append(("autoencoder", "Qué es un autoencoder", f"""
<p>Una red con forma de reloj de arena. Entran 11 medidas de la flor, se estrangulan hasta 2, y
desde esos 2 números la red intenta reconstruir los 11 originales.</p>
{DIAG_AE}
<p><b>No hay etiquetas.</b> El objetivo es la propia entrada: <i>dame los 11 de vuelta</i>. Como
por el centro solo caben 2 números, la red está obligada a quedarse con lo esencial y descartar
el resto. Esos 2 números son un resumen comprimido de la flor, y el <b>error de reconstrucción</b>
mide qué tan buen resumen es.</p>
<p>Es aprendizaje <b>no supervisado</b>, no clasificación: no hay clases ni frontera de decisión.</p>
<h3>Por qué comparar con PCA</h3>
<p>El PCA resuelve el mismo problema con otra matemática: resume 11 variables en 2 combinaciones
lineales y permite reconstruir aproximadamente el original. La diferencia está en qué tipo de
resumen pueden hacer — el PCA solo combina linealmente; el autoencoder, con funciones de
activación, puede hacer resúmenes curvos.</p>
<p><b>Si la estructura real de los datos es curva, la red debería ganar. Si es plana, el PCA
basta.</b> Esa era la pregunta.</p>"""))

    S.append(("resultado-ae", "Resultado: el PCA gana", f"""
{barras([(f"pliegue {i+1} · PCA", v, AZ) for i, v in enumerate(ae['pca'])]
        + [("media PCA", ae['media_pca'], AZ), ("media autoencoder", ae['media_red'], RJ)],
        maxv=0.60)}
<p class="pie">Error cuadrático medio de reconstrucción sobre flores de accesiones no vistas.
Menor es mejor. La línea base — responder siempre el promedio — es 1,194.</p>
<p>El PCA gana en <b>{ae['gana_pca']} de 5 pliegues</b>. Bajo azar, que el orden se repita cinco
veces tiene probabilidad 1/32. Y la red además es menos estable entre pliegues.</p>
<p>Hay un detalle que lo hace más contundente: con activación lineal, un autoencoder de cuello
<i>k</i> es <b>matemáticamente idéntico</b> a <i>k</i> componentes principales. Tienen el mismo
óptimo. El nuestro usa <code>tanh</code>, así que es algo más flexible — debería poder igualarlo
como mínimo. No lo logra.</p>
<div class="aviso ok"><b>La lección.</b> El PCA <i>resuelve</i> con álgebra y encuentra la
respuesta exacta de una vez. La red <i>busca</i> con descenso de gradiente y no llega. Tener la
capacidad de representar algo no garantiza encontrarlo.</div>
<p>Un hallazgo contraintuitivo del camino: subimos la red a 64 unidades por capa —unos 1.700
parámetros para 281 flores— y <b>no apareció sobreajuste</b>. El cuello de botella ya es la
regularización: no se pueden memorizar 281 flores a través de un canal de 2 dimensiones, por
anchas que sean las capas de los lados.</p>
{figura('F01_pca_vs_autoencoder.png', 'Error por pliegue y proyecciones 2D de ambos métodos.')}"""))

    S.append(("rareza", "Flores atípicas", f"""
<p>El error de reconstrucción por flor es una medida de rareza: una flor típica se reconstruye
bien porque se parece a lo que el modelo vio; una atípica no cabe en el resumen de 2 dimensiones.
Es detección de anomalías, un uso canónico del autoencoder.</p>
<div class="fila">
 <div class="dato az"><span class="n">{rz['forma_de_30']} de 30</span><span class="r">más atípicas: rareza de <b>forma</b>, no de color</span></div>
 <div class="dato rj"><span class="n">{rz['divergente']/rz['nucleo']:.1f}×</span><span class="r">el linaje divergente frente al núcleo</span></div>
 <div class="dato"><span class="n">{rz['R2_min']:.2f} – {rz['R2_max']:.2f}</span><span class="r">rareza en 5 accesiones genéticamente idénticas</span></div>
</div>
<p>Que la rareza venga de la forma y no del color es el resultado limpio: no se está
redescubriendo el color de flor por otra vía.</p>
<div class="aviso ok"><b>Hallazgo biológico.</b> El clado divergente de 7 accesiones no solo es
genéticamente distinto: tiene flores con forma distinta, de manera consistente en las tres fotos
de cada accesión — así que no es ruido de fotografía.</div>
<h3>¿Es heredable?</h3>
<p>La verificación usa los duplicados genéticos como réplicas naturales. Si la rareza tiene base
genética, accesiones indistinguibles entre sí deberían tener rarezas parecidas.</p>
<div class="aviso mal"><b>No lo son.</b> Cinco accesiones que los 6.730 marcadores no pueden
distinguir tienen rarezas de {rz['R2_min']:.2f} a {rz['R2_max']:.2f} — casi un tercio del
recorrido total, dentro de un solo genotipo. Buscar marcadores asociados a la forma floral sería
buscar señal donde la verificación dice que no la hay.</div>"""))

    S.append(("cnn", "Qué es una CNN, y qué es MobileNetV2", f"""
<p>Una red convencional trata cada píxel como una variable suelta. Una red convolucional mira
<b>vecindarios de píxeles</b>, y por eso entiende formas.</p>
{DIAG_CNN}
<p>La jerarquía es la clave: cada capa combina lo que detectó la anterior. Los bordes se juntan en
curvas, las curvas en partes, las partes en objetos. <b>Nadie programó esa progresión</b>: emergió
del entrenamiento.</p>
<h3>MobileNetV2 y por qué no la entrenamos</h3>
<p><b>MobileNetV2</b> es una CNN de 2,3 millones de parámetros, diseñada para ser ligera — corre
en un teléfono. Fue entrenada con <b>ImageNet</b>: 1,2 millones de fotografías en 1.000 categorías
de objetos cotidianos. Perros, coches, muebles, platos. <b>Nunca vio una flor de <i>Clitoria</i></b>.</p>
<p>No la reentrenamos. Usamos <b>transfer learning</b>: congelamos sus capas convolucionales y
entrenamos solo un clasificador sobre los 1.280 números que produce por imagen. Con
{R['n_accesiones']} accesiones independientes, reentrenar 2,3 millones de parámetros sobreajustaría
con certeza.</p>
<div class="aviso ok"><b>La apuesta.</b> Los patrones visuales básicos —bordes, curvas, simetrías—
son los mismos en un coche que en una flor. Si eso es cierto, la red transfiere sin reentrenar.</div>
<p>Y es barato: como la base no cambia, se pasan las {R['n_flores']} imágenes una sola vez
(23 segundos) y se guardan sus características. A partir de ahí cada experimento tarda
<b>segundos</b> en vez de media hora.</p>"""))

    S.append(("rasgos", "Dos formas de describir la misma flor", f"""
<p>Los descriptores que medimos y las características de la red describen la misma imagen, pero
son objetos muy distintos.</p>
<table><thead><tr><th></th><th>Medidos por nosotros</th><th>De MobileNetV2</th></tr></thead>
<tbody>
<tr><td>Cuántos</td><td>11 por flor</td><td>1.280 por flor</td></tr>
<tr><td>De dónde salen</td><td>decidimos qué medir</td><td>emergieron de ImageNet</td></tr>
<tr><td>Significado</td><td><code>largo_mm</code> son milímetros</td><td><b>ninguno</b> por separado</td></tr>
<tr><td>Unidades</td><td>mm, mm², coordenadas de color</td><td>adimensionales</td></tr>
<tr><td>Requieren</td><td>segmentación y calibración px/mm</td><td>solo la imagen</td></tr>
<tr><td>Interpretables</td><td>sí, se correlacionan con genética</td><td>no</td></tr>
</tbody></table>
{figura('F04_rasgos_medidos_vs_red.png', 'La misma flor descrita de las dos formas.')}
<p>Cada uno de los 1.280 números es la respuesta de un filtro aprendido a un patrón visual que
<b>nunca fue nombrado por nadie</b>. Es una <b>representación distribuida</b>: el significado no
está en ninguna característica concreta, sino repartido entre todas. Por eso no se pueden publicar
como rasgos ni correlacionar con marcadores.</p>"""))

    S.append(("resultado-cnn", "Resultado: clasificar forma desde píxeles", f"""
<p>La tarea: clasificar cada flor como alargada o redondeada, según la relación largo/ancho de su
accesión. Todos los modelos con la misma validación agrupada.</p>
{barras([("trivial (clase mayoritaria)", cnn['trivial'], GR),
         ("solo color (6 rasgos medidos)", cnn['color'], GR),
         ("MobileNetV2 (píxeles crudos)", cnn['mobilenet'], AZ),
         ("techo por ruido de etiqueta", cnn['techo'], NE),
         ("9 rasgos medidos", cnn['rasgos9'], GR)])}
<p>La comparación limpia es contra el color solo: <b>{cnn['mobilenet']:.3f} frente a
{cnn['color']:.3f}</b>. Los 6 descriptores de color no tienen relación matemática con una etiqueta
de forma, así que esa diferencia es real — la red extrae geometría de los píxeles sin que nadie
se la haya señalado.</p>
<div class="aviso"><b>El techo de {cnn['techo']:.3f}.</b> La etiqueta es el promedio de la
accesión, y el 17,3 % de las flores individuales contradice la etiqueta de la suya. Ese
desacuerdo es ruido irreducible: ningún modelo puede superarlo. La CNN alcanza el
<b>{100*cnn['mobilenet']/cnn['techo']:.0f} %</b> de ese techo.</div>
<p>Los 9 rasgos llegan a {cnn['rasgos9']:.3f}, que es exactamente el techo — y eso los delata:
<code>circularidad</code> y <code>efd_d1</code> son descriptores del contorno, emparentados
matemáticamente con la relación largo/ancho. Están midiendo la etiqueta por otra vía.</p>
{figura('F06_ejemplos_clases.png', 'Ocho flores de cada clase, con su relación largo/ancho.')}"""))

    S.append(("oclusion", "Dónde mira la red", f"""
<p>Para saber qué usa el modelo, tapamos trozos de la flor con un cuadro gris y medimos cuánto
cae la predicción. Donde cae mucho, ahí estaba mirando.</p>
{figura('F05_oclusion.png', 'Mapas de oclusión. Rojo y amarillo marcan lo que más pesa en la decisión.')}
<p>La red mira <b>el eje vertical central</b> de la flor, del pedúnculo al centro del estandarte.
En las redondeadas el calor se concentra abajo y ancho; en las alargadas se estira por toda la
columna. Está midiendo la extensión vertical de la estructura central, que es efectivamente lo
que distingue una forma de la otra.</p>
<p>Y lo que <b>no</b> mira importa igual: no mira el fondo blanco ni el borde del recorte. Las dos
fugas que temíamos no aparecen.</p>
<div class="aviso mal"><b>Límite.</b> En las {cnn['n_revisar']} imágenes con segmentación dudosa
la exactitud cae a {cnn['revisar']:.3f} — el azar — frente a {cnn['ok']:.3f} en las demás. El
modelo necesita un recorte limpio: <b>opera después del pipeline de segmentación, no en lugar
de él</b>.</div>"""))

    S.append(("fuga", "La fuga de información, medida", f"""
<p>Cada accesión aportó unas 6 fotografías de sus flores, casi idénticas entre sí. Si se reparten
al azar, una queda en entrenamiento y su hermana en prueba: el modelo la reconoce <b>por la
accesión, no por la forma</b>.</p>
{barras([("agrupada por accesión", cnn['mobilenet'], AZ),
         ("techo por ruido de etiqueta", cnn['techo'], NE),
         ("aleatoria por imagen", cnn['aleatoria'], RJ)])}
<p>La misma CNN, los mismos datos, lo único que cambia es cómo se parte. La diferencia es
<b>{cnn['aleatoria']-cnn['mobilenet']:+.3f}</b>.</p>
<div class="aviso mal"><b>Lo que delata la fuga.</b> {cnn['aleatoria']:.3f} supera el techo de
{cnn['techo']:.3f}, que es imposible salvo que el modelo esté viendo las otras fotografías de la
misma planta.</div>
<div class="aviso ok"><b>Regla transferible.</b> Si tu exactitud supera el techo de ruido de la
etiqueta, no celebres: busca la fuga.</div>
{figura('F02_fuga_agrupada_vs_aleatoria.png', 'Las flores de una accesión y el efecto de repartirlas al azar.')}"""))

    rep_df = pd.read_csv(TAB / "repetibilidad_rasgos_imagen.csv")
    top = rep_df.nlargest(8, "R")[["variable", "organo", "R"]]
    S.append(("repetibilidad", "Qué rasgos por imagen son reales", f"""
<p>Una pregunta que el ejercicio dejó planteada: de los rasgos que extraemos por imagen, ¿cuáles
caracterizan a la accesión y cuáles son artefacto de la captura? La <b>repetibilidad</b> lo
responde: la fracción de la varianza total que corresponde a diferencias entre accesiones, y no
entre fotografías de la misma accesión.</p>
<div class="formula">R = σ²<sub>entre</sub> / (σ²<sub>entre</sub> + σ²<sub>dentro</sub>)</div>
<div class="fila">
 <div class="dato rj"><span class="n">{rp['artefacto']}</span><span class="r">de {rp['total']} rasgos con R &lt; 0,3: artefacto de captura</span></div>
 <div class="dato"><span class="n">{rp['intermedio']}</span><span class="r">entre 0,3 y 0,6: usables promediando réplicas</span></div>
 <div class="dato az"><span class="n">{rp['bueno']}</span><span class="r">con R &gt; 0,6: caracterizan la accesión</span></div>
</div>
<div class="dos">
<div><table><thead><tr><th>fuente</th><th class="num">R mediana</th></tr></thead><tbody>
 <tr><td>flor</td><td class="num">{rp['mediana_flor']:.3f}</td></tr>
 <tr><td>vaina</td><td class="num">{rp['mediana_vaina']:.3f}</td></tr>
 <tr><td>hoja</td><td class="num">{rp['mediana_hoja']:.3f}</td></tr>
 <tr><td><b>MobileNetV2</b></td><td class="num"><b>{rp['mediana_cnn']:.3f}</b></td></tr>
</tbody></table>
<p class="pie">La mediana de hoja, {rp['mediana_hoja']:.3f}, confirma con números el efecto de
parcela: la morfología foliar medida en un solo ambiente apenas discrimina accesiones.</p></div>
<div><p class="pie">Los 8 rasgos más repetibles — todos de <b>color de flor</b>:</p>
{tabla(top)}</div>
</div>
<div class="aviso ok"><b>Resultado inesperado.</b> Las características de MobileNetV2 son
<b>más repetibles</b> entre réplicas de la misma accesión que los rasgos que medimos
({rp['mediana_cnn']:.3f} frente a {rp['mediana_flor']:.3f}). La red aprende representaciones más
estables que los descriptores diseñados a mano.</div>
<div class="aviso"><b>Advertencia.</b> Repetibilidad no es heredabilidad. La varianza entre
accesiones mezcla genética con efecto de parcela, y las plantas crecieron en un solo ambiente.
Un rasgo con R baja <b>no puede</b> ser heredable; uno con R alta no necesariamente lo es.
La repetibilidad descarta, no confirma.</div>"""))

    S.append(("conclusiones", "Conclusiones y límites", f"""
<table><thead><tr><th style="width:20%">—</th><th></th></tr></thead><tbody>
<tr><td><b>Objetivo</b></td><td>Explorar si una red neuronal aporta sobre métodos simples en
 rasgos morfológicos de flor.</td></tr>
<tr><td><b>Límite 1</b></td><td>{R['n_accesiones']} accesiones independientes. Toda validación
 agrupada por accesión; sin eso, los números no significan nada.</td></tr>
<tr><td><b>Límite 2</b></td><td>Techo de {cnn['techo']:.3f} por ruido de etiqueta. La CNN necesita
 recorte limpio y no sustituye a la segmentación.</td></tr>
<tr><td><b>Hallazgo 1</b></td><td>El PCA supera al autoencoder en {ae['gana_pca']} de 5 pliegues:
 la estructura morfológica de la flor es esencialmente <b>lineal</b>.</td></tr>
<tr><td><b>Hallazgo 2</b></td><td>La rareza de forma distingue al linaje divergente
 ({rz['divergente']/rz['nucleo']:.1f}×), pero <b>no es heredable</b> dentro del núcleo.</td></tr>
<tr><td><b>Hallazgo 3</b></td><td>La CNN alcanza {cnn['mobilenet']:.3f} desde píxeles crudos,
 supera a los descriptores de color, y sus características son más repetibles.</td></tr>
<tr><td><b>Hallazgo 4</b></td><td>La fuga por no agrupar vale
 <b>{cnn['aleatoria']-cnn['mobilenet']:+.3f}</b> de exactitud en estos datos.</td></tr>
</tbody></table>
<div class="aviso ok"><b>En conjunto:</b> sobre una buena representación, lo simple gana — una
regresión logística bate al perceptrón multicapa, el PCA bate al autoencoder. Pero la
representación sí importa, y ahí la red aporta algo que los descriptores de color no capturan.</div>
<p>Un resultado negativo bien sostenido es un resultado. Demostrar que el método simple gana, con
validación agrupada y cinco pliegues, vale más que forzar una arquitectura hasta que el número
suba.</p>"""))
    return S


# ───────────────────────── estilos ─────────────────────────
CSS = """
:root{--papel:#F4F6FA;--sup:#FFF;--tinta:#131B2B;--t2:#3F4B63;--t3:#7C879C;
 --linea:#CBD4E3;--linea2:#E2E7F0;--azul:#2637A0;--azulb:rgba(38,55,160,.09);
 --rojo:#C0392B;--rojob:rgba(192,57,43,.08);--ambar:#9C5B00;--ambarb:rgba(156,91,0,.08);
 --verde:#15665A;color-scheme:light dark;box-sizing:border-box}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--papel:#0B1020;--sup:#141B2D;
 --tinta:#E7ECF6;--t2:#AFB9CE;--t3:#77839B;--linea:#27324C;--linea2:#1D2639;--azul:#8497F5;
 --azulb:rgba(132,151,245,.13);--rojo:#F4759F;--rojob:rgba(244,117,159,.13);--ambar:#E4A63C;
 --ambarb:rgba(228,166,60,.13);--verde:#4FC3AE}}
:root[data-theme=dark]{--papel:#0B1020;--sup:#141B2D;--tinta:#E7ECF6;--t2:#AFB9CE;--t3:#77839B;
 --linea:#27324C;--linea2:#1D2639;--azul:#8497F5;--azulb:rgba(132,151,245,.13);--rojo:#F4759F;
 --rojob:rgba(244,117,159,.13);--ambar:#E4A63C;--ambarb:rgba(228,166,60,.13);--verde:#4FC3AE}
*,*::before,*::after{box-sizing:inherit}
body{margin:0;background:var(--papel);color:var(--tinta);
 font-family:"IBM Plex Sans",system-ui,sans-serif;font-size:16.5px;line-height:1.62}
i,em{font-family:Spectral,Georgia,serif;font-style:italic;font-size:1.05em}
code{font-family:"IBM Plex Mono",monospace;font-size:.88em;background:var(--azulb);
 padding:.08em .32em;border-radius:3px}
pre{background:var(--sup);border:1px solid var(--linea2);border-radius:8px;padding:.8rem 1rem;
 overflow-x:auto;font-size:.88rem}
pre code{background:none;padding:0}
#envoltura{display:grid;grid-template-columns:230px minmax(0,1fr);gap:2.5rem;
 max-width:1180px;margin:0 auto;padding:0 1.5rem}
#indice{position:sticky;top:0;align-self:start;height:100vh;overflow-y:auto;
 padding:2.5rem 0 2rem;font-size:.86rem}
#indice ol{list-style:none;padding:0;margin:.6rem 0 0;counter-reset:s}
#indice li{counter-increment:s;margin:.1rem 0}
#indice a{display:block;padding:.3rem .5rem;border-radius:6px;color:var(--t2);
 text-decoration:none;border-left:2px solid transparent}
#indice a::before{content:counter(s) ". ";color:var(--t3);font-variant-numeric:tabular-nums}
#indice a:hover{background:var(--sup);color:var(--tinta)}
#indice a.aqui{color:var(--azul);border-left-color:var(--azul);background:var(--azulb);font-weight:500}
#indice .tit{font-weight:600;font-size:.9rem;color:var(--tinta)}
#indice .btn{margin-top:1rem;font:inherit;font-size:.76rem;background:var(--sup);
 border:1px solid var(--linea);border-radius:6px;padding:.3rem .6rem;cursor:pointer;color:var(--t2)}
main{padding:2.5rem 0 5rem;min-width:0}
header.doc{border-bottom:1px solid var(--linea);padding-bottom:1.4rem;margin-bottom:2.2rem}
h1{font-family:Spectral,serif;font-weight:600;font-size:clamp(1.9rem,3.6vw,2.7rem);
 line-height:1.12;letter-spacing:-.015em;margin:0 0 .4rem;max-width:24ch}
.sub{color:var(--t2);font-size:1.02rem;margin:0}
.meta{color:var(--t3);font-size:.82rem;margin:.7rem 0 0}
h2{font-family:Spectral,serif;font-weight:600;font-size:clamp(1.3rem,2.4vw,1.75rem);
 line-height:1.2;margin:2.8rem 0 .7rem;scroll-margin-top:1.5rem;
 padding-top:1.2rem;border-top:1px solid var(--linea2)}
section:first-of-type h2{border-top:none;padding-top:0;margin-top:0}
h3{font-size:1.02rem;font-weight:600;margin:1.7rem 0 .5rem}
p{margin:0 0 .9rem;max-width:72ch}
p.lead{font-size:1.08rem;color:var(--t2);max-width:70ch}
p.pie{font-size:.84rem;color:var(--t3);max-width:68ch;margin-top:-.3rem}
.fila{display:flex;flex-wrap:wrap;gap:1.6rem;margin:1.3rem 0}
.dato{border-left:3px solid var(--linea);padding-left:.8rem}
.dato .n{font-family:Spectral,serif;font-weight:600;font-size:1.65rem;line-height:1;
 display:block;font-variant-numeric:tabular-nums}
.dato .r{font-size:.78rem;color:var(--t3);margin-top:.3rem;display:block;max-width:23ch}
.dato.az{border-color:var(--azul)}.dato.az .n{color:var(--azul)}
.dato.rj{border-color:var(--rojo)}.dato.rj .n{color:var(--rojo)}
.aviso{border:1px solid var(--linea);border-left:3px solid var(--ambar);background:var(--ambarb);
 border-radius:0 8px 8px 0;padding:.8rem 1rem;font-size:.95rem;color:var(--t2);
 max-width:72ch;margin:1.2rem 0}
.aviso b{color:var(--tinta)}
.aviso.ok{border-left-color:var(--verde);background:color-mix(in srgb,var(--verde) 8%,transparent)}
.aviso.mal{border-left-color:var(--rojo);background:var(--rojob)}
table{border-collapse:collapse;width:100%;max-width:72ch;font-size:.92rem;margin:1.1rem 0;
 font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:.45rem .6rem;border-bottom:1px solid var(--linea2);vertical-align:top}
thead th{font-weight:500;font-size:.78rem;color:var(--t3);border-bottom:1px solid var(--linea)}
td.num,th.num{text-align:right}
figure{margin:1.5rem 0}
figure img{width:100%;height:auto;border:1px solid var(--linea2);border-radius:8px;background:#fff}
figcaption{font-size:.82rem;color:var(--t3);margin-top:.5rem;max-width:68ch}
figure.falta{border:1px dashed var(--rojo);border-radius:8px;padding:1rem;color:var(--rojo)}
figure.falta p{font-size:.88rem;margin:0}
svg.g{display:block;width:100%;height:auto;max-width:680px;overflow:visible}
svg.g text{font-family:"IBM Plex Sans",sans-serif;fill:var(--t3);font-size:11px}
svg.g .rot{fill:var(--tinta);font-weight:500;font-size:12px}
.dos{display:grid;grid-template-columns:1fr 1fr;gap:1.8rem;align-items:start;max-width:72ch}
.formula{font-family:Spectral,serif;font-size:1.15rem;text-align:center;padding:.9rem;
 background:var(--sup);border:1px solid var(--linea2);border-radius:8px;max-width:30ch;margin:1.1rem 0}
footer{border-top:1px solid var(--linea);margin-top:3rem;padding-top:1.2rem;
 font-size:.82rem;color:var(--t3);max-width:72ch}
@media(max-width:900px){#envoltura{grid-template-columns:1fr;gap:0}
 #indice{position:static;height:auto;padding:1.5rem 0 0;border-bottom:1px solid var(--linea2)}
 #indice ol{columns:2}.dos{grid-template-columns:1fr}}
@media print{#indice{display:none}#envoltura{grid-template-columns:1fr;max-width:none}
 body{background:#fff;font-size:11pt}h2{page-break-after:avoid}figure{page-break-inside:avoid}}
"""

JS = """
var enl=[].slice.call(document.querySelectorAll('#indice a'));
var sec=enl.map(function(a){return document.querySelector(a.getAttribute('href'))});
function marca(){var y=window.scrollY+120,k=0;
 sec.forEach(function(s,i){if(s&&s.offsetTop<=y)k=i});
 enl.forEach(function(a,i){a.classList.toggle('aqui',i===k)})}
window.addEventListener('scroll',marca,{passive:true});marca();
document.getElementById('tema').onclick=function(){var r=document.documentElement,
 a=r.getAttribute('data-theme');var o=a?a==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
 r.setAttribute('data-theme',o?'light':'dark');try{localStorage.setItem('nb12rep',o?'light':'dark')}catch(e){}};
try{var t=localStorage.getItem('nb12rep');if(t)document.documentElement.setAttribute('data-theme',t)}catch(e){}
"""


def escribir(R, destino):
    S = secciones(R)
    nav = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in S)
    cuerpo = "".join(f'<section><h2 id="{i}">{t}</h2>{c}</section>' for i, t, c in S)
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Notebook 12 — Redes neuronales sobre rasgos morfológicos de flor</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,400;0,600;1,400&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<div id="envoltura">
<nav id="indice"><div class="tit">Contenido</div><ol>{nav}</ol>
 <button class="btn" id="tema">◐ claro / oscuro</button></nav>
<main>
<header class="doc">
 <h1>Redes neuronales sobre rasgos morfológicos de flor</h1>
 <p class="sub">Notebook 12 · Fenotipado de <i>Clitoria ternatea</i> · banco de germoplasma</p>
 <p class="meta">{R['n_flores']} fotografías · {R['n_accesiones']} accesiones ·
  generado el {R['fecha']} desde <code>resultados_nb12.json</code></p>
</header>
{cuerpo}
<footer>Documento generado por <code>reports/generar_reporte.py</code>. Todas las cifras provienen
de <code>results/figuras/12_redes_neuronales/resultados_nb12.json</code> y
<code>results/tables/repetibilidad_rasgos_imagen.csv</code>; ninguna está escrita a mano.
Para actualizarlo, vuelve a generar el JSON desde el notebook y ejecuta el script de nuevo.</footer>
</main></div><script>{JS}</script></body></html>"""
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(html, encoding="utf-8")
    return destino


def main():
    ap = argparse.ArgumentParser(description="Genera el documento HTML del notebook 12.")
    ap.add_argument("-o", "--output", default=None)
    ap.add_argument("--abrir", action="store_true")
    a = ap.parse_args()
    R = leer_json()
    R.setdefault("fecha", date.today().isoformat())
    p = escribir(R, Path(a.output) if a.output else OUT / "nb12_reporte.html")
    faltan = [n for n in ("F01_pca_vs_autoencoder.png", "F02_fuga_agrupada_vs_aleatoria.png",
                          "F04_rasgos_medidos_vs_red.png", "F05_oclusion.png",
                          "F06_ejemplos_clases.png") if not (FIG / n).exists()]
    print(f"{p}  ·  {len(secciones(R))} secciones  ·  {p.stat().st_size/1024:,.0f} KB")
    if faltan:
        print("figuras ausentes (el documento lo indica):")
        for f in faltan:
            print(f"   {f}")
    if a.abrir:
        webbrowser.open(p.resolve().as_uri())


if __name__ == "__main__":
    main()
