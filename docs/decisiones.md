# Registro de decisiones — Fenotipado de *Clitoria ternatea*

Cada decisión que cambia cómo se miden, procesan, interpretan o guardan los datos queda aquí, con su fecha, su motivo y su evidencia.

**Reglas del registro**

- Los códigos `F-xx` no se reutilizan. Si una decisión se reemplaza, se marca **sustituida por F-yy** y se deja en el registro.
- Las cifras no se escriben a mano: se citan por su identificador en `docs/cifras_clave.csv` (por ejemplo, `CL-03`), que se genera con `scripts/generar_cifras_clave.py`.
- Las decisiones del proyecto genético tienen su propio registro (`D-xx`, en el repositorio `Dartseq-clitoria`, `docs/decisiones.md`).
- **Fuente** indica de dónde sale la decisión: un commit, un archivo o el registro de una sesión de trabajo. Lo marcado *por confirmar* no está verificado en una fuente primaria.

---

## 1. Identificación y selección de fotos

### F-01 · Identificar cada foto por OCR de su etiqueta
- **Fecha**: 2026-09-05 a 2026-09-06
- **Decisión**: asignar cada foto a su accesión leyendo la etiqueta por OCR y cruzándola con el diseño de campo (`metadata/diseno_campo.csv`).
- **Evidencia**: commits `39a739d` a `33c05de`; el último registra 2241 de 2241 fotos de datos identificadas en 136 accesiones.
- **Estado**: vigente.

### F-02 · Trabajar con los archivos RAW
- **Fecha**: 2026-09-06
- **Decisión**: procesar los archivos RAW (`.CR3`) y no los JPG. Cada foto se decodifica en dos versiones: lineal, para medir color, y sRGB, para segmentar.
- **Motivo**: el color debe medirse sobre datos lineales, sin el procesamiento de la cámara.
- **Fuente**: commit `67b89cb` ("Prototipo cerrado: RAW + cociente a parche").
- **Precisión (2026-11-24)**: los 816 JPG de `flores/` son los que la cámara guardaba junto a cada RAW (P-02, resuelta). Están procesados por la cámara: sirven para segmentar o entrenar modelos; el color se sigue midiendo en los RAW (F-09).
- **Estado**: vigente.

### F-03 · Tomas repetidas de flor como un solo individuo
- **Decisión**: fusionar como un solo individuo las fotos de la misma flor, con tres criterios: solapamiento de contorno ≥ 0.85, diferencia de área ≤ 6 % y diferencia de color ΔE ≤ 1.5.
- **Motivo**: cerca de la mitad de las fotos de flor eran tomas repetidas; contarlas como flores distintas inflaba la muestra y la repetibilidad.
- **Evidencia**: `CB-15` (fotos) frente a `CB-16` (individuos).
- **Precisión (2026-11-24)**: el procedimiento aplicado (notebook 09, celda 15) tiene cinco pasos: (1) tomas repetidas: IoU ≥ 0,95; o 0,90 a 0,95 con diferencia de área < 5 % y ΔE < 1; o IoU centrado ≥ 0,97 con diferencia de área < 3 %; (2) unión de flores guiada por el diseño de 3 flores por accesión, en dos niveles: A (forma ≥ 0,95 y área ≤ 3 %; el color solo veta si ΔE > 5 o cambia el grupo) y B (forma ≥ 0,85, área ≤ 6 %, ΔE ≤ 1,5 y mismo grupo de color), uniendo primero el par de nivel más alto y parando al llegar a 3; (3) decisiones manuales por accesión con fichas e imágenes (`metodo = revision`); si decide el instrumento, la accesión se excluye de la validación (`usar_en_validacion = False`); (4) dentro de cada individuo se descarta la toma cuya área se aparte más del 3 % de sus gemelas; (5) si aún sobran individuos, selección al azar estratificada por grupo de color (semilla 2026; `metodo = revision+azar`). Los umbrales de la decisión (0,85; 6 %; 1,5) corresponden solo al nivel B del paso 2.
- **Fuente**: notebook 09, celda 15 (antes *por confirmar*); revisión en `0.2-jep-calidad-imagen`, celdas 0.2-C10 a 0.2-C12.- **Estado**: vigente.

- **Precisión (2026-11-27)**: (a) las tomas de un individuo son la misma flor fotografiada de nuevo: separadas por una mediana de 5 s, con un IoU entre máscaras de fotos consecutivas de 0,985 (0,68 entre individuos distintos); (b) en ``individuos_flor.csv`` los descriptores son la media de todas las tomas: el descarte del paso 4 no se aplicó a la media; (c) la agrupación se verificó con un método independiente, invariante a la posición (IoU alineado entre máscaras), que coincide en 110 de 126 accesiones; las 17 accesiones con discrepancias o conteos distintos de 3 se revisaron a la vista con una propuesta de IA a ciegas, confirmada o corregida por el autor (``agrupacion_revision_17.csv``; notebook 3.0, celdas 3.0-C02b a 3.0-C02i).
### F-04 · Conjunto balanceado
- **Decisión**: para los análisis entre accesiones, usar 5 vainas, 5 hojas y 3 flores por accesión (`results/tables/balanceado_*.csv`).
- **Evidencia**: `CB-05`, `CB-06`, `CB-11`, `CB-12`, `CB-17`, `CB-18`.
- **Precisión (2026-11-24)**: el conjunto balanceado toma *hasta* 5 vainas, 5 hojas y 3 flores por accesión; no excluye las accesiones con menos. En vaina y hoja coincide con todos los individuos (`CB-05` = `CB-04`, `CB-11` = `CB-10`), con accesiones de 4 y 5 individuos; en flor, dos accesiones tienen menos de 3 individuos. En el artículo se describe como "hasta".
- **Fuente de la precisión**: `notebooks/articulo/0.1-jep-coleccion-datos.ipynb`, celda 0.1-C03.
- **Estado**: vigente.

---

## 2. Escala y segmentación

### F-05 · Escala por foto
- **Fecha**: finales de septiembre de 2026
- **Decisión**: calcular la escala (px/mm) en cada foto a partir del cuadro de 2 × 2 cm. Si el cuadro no se detecta, usar el valor global de 7.6245 px/mm y marcar la foto con `escala_inferida`.
- **Motivo**: la validación contra el calibrador reveló un error de escala de 2× con la suposición anterior de 1 cm.
- **Sustituye a**: la escala de 1 cm (tablas `*_escala1cm_obsoleto`, archivadas).
- **Fuente**: registro de sesión; `docs/archivo_manifiesto.csv`.
- **Estado**: vigente.

### F-06 · Segmentación de flores por fondo local
- **Fecha**: 2026-09-26
- **Decisión**: segmentar las flores por distancia de color a un modelo de fondo local (polinomio de segundo grado por canal Lab), con el umbral donde el área se estabiliza y GrabCut para las flores blancas.
- **Evidencia**: commit `81f55af` (804 de 804 flores segmentadas).
- **Estado**: vigente, complementada por F-08.

### F-07 · Fourier de flor anclado al pedúnculo
- **Fecha**: 2026-09-27
- **Decisión**: normalizar los coeficientes de Fourier de la flor y anclar el punto de inicio al pedúnculo.
- **Motivo**: los armónicos pares codificaban la orientación de la flor en la foto, no su forma.
- **Evidencia**: `results/tables/efd_flores_anclado.csv`; tras anclar, la forma de flor por Fourier sigue siendo poco repetible (`RP-12`).
- **Precisión (2026-11-24)**: el anclaje al pedúnculo fija el punto de inicio y la orientación, pero no la dirección de la asimetría. En flor, el signo de los coeficientes b y c es opuesto en cerca de la mitad de los pares de flores de una misma accesión, como al azar, por la colocación de cada flor; los a y d conservan el signo con mucha más frecuencia. La amplitud de cada armónico, que no depende del punto de inicio, la rotación ni el reflejo, es bastante más repetible que los coeficientes, pero no alcanza el nivel robusto: el resto de la baja repetibilidad de flor (`RP-12`) es variación real de forma o de postura. En vaina, los signos de b y c son más consistentes (la vaina es curva y asimétrica) y la amplitud no mejora; en hoja, todos los signos varían casi al azar y ninguna representación del contorno es repetible, probablemente por la apertura de los folíolos. Evidencia: notebook `0.3-jep-validacion-repetibilidad`, celdas 0.3-C05, 0.3-C06, 0.3-C08 y 0.3-C10.
- **Estado**: vigente.

### F-08 · Eliminar el halo de sombra de las flores
- **Fecha**: 2026-10-12
- **Decisión**: quitar de las máscaras de flor los píxeles de sombra conectados al borde: sin color, no más claros que el fondo, a no más de 20 unidades de L\* por debajo de él y a menos de 4 mm del borde exterior.
- **Motivo**: la sombra se sumaba al área en las flores pálidas.
- **Evidencia**: `HA-01` a `HA-06`. El estado previo queda en la columna `area_original_mm2` de `flores_recalculadas.csv` y en `data/interim/mascaras_flores_con_halo/`, que se conservan.
- **Código**: `scripts/recalcular_flores.py`.
- **Estado**: vigente.

---

## 3. Color

### F-09 · Calibración de color
- **Fecha**: 2026-10-11
- **Decisión**: normalizar por el parche gris (índice 20) de la carta y aplicar una matriz de color 3 × 3 global a los tres órganos. En las fotos de flor sin carta, estimar el gris a partir del fondo con una razón fija.
- **Alternativas descartadas**: normalizar con el parche verde (ΔE de 19 a 22) y usar una matriz por órgano (empeora el error en 0.71 de media).
- **Evidencia**: `CL-01` a `CL-06`; `metadata/calibracion_color.json`.
- **Estado**: vigente.

### F-10 · Grupos de color de flor
- **Fecha**: octubre de 2026
- **Decisión**: clasificar cada flor como **blanca o crema** si su croma es menor que 17, o si b\* > −10 y su tono es menor que 115; como **púrpura oscura** si L\* < 40; y como **azul** en el resto.
- **Motivo**: la regla anterior clasificaba como azules las flores crema de CIAT32195, CIAT32196 y CIAT32197.
- **Alcance**: es una etiqueta técnica que decide qué flores reciben el tratamiento de segmentación para flores blancas; no sustituye al código RHS.
- **Ampliación (2026-11-24)**: es también la clase de color de flor que se usa como factor de contraste en el objetivo 3 del artículo (F-25).
- **Evidencia**: `CL-07` a `CL-14`.
- **Sustituye a**: la clasificación anterior (`grupo_color_antiguo`).
- **Estado**: vigente.

---

## 4. Calidad, repetibilidad y validación

### F-11 · Datos manuales vigentes
- **Fecha**: 2026-09-26
- **Decisión**: el archivo manual vigente es `metadata/DATOS_CLITORIA_REVISADO.xlsx`, con 106 anomalías revisadas y su registro en `results/tables/anomalias_datos_manuales.csv`. `DATOS_CLITORIA_CURADOS.xlsx` es el archivo original de abril y se conserva sin cambios, pese a su nombre.
- **Estado**: vigente.

### F-12 · Criterio de repetibilidad en tres niveles
- **Fecha**: 2026-11-24
- **Decisión**: ningún rasgo se descarta por un solo método ni por un solo umbral. La repetibilidad se reporta como valor continuo con su intervalo de confianza, en tres niveles:
  - **robusto**: límite inferior del intervalo ≥ 0.6;
  - **con cautela**: estimación ≥ 0.6 y límite inferior por debajo;
  - **exploratorio**: estimación < 0.6.
- **Motivo**: el criterio binario anterior ocultaba rasgos casi útiles, como el área de vaina, y rasgos cuyo problema es el método de medida, no el órgano.
- **Evidencia**: `RP-01` a `RP-11` (totales); `RP-12` a `RP-17` (Fourier frente a color y forma clásica, por órgano) y `RP-18` a `RP-26` (los tres niveles, por órgano). La mayoría de los rasgos no útiles son coeficientes de Fourier (`RP-07`); en flor, casi ningún coeficiente de Fourier es robusto (`RP-12`), mientras los rasgos de color y forma clásica casi todos lo son (`RP-13`).
- **Sustituye a**: el uso de la columna `util` como único filtro.
- **Precisión (2026-11-24)**: `r_media` es la repetibilidad de la media de la accesión (ICC de una vía con corrección de Spearman-Brown para n individuos: 5 en vaina y hoja, 3 en flor), no la de un individuo (`r1`). El intervalo es un bootstrap de 400 remuestreos de accesiones (semilla 0; percentiles 2,5 y 97,5). Solo entran accesiones completas con n individuos y al menos 30 accesiones; en vaina, CIAT22614 se excluye de los rasgos de color por su REP5 imputada. Los coeficientes de Fourier con `r1` > 0,9 se marcan como sospechosos. Código: notebook 09, celda 16; la celda 49 es otra versión, que no produjo el archivo vigente. Verificado en `0.3-jep-validacion-repetibilidad`, celdas 0.3-C01 y 0.3-C10.
- **Estado**: vigente.

### F-13 · Validación por medias de accesión
- **Decisión**: comparar la imagen con el calibrador usando medias por accesión, con sesgo, límites de acuerdo de Bland-Altman, correlación y concordancia de Lin.
- **Motivo**: no hay identificador de planta. En vainas y hojas el número de foto no corresponde a la repetición manual; en flores la flor fotografiada *k* tiende a ser la repetición manual *k*, pero la correspondencia es parcial y no permite emparejar individuo por individuo con certeza.
- **Fuente de la precisión sobre flores**: registro de sesión; *por confirmar* con una cifra en `cifras_clave.csv`.
- **Evidencia**: `VA-01` a `VA-56`. Las cifras de validación de registros anteriores quedan sustituidas por estas.
- **Estado**: sustituida por F-34.

### F-14 · Selección de rasgos para la integración
- **Decisión**: seleccionar 40 rasgos agrupando los muy correlacionados (|ρ| > 0.8) y eligiendo en cada grupo el más repetible.
- **Evidencia**: `IN-01`; `results/tables/integracion/I03_seleccion_final.csv`.
- **Alcance**: pertenece al producto de integración con la genómica; la serie del artículo no lee `results/tables/integracion/` (F-24).
- **Estado**: vigente para la integración ya hecha; *por revisar* con el criterio de F-12.

---

## 5. Alcance y productos

### F-15 · La genómica va en un producto aparte
- **Fecha**: 2026-11
- **Decisión**: el análisis de fenómica no incluye la estructura genómica. La integración de los grupos con la genómica irá en un producto posterior.
- **Estado**: vigente.

### F-16 · Terminología
- **Decisión**: no llamar "flor doble" a las accesiones del grupo R2; tienen las alas mucho más grandes, y se usa un término técnico ("variedad de alas agrandadas").
- **Precisión (2026-11-24)**: los grupos R1 a R6 son grupos de redundancia genética (`grupo_redundancia`). El término describe el rasgo fenotípico; agrupar accesiones por su pertenencia a R2 es un dato genético y no se usa en la serie del artículo (F-24).
- **Estado**: vigente.

### F-17 · Árbol genético de referencia para las figuras
- **Fecha**: octubre de 2026
- **Decisión**: usar el árbol de *neighbor-joining* exportado por el proyecto genético (`data/external/dartseq/arbol_nj_referencia.nwk`), no UPGMA.
- **Sustituye a**: las figuras G01, G04, G05 y G05b hechas con UPGMA, que no deben usarse.
- **Estado**: vigente.

### F-22 · Alcance del artículo de la asignatura
- **Fecha**: 2026-11-24
- **Decisión**: el artículo de la asignatura Sistemas Inteligentes desarrolla la propuesta completa (`docs/propuesta_articulo.md`) con sus cuatro objetivos, acotada así: la comparación de segmentación se hace solo en flores; el conjunto de datos se prepara y se declara, sin publicarlo; las semillas quedan fuera. El artículo para CIAT desarrolla la misma propuesta con alcance completo.
- **Motivo**: el plazo (2 o 3 de diciembre de 2026) y la falta de GPU (P-13).
- **Sustituye a**: la pregunta acotada sobre características de una red preentrenada frente al Fourier, que queda como posible análisis complementario.
- **Estado**: sustituida por F-42.

### F-24 · La serie del artículo no usa datos genéticos
- **Fecha**: 2026-11-24
- **Decisión**: ningún notebook de `notebooks/articulo/` lee `data/external/dartseq`, `results/tables/integracion/` ni `results/tables/ml/`, ni columnas de origen genético: `linaje` (en `data/interim/cnn_flores_224/etiquetas.csv` y `results/tables/ml/M01_datos.csv`) y `grupo_redundancia` (grupos R1 a R6). Todo notebook que consolide datos comprueba, por nombre de columna y por valor, que no entra ninguna de ellas, y se detiene si la encuentra.
- **Motivo**: el artículo trata de fenotipado; un dato genético sesgaría la estructura fenotípica y la mezclaría con el producto de integración.
- **Evidencia**: `notebooks/articulo/0.1-jep-coleccion-datos.ipynb`, celdas 0.1-C03 y 0.1-C04. Las 41 tablas de `results/tables` y `metadata/` están limpias; el linaje y los grupos R1 a R6 solo aparecen en `results/tables/ml/`.
- **Desarrolla**: F-15.
- **Estado**: vigente.

### F-25 · Factores de contraste del objetivo 3
- **Fecha**: 2026-11-24
- **Decisión**: en el artículo de la asignatura, la estructura fenotípica se contrasta con: país y región de origen (P-19); los grupos de color de flor de F-10 (criterio por croma), por accesión según su grupo dominante (`CL-10` a `CL-12`), con las accesiones polimórficas señaladas (`CL-13`); y el estado biológico y la elevación del pasaporte (`metadata/ternatea_con_pasaporte.csv`, `CO-02` accesiones). Los morfotipos quedan fuera hasta que se definan con criterios fenotípicos (P-20).
- **Condición**: como los grupos de F-10 salen del color medido en la imagen, el contraste con ellos se reporta también con la estructura calculada sin descriptores de color, para separar el acuerdo que viene del propio color del que viene de forma y tamaño.
- **Motivo**: los únicos morfotipos disponibles (R1 a R6) son grupos de redundancia genética (F-24). El criterio por croma de F-10 es el que corrige la clasificación de las flores crema. El pasaporte es información no genómica.
- **Sustituye a**: los "morfotipos" y las "clases de color" sin especificar del objetivo 3 en `propuesta_articulo.md`.
- **Estado**: vigente.

---

## 6. Organización del proyecto

### F-18 · Qué se versiona en Git
- **Fecha**: 2026-11
- **Decisión**: se versionan el código, los documentos y las tablas de resultados. No se versionan las fotos, las máscaras, las figuras, los HTML ni los borradores de artículos o documentos de avances.
- **Evidencia**: `.gitignore`; commit `ef316e3`.
- **Riesgo abierto**: las fotos RAW, las máscaras y las figuras no tienen respaldo fuera del disco D:.
- **Estado**: vigente.

### F-19 · Cuenta de GitHub
- **Fecha**: 2026-11
- **Decisión**: todos los repositorios viven en la cuenta `jestebanpenafiel` (`phenotyping-clitoria` y `Dartseq-clitoria`). La cuenta anterior se eliminó tras verificar que ambos repositorios estaban completos en la nueva.
- **Estado**: vigente.

### F-20 · Archivar sin borrar
- **Fecha**: 2026-11
- **Decisión**: las versiones superadas se mueven a `_archivo/` (fuera de Git, pero con su historia en Git) y se registran en `docs/archivo_manifiesto.csv`. Nada se borra.
- **Hallazgo**: ninguna de las copias con nombre `antes_*` guardaba el estado previo; se habían escrito después del cambio.
- **Evidencia**: commit `ae6aa83`.
- **Estado**: vigente.

### F-21 · Las cifras se generan por código
- **Fecha**: 2026-11
- **Decisión**: toda cifra que aparezca en un documento sale de `docs/cifras_clave.csv`, generado por `scripts/generar_cifras_clave.py` a partir de las tablas versionadas. Ninguna cifra se toma de la memoria ni de registros de sesiones.
- **Motivo**: varias cifras circulaban en versiones distintas: la repetibilidad, los grupos de color y la validación.
- **Evidencia**: commit `866f0b6`.
- **Estado**: vigente.

- **Precisión (2026-11-30, 5.4)**: seis bloques nuevos con las cifras de la presentación y los artículos, desde las tablas de la serie ``articulo/``: segmentación (SG), hiperparámetros (HP), tamaño frente al calibrador (TM), color frente a la carta RHS (CR), partes (PT) y estructura (ES; desde ``estructura_resumen.csv`` de 5.4). Intervalos con el mismo método y semilla que las figuras de 5.1. ``cifras_clave.csv`` pasa de 190 a 367 cifras sin mover los identificadores anteriores.
### F-23 · Estructura de notebooks por etapas
- **Fecha**: 2026-11-24
- **Decisión**: el trabajo nuevo se organiza en una serie de notebooks numerados por etapa y paso (`<etapa>.<paso>-jep-<descripcion>.ipynb`), en `notebooks/articulo/`, con una carpeta de resultados por notebook y una bitácora cronológica (`docs/bitacora.md`). Los notebooks 01 a 13 no se renombran.
- **Motivo**: un notebook por paso hace visible qué se está haciendo y permite revisar cada paso por separado.
- **Fuente**: Cookiecutter Data Science y Noble (2009); detalle en `docs/estructura_proyecto.md`.
- **Estado**: vigente.

### F-26 · Estilo único de figuras
- **Fecha**: 2026-11-24
- **Decisión**: las figuras nuevas usan `scripts/estilo_figuras.py`: un color por órgano (vaina `#F28A55`, hoja `#3DA57A`, flor `#4A7EBB`) con un borde fino del mismo tono, más oscuro; grises pizarra para texto, ejes y rejilla; una paleta categórica para otros grupos y un gris claro para "sin dato"; sin títulos ni notas dentro de la figura. La norma se elige según el producto:
  - `presentacion`: Segoe UI 10 pt; letra de panel en negrita y un descriptor corto que escribe el autor.
  - `ieee`: Arial 9 pt; 88,9 o 181 mm de ancho; (a), (b) centradas bajo cada panel.
  - `apa`: Arial 9 pt; A, B arriba a la izquierda; número, título y nota fuera de la imagen.
  - `frontiers`: Arial 9 pt; 85 o 180 mm de ancho; A, B arriba a la izquierda.
  En `ieee`, `apa` y `frontiers` no hay descriptores de panel: la explicación va en el pie. Cada figura se guarda en PNG, TIFF (LZW) y PDF a 300 dpi, y las de presentación se registran en `results/figuras/presentacion/catalogo.csv` con su pie y las cifras que muestran.
- **Excepción a F-18**: `catalogo.csv` se versiona en Git, aunque las figuras no.
- **Motivo**: un estilo coherente con las figuras de referencia del proyecto y válido para las normas de cada producto.
- **Sustituye a**: la paleta `theme_clitoria` para las figuras nuevas; las anteriores no se rehacen. Las versiones previas del módulo quedan en los commits `ec1141b` (Palmer penguins) y `d7c63e2` (tres paletas).
- **Precisión (2026-11-24)**: los rótulos y los pies de las figuras van en inglés; los nombres de órgano se traducen con `NOMBRE_ORGANO` (pod, leaf, flower).
- **Estado**: vigente.
- **Precisión (2026-11-30, animaciones de 5.3)**: las animaciones de los métodos usan datos reales (funciones y modelos guardados, sin reentrenar) y muestran las flores con el pedúnculo abajo. En los pasos, solo el contorno del método con un filo blanco sobre la foto intacta, para no alterar el color de la flor; en el fotograma final, la flor con su color real y el fondo atenuado. Se guardan en GIF (con tramado) y MP4 en ``results/figuras/presentacion/animaciones/`` (no versionadas, F-18). La paleta, la tipografía y el idioma son parámetros, pendientes de la estética de la presentación. Los esquemas de arquitectura se dibujan aparte y se declaran en la declaración de uso de IA.
- **Precisión (2026-11-30, figuras definitivas de 5.1)**: cada figura se produce en tres destinos (presentación, IEEE y Frontiers) y dos idiomas, en ``results/figuras/<destino>/<idioma>/``, con un catálogo único versionado (``results/figuras/catalogo_figuras.csv``); las de la presentación se copian a ``presentacion/diapositivas/`` con el nombre del marcador de Claude Design (``CLITORIA_<n>_IMG_...``) y las tablas van en Markdown y CSV (``_TAB_``). Colores de los métodos de la rampa del sistema visual de la presentación, sin violeta: reglas #8A93A0 (línea base), Random Forest #8FBE41, U-Net #2A9F72 y SAM #0B6353; amarillo #F4C81E para la elección o el hallazgo. Times New Roman en presentación e IEEE; Arial en Frontiers; coma decimal en español. Criterio: figura cuando importa la forma; tabla cuando son pocos valores exactos. Sustituye, para las figuras nuevas, la norma de rótulos solo en inglés.
### F-27 · Partición por accesión, estratificada por día y color
- **Fecha**: 2026-11-24
- **Decisión**: en la serie del artículo, entrenamiento, validación y prueba se separan por accesión: todas las fotos de una accesión, incluidas las tomas repetidas de una flor (F-03), van al mismo conjunto. La selección de accesiones se estratifica por día de fotografía y por grupo de color dominante (F-10), de modo que la prueba incluya los dos bloques de normalización del color (febrero, con fondo; marzo, con carta) y flores blancas o crema.
- **Control**: como un mismo día puede quedar en entrenamiento y en prueba, las métricas se reportan también por día y por bloque de normalización. Si el tiempo lo permite, se añade como análisis de sensibilidad una validación que deja fuera un día completo.
- **Motivo**: cada accesión se fotografió en un solo día (P-04); agrupar por accesión deja muchos más grupos que agrupar por día (6 días en flor) y permite equilibrar el color y el bloque de normalización.
- **Fuente**: P-04; `results/tables/articulo/0.2-jep-calidad-imagen/sesiones_fotos.csv`.
- **Sustituye a**: la regla "por sesión de fotografía si se conoce" de `estructura_proyecto.md` y `propuesta_articulo.md`.
- **Estado**: vigente.
### F-28 · Excluir en el artículo las filas con foto compartida
- **Fecha**: 2026-11-24
- **Decisión**: en los análisis del artículo se excluye la fila REP5 de cada par de repeticiones que comparten foto (P-21): la foto pertenece a la REP1 por el orden de captura y la REP5 no se fotografió. La exclusión se aplica al cargar los datos, con la lista `results/tables/articulo/0.2-jep-calidad-imagen/exclusiones.csv` (1 fila de vaina y 3 de hoja). Las tablas validadas no se recalculan; las cifras `CB-*` se mantienen y el artículo declara la exclusión.
- **Motivo**: contar dos veces la misma medida infla la repetibilidad de esas accesiones y pondera doble una medida en su media; la lista es trazable y reversible.
- **Evidencia**: notebook `0.2-jep-calidad-imagen`, celdas 0.2-C07 a 0.2-C09.
- **Estado**: vigente.
### F-29 · Excluir en el artículo las fotos con escala mal detectada
- **Fecha**: 2026-11-24
- **Decisión**: se excluyen de los análisis del artículo las fotos cuya escala (px/mm) está mal detectada, confirmadas visualmente: el mismo encuadre que una foto vecina de la misma accesión, pero una escala distinta. Se buscan comparando cada foto con sus vecinas en orden de captura y señalando las que se apartan más del 15 % de todas las que tienen; las señaladas se revisan una a una. De 2 154 fotos, solo `IMG_8646` (hoja de CIAT19956: 9,47 px/mm frente a 6,78 en la foto siguiente, con el mismo encuadre) está mal detectada; las demás señaladas son cambios reales de distancia. Se añade a `results/tables/articulo/0.2-jep-calidad-imagen/exclusiones.csv`; las tablas validadas no se recalculan.
- **Limitación**: no detecta errores menores del 15 % ni un error compartido por todas las fotos de una accesión.
- **Evidencia**: notebook `0.2-jep-calidad-imagen`, celdas 0.2-C16 a 0.2-C18.
- **Estado**: vigente.
- **Precisión (2026-11-25)**: la foto no se excluye. Siguiendo el principio de F-05, recibe una escala inferida, la de la foto vecina en orden de captura con el mismo encuadre (0.2-C17), y queda marcada con `escala_inferida`. El valor global de F-05 no se usa porque se midió en flores y en hojas la escala cambia dentro de cada día.
### F-30 · Validación imagen-calibrador: accesiones incluidas y métricas
- **Fecha**: 2026-11-24
- **Decisión**: (1) la validación de flor excluye las accesiones cuyas flores se eligieron con el instrumento (`usar_en_validacion = False`: CIAT32197 y CIAT32208), como establece el paso 3 de F-03; `VA-41` a `VA-56` se regeneran sin ellas. (2) Además del sesgo, los límites de acuerdo, la correlación de Pearson y la concordancia de Lin, la validación reporta MAE, RMSE, MAPE y MAE sin sesgo (el error que queda al quitar el desfase constante) para los 7 pares, como cifras `VA-57` a `VA-84`. (3) La concordancia de Lin se calcula con momentos poblacionales (Lin, 1989) y los límites de acuerdo con la desviación típica muestral.
- **Motivo**: incluir esas accesiones inflaba la correlación y la concordancia de flor; la literatura reporta errores absolutos (`docs/revision_bibliografica.md`, sección 1); separar sesgo y error aleatorio distingue las diferencias de definición (P-01) del error de medida.
- **Precisa**: F-13.
- **Código**: `scripts/generar_cifras_clave.py`, función `validacion()`.
- **Evidencia**: notebook `0.3-jep-validacion-repetibilidad`, celdas 0.3-C02 y 0.3-C03.
- **Estado**: vigente.
### F-31 · Forma de flor por amplitudes de Fourier en el objetivo 3
- **Fecha**: 2026-11-24
- **Decisión**: en el objetivo 3, la forma de flor por Fourier se representa con `efd_d1` y la amplitud de los armónicos 2 a 10, √(a² + b² + c² + d²), calculadas al cargar los datos desde los coeficientes de `balanceado_flor.csv`; los coeficientes crudos no se usan. El nivel de F-12 de cada amplitud se toma de `results/tables/articulo/0.3-jep-validacion-repetibilidad/repetibilidad_amplitudes_flor.csv`, calculado con el mismo método que `repetibilidad_final.csv`. En vaina y hoja se mantienen los coeficientes. Las tablas validadas no se recalculan.
- **Motivo**: el signo de los coeficientes b y c de flor depende de la colocación de la flor, no de la accesión (precisión de F-07); la amplitud elimina ese artefacto.
- **Evidencia**: notebook `0.3-jep-validacion-repetibilidad`, celdas 0.3-C06, 0.3-C08, 0.3-C10 y 0.3-C11.
- **Estado**: vigente.
### F-32 · Validaciones principales del ancho de flor y del ancho de vaina
- **Fecha**: 2026-11-24
- **Decisión**:
  1. **Ancho de flor**: la validación principal excluye, además de las accesiones de F-30, las de la variedad de alas agrandadas (ancho de ala del calibrador mayor que el doble de la mediana de la colección, `VA-85`), porque en ellas la imagen mide la silueta con las alas abiertas y el calibrador un ancho cercano al del estandarte. Principal: `VA-87` a `VA-98`; sensibilidad con todas: `VA-49` a `VA-56` y `VA-81` a `VA-84`.
  2. **Ancho de vaina**: la medida principal de la imagen es el ancho máximo y la secundaria el ancho medio. La validación principal excluye las accesiones de `results/tables/articulo/0.3-jep-validacion-repetibilidad/exclusiones_calibrador.csv` (`VA-86`), en las que el calibrador registra menos del 70 % del ancho medido de forma independiente en dos o más de cinco repeticiones. Principal: `VA-99` a `VA-110`; secundaria: `VA-111` a `VA-122`; sensibilidad con todas: `VA-09` a `VA-24` y `VA-61` a `VA-68`. La comparación de repetibilidad entre imagen y calibrador en el ancho de vaina usa el mismo criterio (`ancho_vaina_escenarios.csv`).
  3. Se declara que el calibrador de hoja y vaina se registró en milímetros enteros.
  4. Estas accesiones solo salen del acuerdo con el calibrador: siguen en la repetibilidad de la imagen y en el objetivo 3. Las de alas agrandadas se marcan en las figuras.
- **Motivo**: los dos criterios son independientes de la imagen que se valida (el ancho de ala del calibrador, con un hueco natural, y una medida independiente del ancho de vaina); sin ellos, la validación mezclaría rasgos definidos de otra forma y un error de captura demostrado.
- **Precisa**: F-13, F-30.
- **Evidencia**: notebook `0.3-jep-validacion-repetibilidad`, celdas 0.3-C22 a 0.3-C31; P-23.
- **Estado**: vigente.
- **Precisión (2026-11-25)**: la variedad de alas agrandadas entra en el análisis principal del ancho de flor, porque es biología real; su exclusión pasa a ser un análisis de sensibilidad (F-35). El lote erróneo del calibrador en el ancho de vaina se mantiene excluido del análisis principal, porque es un error de medida documentado (P-23).
### F-33 · Partición de las flores para la segmentación
- **Fecha**: 2026-11-25
- **Decisión**: el conjunto de prueba tiene 25 accesiones elegibles (3 flores en el balanceado y calibrador válido), repartidas por día de fotografía en proporción a la colección y, dentro de cada día, por grupo de color dominante (F-10), con un mínimo de dos accesiones blancas o crema por bloque de normalización del color y una accesión de la variedad de alas agrandadas forzada por bloque. De cada accesión de prueba se anotan a mano 2 flores elegidas al azar, en la primera foto de cada individuo; 10 flores (6 de febrero y 4 de marzo, con al menos una blanca o crema por bloque) las anotan las dos personas. La validación tiene 20 accesiones que no son de prueba, por día y por grupo de color, con un mínimo de dos blancas o crema; el resto es entrenamiento. Semilla 2026 (validación, 2027). Las accesiones de prueba se alternan entre las dos personas anotadoras, ordenadas por bloque y grupo de color.
- **Motivo**: la tarea de los modelos es segmentar la flor, no identificar accesiones; separar por accesión evita evaluarlos sobre flores de accesiones vistas en el entrenamiento, que comparten color, forma, tamaño y sesión de fotografía (F-27). La estratificación asegura los casos difíciles (flores blancas, alas agrandadas) en prueba y en validación.
- **Evidencia**: `results/tables/articulo/1.0-jep-particion-accesion/particion_accesiones.csv` y `flores_prueba.csv`; notebook `1.0-jep-particion-accesion`, celdas 1.0-C01 a 1.0-C04 (1.0-C04 comprueba que la partición se reproduce desde el código).
- **Aplica**: F-27, F-30, F-32.
- **Estado**: vigente.
- **Precisión (2026-11-25)**: la referencia de las flores de prueba es asistida (F-36), no trazada desde cero. Las accesiones de validación ajustan la U-Net y las de validación y entrenamiento forman la validación cruzada (F-37).
### F-34 · Emparejamiento de cada foto con su medida manual
- **Fecha**: 2026-11-25
- **Decisión**: cada foto se empareja con su medida manual por accesión y orden de captura, sin usar los valores medidos. En flor, el orden de la primera toma de cada individuo (F-03) corresponde a las REP 1 a 3; en vaina y hoja, el orden de captura, que coincide con la REP de la etiqueta en todas las fotos. El criterio y la confianza de cada par están en `results/tables/articulo/0.4-jep-correspondencia-repeticiones/emparejamiento_fotos.csv`. Quedan sin par las tomas sin individuo, los individuos decididos con el calibrador (F-30), las accesiones con distinto número de individuos que de REP manuales y la fila REP5 sin foto propia (F-28). La validación imagen-calibrador se analiza individuo a individuo con todos los pares, sin exclusiones a priori, y por medias de accesión como complemento. Las diferencias grandes se describen con la regla de F-35.
- **Motivo**: según el protocolo de campo, foto y medida se tomaron en la misma sesión (flor: primero la foto; vaina y hoja: primero la medida).
- **Limitación en vaina y hoja**: los órganos de una accesión difieren tanto como las accesiones entre sí y cada método capta esas diferencias, pero la correlación imagen-calibrador del par dentro de las accesiones es baja; ni el parecido entre órganos ni la resolución del calibrador la explican, y su causa no está determinada. El error individuo a individuo de vaina y hoja incluye una parte que no se debe a la medida; el emparejamiento por similitud (`pares_protocolo_similitud.csv`) da su cota inferior. Las comparaciones entre métodos no se ven afectadas. En flor, la correlación del par supera a la que hay entre dimensiones dentro de cada método.
- **Evidencia**: notebook `0.4-jep-correspondencia-repeticiones`, celdas 0.4-C01 a 0.4-C11.
- **Sustituye a**: F-13.
- **Estado**: vigente.

- **Precisión (2026-11-27)**: la correspondencia foto → flor → repetición se revisó (precisión de F-03): cada flor recibe la repetición por el orden de su primera foto. Tipos: "protocolo" (3 flores; 358 pares con medida en 120 accesiones), "supuesto_confirmatorio" (menos flores que repeticiones; flor k = REP k como supuesto; 5 flores en CIAT18447, CIAT21698 y CIAT32195), "sin_par" (CIAT32169, 4 flores) y "excluida_instrumento" (F-30). La revisión corrigió dos emparejamientos erróneos (CIAT18447, CIAT772) y recuperó pares en CIAT768 y CIAT32191 (``correspondencia_revisada.csv``).
### F-35 · Descripción de las diferencias grandes entre imagen y calibrador
- **Fecha**: 2026-11-25, fijada antes de calcular la validación de los métodos.
- **Decisión**: ningún par se excluye a priori, salvo errores de medida documentados (lote erróneo del calibrador, F-32). Para cada método, órgano y rasgo, cada par se clasifica por d = imagen - calibrador: dentro de los límites de acuerdo (|d - sesgo| <= 1,96 DE), fuera de ellos, o extremo con un criterio robusto (|d - mediana| > 3,5 x 1,4826 x MAD); también en porcentaje de la media del par. Se reporta, por categoría, cuántos pares hay frente al 5 % esperado y su reparto por día, accesión, grupo de color, confianza del emparejamiento y causas conocidas, y cuántas accesiones reúnen la mitad de los extremos. Todos los pares extremos se revisan con su foto y su máscara y se clasifican en: error de máscara, diferencia de definición, posible error del calibrador, posible error de emparejamiento o sin causa aparente. Las métricas principales usan todos los pares; al lado se dan, como sensibilidad, sin cada grupo de causa conocida (por ejemplo, sin la variedad de alas agrandadas), y métricas robustas (mediana del error absoluto, límites por percentiles 2,5 y 97,5).
- **Motivo**: describir las diferencias grandes en lugar de excluirlas evita elegir los datos por su resultado.
- **Modifica**: F-32.
- **Estado**: vigente.

- **Aplicación en 3.1 (2026-11-27)**: con los descriptores de F-46 versión 2, fuera de los límites de acuerdo del 5,3 al 5,9 % de los pares. Extremos del clásico: largo 6 (4 posibles errores del calibrador: tres largos de 78 a 81 mm del 26 de febrero y uno de 37 mm; 1 posible error de emparejamiento; 1 sin causa aparente); ancho 16 (10 de postura o definición, la variedad de alas agrandadas con las alas extendidas; 4 posibles errores de emparejamiento; 2 sin causa aparente). Causas asignadas con reglas fijas (3.1-C18); ningún par se excluye del análisis principal; las métricas sin cada grupo de causa están en `sensibilidades.csv` y la clasificación de cada par en `diferencias_grandes.csv`.
### F-36 · Referencia asistida de máscaras
- **Fecha**: 2026-11-25
- **Decisión**: la referencia de las 50 flores de prueba (F-33) se traza en Roboflow con Smart Select y corrección manual, en dos sesiones separadas: contorno de la flor y partes (F-41). Quedan prohibidos Label Assist, Auto Label y cualquier propuesta de modelos entrenados. Las 10 flores de doble anotación las corrige también la segunda persona, para medir la reproducibilidad de la referencia asistida. Se registra el tiempo por flor y por sesión (F-39). Guía: `docs/guia_anotacion_flores.md`, versión 2.
- **Consecuencias declaradas**: a nivel de máscara se mide acuerdo con la referencia asistida, no exactitud; SAM queda favorecido por ser de la misma familia que Smart Select; la reproducibilidad entre personas sale optimista porque ambas parten de la misma propuesta; una de las personas es autora del método clásico. La exactitud se mide a nivel de descriptor, frente al calibrador, que es independiente de toda segmentación.
- **Precisa**: F-33.
- **Estado**: vigente.

- **Precisión (2026-11-25, guía v2.1)**: en el contorno se permiten varios polígonos `flower` por imagen (piezas de la misma flor), que se unen al procesar (1.2). Antes de anotar todo, cada persona exporta dos imágenes como prueba piloto.
- **Precisión (2026-11-27)**: la referencia de cada flor es la máscara de la persona con rol `principal` en el manifiesto (F-33); la del rol `segundo` de las 10 flores dobles solo mide el acuerdo entre personas. En el contorno se unen todos los polígonos de la imagen, sea cual sea su clase. Roboflow renombra las imágenes idénticas de un mismo espacio de trabajo: las flores dobles se identifican por la foto del manifiesto, no por el nombre del archivo exportado (notebook 1.2, celdas 1.2-C02b y 1.2-C03).
### F-37 · Partición híbrida, validación cruzada y búsqueda de hiperparámetros
- **Fecha**: 2026-11-25
- **Decisión**: las 25 accesiones de prueba de F-33 no se usan para entrenar ni para ajustar ningún método de contorno, y se predicen con los modelos finales. Las 101 accesiones restantes forman una validación cruzada de 5 pliegues agrupada por accesión y estratificada por día de fotografía y grupo de color. El Random Forest busca sus hiperparámetros por validación cruzada anidada y agrupada dentro de cada pliegue externo. La U-Net ajusta sus hiperparámetros con una rejilla corta sobre las 20 accesiones de validación de F-33, declarada como búsqueda limitada por el costo en CPU, y después se entrena en los 5 pliegues con esos valores. Toda transformación aprendida (escalado, normalización) se ajusta solo con datos de entrenamiento. Las predicciones fuera de pliegue dan descriptores sin fuga para las 101 accesiones, y los modelos finales, entrenados con las 101, los dan para las 25 de prueba. Los intervalos de confianza remuestrean accesiones, y las métricas se reportan también por día y bloque de normalización del color (F-27). Excepción declarada: el clasificador de partes (F-41).
- **Motivo**: una prueba separada desde el principio, búsqueda de hiperparámetros sin fuga y descriptores de toda la colección para la validación frente al calibrador.
- **Precisa**: F-27, F-33.
- **Estado**: vigente.

- **Precisión (2026-11-26)**: en el Random Forest, la búsqueda anidada usa una submuestra equilibrada de 500 píxeles por foto (de la muestra de 2000) y 10 combinaciones aleatorias; la combinación elegida se reentrena con los 2000 píxeles por foto. La rejilla se limitó a hojas de al menos 10 píxeles por la memoria del equipo, y el óptimo quedó en ese extremo. Los pliegues de `results/tables/articulo/2.1-jep-random-forest-pixel/pliegues_accesiones.csv` los usan todos los métodos entrenados.
- **Precisión (2026-11-28)**: la U-Net se ajustó con una rejilla de dos tasas de aprendizaje (0,001 y 0,0003) y hasta 8 épocas, evaluadas en las épocas 4, 6 y 8 frente a las máscaras del clásico de 40 fotos de las 20 accesiones de validación; se eligió 0,001 y 8 épocas, en el extremo de la rejilla, por el costo en CPU. Las mismas 20 accesiones forman parte de los pliegues, por lo que sus predicciones fuera de pliegue tienen un pequeño sesgo optimista; las de prueba no. Una sola ejecución por modelo (notebook 2.2, celda 2.2-C03).
### F-38 · Métodos de segmentación de flores
- **Fecha**: 2026-11-25
- **Decisión**: se comparan cuatro métodos en las 804 fotos de flor, evaluados en la rejilla de trabajo del método clásico: (1) el pipeline clásico de reglas (`scripts/procesar_flores.py`), como línea base; (2) un Random Forest por píxel con rasgos de color (Lab y HSV) y de textura a varias escalas, como método de aprendizaje automático; (3) una U-Net con codificador MobileNetV2 preentrenado en ImageNet, entrenada en CPU, como método de aprendizaje profundo; (4) SAM ViT-B sin entrenar, como modelo fundacional, con una indicación tomada del método clásico: su recuadro ampliado con un margen fijo y un punto positivo en el centroide de su máscara. El Random Forest y la U-Net se entrenan con las máscaras clásicas filtradas por avisos de calidad, de las accesiones de entrenamiento de cada pliegue.
- **Motivo**: cubrir reglas, aprendizaje automático, aprendizaje profundo y un modelo fundacional con métodos viables en CPU; la rúbrica del curso pide al menos dos métodos vistos en clase (Random Forest y MobileNet).
- **Limitación declarada**: los métodos entrenados aprenden imitando al clásico; si lo superan frente a la referencia o frente al calibrador, generalizan mejor que su maestro.
- **Estado**: vigente.

- **Precisión (2026-11-26)**: las máscaras del clásico para la comparación son las regeneradas desde la caché (`data/interim/mascaras_metodos/clasico/`, notebook 2.0, celda 2.0-C06). Reproducen las máscaras vigentes salvo en las flores refinadas con GrabCut, cuya inicialización aleatoria produce diferencias por debajo del 1 % del área entre ejecuciones (2.0-C07). En ejecuciones nuevas se fija la semilla de OpenCV antes de GrabCut.
- **Precisión (2026-11-27)**: indicación de SAM fijada antes de comparar con la referencia: recuadro de la máscara clásica ampliado 25 px por lado (unos 3 mm), punto positivo en su centroide (o en el punto más interior de la máscara si el centroide cae fuera; no ocurrió en ninguna foto) y, de las tres candidatas, la de mayor puntuación (notebook 2.3, celdas 2.3-C02 y 2.3-C03).
### F-39 · Costo de cada método
- **Fecha**: 2026-11-25
- **Decisión**: forman parte de la comparación el tiempo de anotación asistida por flor (contorno y partes por separado), el tiempo de entrenamiento y el tiempo de inferencia por imagen de cada método, medidos en el mismo equipo y en CPU.
- **Estado**: vigente.

- **Precisión (2026-11-26)**: por ahora, los tiempos de inferencia de cada método son los de su ejecución completa sobre las 804 fotos, con el equipo en uso, y la decodificación del RAW se reporta aparte como costo común (`tiempos_decodificacion.csv`). Si las diferencias entre métodos parecen depender de las condiciones de medida, se repiten en un subconjunto fijo con el equipo en reposo.
- **Precisión (2026-11-27)**: el clásico, el Random Forest y SAM se ejecutan en CPU. La U-Net se entrena en la GPU (NVIDIA MX550, P-13), y su inferencia se mide también en CPU para comparar los cuatro métodos en las mismas condiciones; los tiempos en GPU se dan como dato adicional, indicando el equipo.
- **Precisión (2026-11-27, componentes)**: el costo de cada método tiene tres componentes: el desarrollo humano (el clásico de flores, unas 2 jornadas de trabajo efectivo según el autor; cada método aprendido, alrededor de una jornada, apoyada en la infraestructura común de caché, pliegues y máscaras del clásico); las etiquetas o indicaciones de las que depende (el Random Forest y la U-Net aprenden de las máscaras del clásico; SAM usa su recuadro y su centroide); y el cómputo de entrenamiento e inferencia. Las tres componentes se reportan por separado; la referencia asistida es un costo aparte, de evaluación.
### F-40 · Validación del color
- **Fecha**: 2026-11-25
- **Decisión**: (1) sensibilidad del color al método: diferencia ΔE2000 entre el color calibrado (F-09) que da cada método y el del clásico, flor a flor; (2) clasificación del grupo RHS de la flor a partir de su color calibrado, con regresión logística multinomial y Random Forest, validación cruzada agrupada por accesión, exactitud balanceada, F1 macro y matrices de confusión. Las clases son grupos de la carta RHS formados a partir de los códigos manuales, con una tabla de grupos verificada con la carta física; la columna objetivo y la agrupación se fijan tras el inventario de color (notebook 0.5). No se convierte a CIELAB, así que no depende de P-05.
- **Estado**: vigente.

- **Inventario de color (2026-11-28)**: código del estandarte (`Vexillum Color`): 408 flores, 24 códigos, todos número y letra sin prefijo; cinco números reúnen casi todas las flores (93, 95, 155, 96 y 89); 27 de 136 accesiones tienen flores con números distintos, por lo que la comparación será por flor. El color calibrado se reproduce exactamente desde la caché (imagen lineal de 16 bits en RGB) con las funciones del pipeline (0.5-C03). Las clases o familias de color se definen en el plan de 3.2, antes de comparar el color de la imagen con los códigos (`codigos_rhs.csv`, `rhs_por_flor.csv`).
### F-41 · Segmentación por partes de la flor
- **Fecha**: 2026-11-25
- **Decisión**: tres clases, que no se superponen: pétalo pigmentado (tinte púrpura, violeta o azul visible a cualquier intensidad, nervaduras incluidas), zona clara (tejido de pétalo sin tinte visible: mancha central blanca y amarilla y cualquier zona blanca o crema) y partes verdes (cáliz, pedúnculo, brácteas). El borde de la mancha se traza en la mitad del degradado entre el pétalo pigmentado vecino y el centro claro; el amarillo central es zona clara. En las flores blancas o crema todo el pétalo es zona clara, y se reportan aparte. La referencia son las 50 flores de prueba anotadas con Smart Select y corrección, en una sesión distinta de la del contorno. Se comparan las reglas existentes (`frac_pigmentada`, `frac_verde` y color del pétalo) con un Random Forest multiclase por píxel. Excepción declarada a F-37: el Random Forest de partes se evalúa con validación cruzada agrupada por accesión dentro de las 50 flores; un modelo final entrenado con las 50 se aplica al resto de la colección para medir la repetibilidad de las proporciones (F-12). No hay medida manual de las proporciones: su calidad se juzga por el acuerdo con la referencia y por esa repetibilidad. Sin red profunda por partes en la asignatura.
- **Estado**: vigente.

- **Precisión (2026-11-25, guía v2.1)**: en Roboflow solo se dibujan `zona_clara` y `verde`. El pétalo pigmentado se calcula en 1.3 como el contorno de la flor anotado por la misma persona menos esas dos clases, que antes se recortan al contorno. Así no hay solapes y las tres clases cubren la flor por construcción.
- **Precisión (2026-11-27)**: en las flores blancas o crema, las dos personas anotaron como `zona_clara` solo la mancha amarilla central. Se usan cuatro regiones: verde, mancha central (la `zona_clara` anotada), pigmentado y pétalo sin pigmento; las dos últimas son el resto del contorno sin verde ni mancha, que es pigmentado en las flores de color y pétalo sin pigmento en las blancas. La zona clara de F-41 es la mancha más el pétalo sin pigmento. Las 9 flores blancas se eligieron a la vista con su foto, antes de comparar ningún método con la referencia (`results/tables/articulo/1.3-jep-control-partes/flores_blancas.csv`); el tinte local de tres de ellas no se separa. En un solape entre zona clara y verde gana la zona clara. La mancha de las flores de color tiene dos definiciones operativas según la persona (una incluyó las zonas crema junto a la quilla), por lo que sus métricas se reportan también por persona (notebook 1.3, celdas 1.3-C01 a 1.3-C04).
- **Resultado de 2.5 (2026-11-28)**: las reglas `frac_pigmentada` y `frac_verde` no separan la mancha central del cáliz (la mancha amarilla tiene el tono del verde); el Random Forest multiclase con la posición en la flor lo resuelve al nivel de las anotadoras en el pigmentado y la zona clara (F-53). Para las proporciones de partes se usa el Random Forest.
### F-42 · Alcance: producto robusto y producto del curso
- **Fecha**: 2026-11-25
- **Decisión**: se desarrolla primero el producto robusto (artículo para CIAT, `docs/propuesta_articulo.md`) y de él se extrae el proyecto final de la asignatura Sistemas Inteligentes, que se limita a flores y tiene tres objetivos: (1) los cuatro métodos de segmentación (F-38); (2) la validación de los descriptores florales: tamaño flor a flor frente al calibrador, color (F-40) y partes (F-41), y si el acuerdo de la máscara predice el error del descriptor; (3) la estructura de la colección en versión ligera y la preparación del conjunto de datos. Entregables del curso: presentación oral de 20 minutos el 2 de diciembre de 2026 (día de la entrega), repositorio con acceso para la docente, video de máximo 5 minutos con inferencia en vivo, declaración de uso de IA generativa en la presentación y en el README, y artículo opcional IEEE de exactamente 4 páginas en español. El artículo para CIAT, con vainas, hojas y la validación completa, va después.
- **Sustituye a**: F-22.
- **Estado**: vigente.

### F-43 · Estructura del repositorio y muestra de datos
- **Fecha**: 2026-11-25
- **Decisión**: el repositorio sigue la estructura que pide la rúbrica: `README.md` completo en la raíz (descripción, instalación y ejecución, estructura, resultados, enlace al video, declaración de uso de IA y un aviso que explica las dos series de notebooks); `/data` con una muestra pequeña (recortes, máscaras y medidas de unas pocas accesiones) e instrucciones para obtener los RAW; `/notebooks` (la serie `articulo/` es el flujo reproducible; la serie 01 a 13 se queda en su sitio por F-23 y P-06 queda para después de la entrega); `/src` y `/scripts` con el código; `/docs` con la presentación, el diccionario de datos y las guías; `/paper` para el artículo.
- **Precisa**: F-18: la muestra de `/data` se versiona.
- **Estado**: vigente.

- **Muestra (2026-11-30)**: cinco accesiones, una por clase de la estructura (4.2): color oscuro CIAT32162, color claro CIAT32034, blanca grande CIAT22614, blanca pequeña CIAT19213 y alas agrandadas CIAT32161, con todas las tomas de sus flores (salvo IMG_0465, sin extremo del pedúnculo). Regla fijada antes de verlas: entre las accesiones con referencia manual en la mitad más típica de su clase, la de flores más simétricas (IoU de la silueta estandarizada con su reflejo); en cada flor, la toma más simétrica es la foto principal. Imágenes giradas con el pedúnculo abajo; máscaras y referencias con el mismo giro y recorte. El repositorio es privado, así que la muestra se versiona sin publicarse (F-42). Documentación: ``data/README.md`` y ``docs/diccionario_datos.md`` (5.0).- **Precisión (2026-12-01, sitio web)**: la aplicación de la asignatura es un sitio en FastAPI (`web/servidor.py` y `web/static/`): portada con la flor de CIAT32162 en 3D (modelo botánico de cinco órganos con la silueta, el tamaño y el color medidos, y la curvatura según las floras), mapa de la colección, flujos de Archify en español e inglés (`app/flujos/`, con sus JSON de origen) y medición de una flor con los cuatro métodos y registro en vivo (reutiliza `app/motor.py`). Interfaz en español con botón para inglés. Los HTML, CSS y JS del sitio y de los flujos son código y se versionan (excepción a F-18, con `git add -f`); `web/cache/` no se versiona. La aplicación de Streamlit (`app/Inicio.py` y `app/pages/`) queda como versión anterior. Los archivos se instalan desde Descargas con `scripts/instalar_app.py`, que archiva cada versión sustituida (F-20).

### F-44 · Diseño y plan de análisis de la evaluación de las máscaras
- **Fecha**: 2026-11-27, fijado antes de calcular ninguna métrica frente a la referencia.
- **Decisión**: (1) **Diseño**: comparación de métodos con medidas repetidas; cada flor recibe los cuatro métodos (bloques completos, con la flor como bloque), dentro de una estructura jerárquica accesión → flor; la unidad de análisis es la accesión. (2) **Muestra**: las 50 flores de prueba de 25 accesiones (F-33); no se amplía. (3) **Variable principal**: IoU frente a la referencia asistida (F-36); secundarias: Dice, HD95 en mm y error de área relativo con signo. (4) **Estimación**: media y mediana por método con intervalos del 95 % por remuestreo agrupado de accesiones (2000 réplicas, semilla 2026). (5) **Comparaciones**: diferencias pareadas entre los 6 pares de métodos con su intervalo por remuestreo agrupado; prueba de Friedman y pruebas de Wilcoxon pareadas sobre las medias de cada accesión, con corrección de Holm; se reporta la diferencia mínima detectable con la variabilidad observada. (6) **Techo**: acuerdo entre las dos anotadoras en las 10 flores dobles, descriptivo. (7) **Estratificación exploratoria**: grupo de color de la foto, bloque de normalización del color y persona de la referencia (F-27). (8) La inferencia principal sobre la exactitud se hace a nivel de descriptor, frente al calibrador (3.1, F-34), con unas 345 flores emparejadas.
- **Motivo**: con 25 accesiones, la diferencia mínima detectable en IoU es del orden de la diferencia entre las dos anotadoras; ampliar la referencia exigía unas 2 a 4 horas de anotación a cuatro días de la entrega, y el nivel de descriptor ya tiene una muestra grande e independiente de toda segmentación. Fijar la variable principal y el análisis antes de ver los resultados evita elegirlos por su resultado.
- **Limitación declarada**: SAM está favorecido frente a la referencia por ser de la misma familia que Smart Select (F-36).
- **Estado**: vigente.
- **Precisión (2026-11-27)**: se añadió, después de ver los resultados y como análisis exploratorio, una sensibilidad con tolerancia de borde (IoU fuera de una franja de 1 a 3 px alrededor del borde de la referencia y F1 de borde), para separar la convención del borde (sesgo de F-36) de los errores reales. Con 2 px la ventaja de SAM se reduce a menos de 0,001 de IoU y con 3 px los cuatro métodos coinciden (notebook 2.4, celda 2.4-C02c; `tolerancia_borde.csv`).

### F-45 · Plan de análisis de la validación del tamaño frente al calibrador
- **Fecha**: 2026-11-27, fijado antes de comparar ningún método con el calibrador.
- **Decisión**: (1) **Unidad**: la flor, emparejada con su repetición del calibrador según la correspondencia revisada (``results/tables/articulo/3.0-jep-descriptores-metodo/correspondencia_revisada.csv``); análisis principal con las flores de emparejamiento "protocolo" que tienen medida (358 de 120 accesiones). (2) **Valor de imagen**: la primera foto de cada flor; la media de sus fotos, como sensibilidad. (3) **Métricas** por método y descriptor (largo y ancho de la flor): sesgo, límites de acuerdo de Bland-Altman, concordancia de Lin, correlación, MAE, RMSE y MAE sin sesgo, con intervalos del 95 % por remuestreo de accesiones (2000 réplicas, semilla 2026). (4) **Comparación entre métodos**: variable principal, el error absoluto |imagen − calibrador|; secundaria, la diferencia de sesgo; diferencias pareadas por flor con intervalo por remuestreo de accesiones; Friedman y Wilcoxon pareado con Holm sobre las medias por accesión. (5) La convención del borde (F-44) se juzga sobre todo con el ancho, porque el largo del calibrador incluye el pedúnculo (P-01). (6) Diferencias grandes con la regla de F-35. (7) **Sensibilidades**: media de las fotos; con las 5 flores de emparejamiento supuesto; sin la variedad de alas agrandadas; sin las 20 accesiones de validación de la U-Net; por día, bloque de normalización y grupo de color.
- **Motivo**: el calibrador es independiente de toda segmentación; es la inferencia principal sobre la exactitud (F-44).
- **Precisa**: F-34, F-35.
- **Estado**: vigente.

### F-46 · Definición del largo y del ancho de la flor en la imagen
- **Fecha**: 2026-11-27.
- **Decisión**: (1) **Largo**: extensión de la máscara a lo largo del eje anatómico, que va del extremo del pedúnculo al centroide de la flor; el extremo del pedúnculo es el punto del contorno, alejado del centroide, desde el que un tramo de 1 a 6 mm hacia el centroide queda dentro de la flor y es el más estrecho. (2) **Ancho**: cuerda continua más larga perpendicular al eje en la mitad distal (del 50 % al 98 % del eje), es decir, la parte más ancha del estandarte, como el calibrador (P-01). (3) **Sensibilidades**: rectángulo de área mínima (la definición anterior de ``geometria()``, con la que se calcularon ``VA-*``), diámetro de Feret máximo y extensión total perpendicular al eje. (4) Las mismas definiciones para los cuatro métodos de segmentación. (5) **Control de calidad**: eje dudoso si su ángulo con el eje de Feret supera 30 grados o si el pedúnculo detectado no es estrecho; esas flores se revisan en el análisis de diferencias grandes (F-35).
- **Motivo**: el rectángulo de área mínima se orienta en diagonal en la mayoría de las flores, de modo que su lado largo no es el largo de la flor y lo subestima en 2 a 5 mm; el calibrador mide el largo a lo largo de la flor y el ancho en la parte más ancha del estandarte. Las definiciones se eligen por el protocolo del calibrador y se comprobaron a la vista en 24 flores (notebook 3.1, celdas 3.1-C02a y 3.1-C02b); el extremo del pedúnculo se detectó bien en 22, y las 2 restantes son flores de lado con las alas extendidas.
- **Limitación**: no corrige diferencias de postura (flores de lado o retorcidas) ni de estado de la flor al medirla (P-24).
- **Precisa**: F-45.
- **Estado**: vigente.
- **Fuente (2026-11-27)**: las definiciones reproducen el protocolo de la caracterización manual publicado en el borrador del artículo anterior (Cuadro 1): largo de la flor desde el pedúnculo hasta la punta del estandarte; ancho, en la sección más ancha del estandarte. El cuadro indica cm, pero el archivo manual está en mm.
- **Resultado (2026-11-27)**: aplicada a las 804 fotos con los cuatro métodos (`descriptores_f46_por_toma.csv` y `descriptores_f46_por_flor.csv`; 3.1-C03 y C04). El largo sobre el eje es 3,0 mm mayor que el rectángulo (mediana), igual en los cuatro métodos; frente al calibrador, el sesgo del largo pasa de unos -8 a unos -5 mm y la concordancia de Lin de 0,30 a 0,48, sin cambiar el error aleatorio; el ancho del estandarte mejora ligeramente a la extensión total (3.1-C05). Sobre las máscaras de referencia trazadas a mano, el largo y el ancho coinciden con los métodos (diferencias medianas de -0,01 a +0,38 mm; 3.1-C06). Ejes dudosos: 29 fotos, 12 en los cuatro métodos. El Feret queda 0,4 mm más cerca del calibrador en el largo; no se adopta porque F-46 se eligió por el protocolo.

- **Detección del pedúnculo (2026-11-27)**: la regla del tramo recto hacia el centroide (v1) fallaba en flores de lado, donde elegía la punta de un ala. Se sustituye por la v3: extremos del esqueleto de la máscara; se elige la rama verde (a* < -2) o, si no hay, parda o verde amarillenta (b* > 8 y L* < 80), estrecha (< 6 mm) y más alejada del centroide; si no hay ninguna, la v1. Se revisaron a la vista las 99 fotos con señales de riesgo (largo v1-v3 > 2 mm, recurso a v1, tomas de una flor que difieren > 2 mm o eje a > 30 grados del Feret), con propuesta de IA revisada por el autor: 52 con los dos candidatos en el mismo pedúnculo, 37 con la v3, 6 con la v1, 3 copiadas de otra toma de la misma flor sin moverse (IoU > 0,95) y 1 sin extremo (IMG_0465; su flor usa la siguiente toma). El extremo es común a los cuatro métodos: en cada máscara, el punto del contorno más cercano. La primera versión de `pedunculo_extremo.csv` conservaba el extremo automático en IMG_0465 (`DataFrame.update` ignora NaN) y se archivó junto con sus descriptores. Con la versión 2: concordancia de Lin del largo 0,50 y r 0,72; el eje iguala al Feret en concordancia y lo supera en error aleatorio (3.1-C12 a C17; `pedunculo_revision_99.csv`, `pedunculo_extremo.csv`, `descriptores_f46v2_*`).
- **Cálculo del ancho (2026-11-28)**: la cuerda del estandarte se calcula por intersección de cada línea con el contorno, con interpolación lineal (subpíxel), en lugar de contar píxeles, cuya resolución (0,13 mm, el 0,38 % del ancho) no superaba la prueba de invariancia de F-47 (3.4-C03b). El nuevo ancho mide un píxel menos (mediana -0,15 mm), porque el contorno pasa por el centro de los píxeles del borde, la misma convención que el largo. La validación del ancho no cambia (MAE calibrado 2,77 frente a 2,76 mm); las tablas de 3.1 conservan el cálculo anterior y `results/tables/articulo/3.4-jep-robustez-rasgos/rasgos_flor_por_flor.csv` usa el nuevo.
### F-47 · Criterio de robustez y comparabilidad de los rasgos de flor
- **Fecha**: 2026-11-27, fijado antes de calcular.
- **Decisión**: cada rasgo de flor (largo y ancho de F-46, área, perímetro, razón largo/ancho, solidez, circularidad, amplitudes de Fourier de F-31 y color calibrado) se somete a cinco pruebas: (1) **estabilidad técnica**: ICC entre tomas de la misma flor; (2) **acuerdo entre métodos**: concordancia de Lin de cada método con el clásico y DE entre métodos frente a la DE entre flores; (3) **invariancia a la posición**: el rasgo recalculado con la máscara girada 90 grados y volteada difiere menos del 0,1 % de su valor, en 50 flores; (4) **repetibilidad biológica**: los tres niveles de F-12 entre flores de una accesión, con el calibrador como referencia en largo y ancho; (5) **validez**: frente al calibrador en largo y ancho (F-45, F-46, F-48) y sensibilidad a la postura (sin ejes dudosos). **Robusto**: ICC técnico ≥ 0,90, Lin entre métodos ≥ 0,90, invariante y F-12 robusto o con cautela. **Con cautela**: cumple las tres primeras y F-12 exploratorio. **No robusto**: falla la estabilidad técnica, el acuerdo entre métodos o la invariancia; no entra en el objetivo 3.
- **Motivo**: que los rasgos del artículo sean estables, comparables entre métodos de segmentación y entre fotos, con su evidencia explícita.
- **Precisa**: F-12, F-31, F-46.
- **Estado**: vigente.

- **Precisión y resultado (2026-11-28)**: la invariancia se juzga con el percentil 95 del cambio relativo (fijado antes de ver el resultado). La implementación de Fourier reproduce exactamente F-31. Clasificación principal: 7 robustos (largo, ancho, razón largo/ancho, área, perímetro, área de la envolvente y |d1|) y 11 no robustos (solidez, circularidad y amplitudes de Fourier 2 a 10), estables entre tomas (ICC técnico >= 0,91) pero dependientes del método de segmentación (Lin de 0,62 a 0,83). Sensibilidad posterior a ver los resultados (3.4-C03c y C03d), con control de calidad de la máscara (IoU con el consenso de 3 de 4 métodos >= 0,97; 7 de 375 flores fallan): la solidez pasa a robusta (Lin 0,99); la circularidad (0,81) y las amplitudes de Fourier (0,62 a 0,89) siguen sin pasar, porque dependen del trazado del borde de cada método y de defectos finos que el IoU no detecta; el perímetro pasa (0,945) pero difiere > 5 % entre métodos en el 14 % de las flores. Repetibilidad biológica (F-12): largo 0,77 con la imagen frente a 0,63 con el calibrador; ancho 0,80 frente a 0,77. El objetivo 3 usa los rasgos robustos (con la solidez condicionada al control de calidad); el color se añade tras 3.2 (`robustez_rasgos.csv`, `control_calidad_mascaras.csv`; notebook 3.4).
- **Rasgos de color (2026-11-28)**: los 14 rasgos de color (pétalo y flor: L*, a*, b*, croma, tono; DE y rango intercuartílico de L* y del croma; fracciones pigmentada y verde) son robustos: estabilidad entre tomas y acuerdo entre métodos de 0,99 a 1,00; repetibilidad entre flores (F-12) de 0,85 a 0,94, salvo la DE del croma (0,66, con cautela); invariancia por construcción (estadísticos del conjunto de píxeles; erosión con núcleo cuadrado) (`robustez_color.csv`; 3.2-C02).
### F-48 · Calibración imagen → calibrador y dos resultados principales
- **Fecha**: 2026-11-27. **Decidida después de ver los resultados de la validación** (notebook 3.1, celdas 3.1-C05, C07 y C08), y declarada así.
- **Decisión**: modifica los puntos 3 y 4 de F-45. La validación frente al calibrador tiene dos resultados principales: (a) **sin calibrar**: sesgo y límites de acuerdo, que describen la diferencia sistemática entre imagen y calibrador; (b) **calibrado fuera de pliegue**: MAE, concordancia de Lin y correlación con el calibrador, que responden si la imagen reproduce la caracterización manual (objetivo general), y comparación entre métodos por el error absoluto calibrado; el error sin calibrar queda como sensibilidad de la comparación. **Calibración**: por método y descriptor, factor = mediana de calibrador/imagen, estimado con 4 de 5 grupos de accesiones (``GroupKFold(5)`` agrupado por accesión) y aplicado al quinto, de modo que cada flor recibe un factor estimado sin su accesión. Se usa la razón, con un parámetro y un significado físico (diferencia de definición proporcional), en lugar de la recta, que da el mismo error (3.1-C07). Para datos nuevos, el factor es la mediana en las 358 flores.
- **Motivo**: (1) el objetivo general pregunta si la imagen reproduce la caracterización manual; (2) con un sesgo común, la comparación entre métodos sin calibrar favorece al método que mide en la dirección del sesgo (3.1-C02).
- **Resultado**: en el clásico, el MAE del largo pasa de 5,72 a 3,40 mm y el del ancho de 3,04 a 2,79 mm; los límites de acuerdo no cambian (±9,2 y ±8,2 mm) (3.1-C08).
- **Limitaciones**: la calibración traduce la imagen a la escala del protocolo manual, no reduce el error aleatorio ni explica la causa del desfase (P-24); solo es válida para este protocolo y este calibrador.
- **Modifica**: F-45.
- **Estado**: vigente.

- **Resultado con la versión 2 (2026-11-27)**: MAE calibrado de 3,32 a 3,37 mm en el largo y de 2,76 mm en el ancho en los cuatro métodos; con un 95 % de confianza, las diferencias entre métodos son menores de 0,09 mm en el largo y de 0,03 mm en el ancho (Friedman p = 0,025 y 0,089; ninguna diferencia con Wilcoxon y Holm). Factores finales: largo x1,088 a x1,095; ancho x0,967 a x0,975 (`validacion_calibrada.csv`, `comparacion_metodos.csv`).

### F-49 · Plan de análisis: ¿el acuerdo de la máscara predice el error del descriptor?
- **Fecha**: 2026-11-28, fijado antes de calcular.
- **Decisión**: con el largo y el ancho de F-46 (``rasgos_flor_por_flor.csv`` de 3.4, primera foto) y su error absoluto calibrado fuera de pliegue frente al calibrador (F-48): (1) en las 50 flores de prueba, relación de Spearman entre el acuerdo de la máscara con la referencia (IoU y HD95, 2.4) y el error, por método y con los cuatro juntos; (2) en las 358 flores del análisis principal, lo mismo con el IoU de cada máscara con el consenso de 3 de 4 métodos (3.4); (3) dentro de cada flor, relación entre las diferencias de calidad de máscara y de error entre métodos (valores centrados en la media de la flor), que elimina la variación entre flores y el error común del calibrador; (4) relación entre la calidad de la máscara y la diferencia entre el método y la mediana de los cuatro, que no depende del calibrador. Intervalos del 95 % por remuestreo de accesiones (2000 réplicas, semilla 2026).
- **Resultado esperado, escrito antes de calcular**: relación clara en (4) y débil o nula en (1) a (3), porque el error frente al calibrador lo domina la medida manual (3.1).
- **Motivo**: es la última pregunta del objetivo 2 (``propuesta_articulo.md``).
- **Estado**: vigente.

- **Resultado (2026-11-28)**: se cumple lo previsto. Entre métodos (4), la calidad de la máscara explica la diferencia con la mediana de los métodos (Spearman -0,48 en el largo y -0,58 en el ancho). Frente al calibrador no predice el error calibrado: colección -0,05 y 0,01 (IC con el cero); dentro de cada flor -0,02 y 0,01; con la referencia, largo -0,07. En el ancho con la referencia, relación positiva inesperada (+0,24, IC 0,04 a 0,41), no confirmada con el HD95 y entre 40 pruebas; la relación se mantiene dentro de las flores púrpura (+0,26, IC 0,01 a 0,45) y no la explica el color (las púrpura tienen el menor error calibrado del ancho, 1,84 mm); queda como hallazgo aislado, probablemente por azar. Para medir tamaño basta una máscara que pase un control de calidad básico (`relaciones_mascara_descriptor.csv`; notebook 3.3).

- **Precisión del análisis (4) (2026-11-28)**: por método (3.3-C03), la correlación conjunta (-0,48 y -0,58) estaba inflada por la convención de borde de SAM, que se aparta sistemáticamente del consenso (IoU mediano 0,987 frente a 0,997; diferencia con la mediana de 0,20 a 0,25 mm frente a 0,01 a 0,07). Dentro de cada método, Spearman de -0,15 a -0,30 en el clásico, el Random Forest y la U-Net (IC sin el cero), y -0,04 y -0,13 en SAM; sin SAM, -0,20 en los dos descriptores. Las diferencias entre métodos vienen sobre todo de la convención de borde y, en menor medida, de los defectos de máscara.
### F-50 · Estructura de la colección: rasgos a mano frente a un encoder
- **Fecha**: 2026-11-28, fijado antes de calcular.
- **Decisión**: el objetivo 3 compara la estructura de la colección obtenida con rasgos interpretables y con las características de un encoder de imágenes. (1) **Imágenes para el encoder**: cada flor (primera foto válida) con el fondo eliminado mediante la máscara de consenso de 3 de 4 métodos (3.4), girada según su eje anatómico (extremo del pedúnculo abajo, F-46) y sobre un lienzo de tamaño fijo en milímetros, para conservar el tamaño real. (2) **Encoder**: red preentrenada en ImageNet (MobileNetV2 o ResNet), sin entrenar, en CPU; características del último bloque con promedio global, reducidas por PCA. Un autoencoder entrenado es opcional, si hay tiempo. (3) **Rasgos a mano**: los robustos de F-47 (con la solidez condicionada al control de calidad) y el color si 3.2 lo valida. (4) **Unidad**: la accesión (media de sus flores). (5) **Agrupamiento**: k-means con k elegido por la silueta máxima entre 2 y 8; Ward como comprobación. (6) **Comparaciones**: acuerdo entre agrupamientos (índice de Rand ajustado); asociación con los factores de F-25 (grupo de color, región, estado biológico) y, como control del sesgo de sesión, con el día y el bloque de fotografía; coherencia de las flores de una accesión frente a permutaciones. (7) La estructura se repite sin descriptores de color (condición de F-25). (8) Sin datos genéticos (F-24).
- **Motivo**: comparar la estructura revelada por rasgos morfológicos interpretables y por representaciones aprendidas, controlando que el encoder no agrupe por la sesión de fotografía (cada accesión se fotografió en un solo día, P-04).
- **Modifica**: el alcance de ``propuesta_articulo.md``, que dejaba fuera el autoencoder del notebook 13.
- **Estado**: vigente.

- **Bloque de color (2026-11-28, antes de calcular 4.0)**: el color de los rasgos a mano es el color del pétalo (L*, a*, b*) y las cuatro proporciones de la paleta de F-52, transformadas con la razón logarítmica centrada; las fracciones pigmentada y verde quedan fuera por redundantes con la paleta (Spearman 0,95 y 0,88) y, la verde, por su posible confusión con el pétalo crema.
- **Implementación del encoder (2026-11-28, antes de ejecutar)**: `scripts/extraer_encoder.py`, sobre las 804 fotos. Imágenes: color calibrado (F-09) dentro de la máscara de consenso de 3 de 4 métodos, fondo gris neutro (128), flor girada con el extremo del pedúnculo hacia abajo (`pedunculo_extremo.csv`; sin giro si no hay extremo) y lienzo de 96 x 96 mm a 224 píxeles. Encoders preentrenados en ImageNet (torchvision): ResNet-50 (2048 características del promedio global) y MobileNetV2 (1280). Autoencoder convolucional (4 bloques, código de 64), imágenes de 128 píxeles, MSE, Adam 0,001, lote 32, 80 épocas, volteo horizontal, semilla 2026, un 10 % de las accesiones para vigilar el sobreajuste y el mejor modelo según su pérdida. Salidas en `data/interim/encoder/` (no versionadas).
- **Rasgos a mano y redundancia (2026-11-28, antes de agrupar)**: candidatos: tamaño y forma robustos de F-47 (largo, ancho, razón largo/ancho, área, perímetro, área de la envolvente, |d1| y solidez con control de calidad), color del pétalo (L*, a*, b*), las cuatro proporciones de la paleta (F-52) y las proporciones de partes del Random Forest (F-53); por accesión, media de sus flores (primera foto, método clásico para la forma). Regla de redundancia, como F-14: los rasgos con |Spearman| > 0,8 entre medias de accesión forman un grupo y se queda el más repetible (F-12). Las proporciones (paleta y partes) se transforman con la razón logarítmica centrada; el resto se estandariza. Encoders: PCA sobre las características estandarizadas de la primera foto de cada flor, media por accesión, hasta el 90 % de la varianza con un máximo de 20 componentes; estabilidad entre tomas de cada componente como comprobación.
- **Rasgos elegidos y factores (2026-11-28, antes de agrupar)**: la regla de redundancia (4.0-C02b) deja 6 de 18 rasgos a mano: perímetro (grupo del tamaño, que por la unión en cadena incluye la razón largo/ancho y |d1|), solidez, zona clara de las partes (grupo de L* y a* del pétalo, blanco crema y violeta oscuro de la paleta, pigmentado y zona clara), b* del pétalo, verde amarillento de la paleta (con el verde de las partes) y violeta claro de la paleta; correlación máxima restante 0,62. Sensibilidad: añadir la razón largo/ancho. Sin color: perímetro y solidez. Encoders: 20 componentes en ResNet-50 (43,5 % de la varianza) y MobileNetV2 (46,1 %), 14 en el autoencoder (90,9 %); estabilidad entre tomas, mediana 0,90, 0,88 y 0,97. Factores: grupo de color F-10 (96, 19 y 11), bloque (74 y 52) y día (6) en 126 accesiones; región (P-19) y elevación solo en 34 con pasaporte, de forma exploratoria; el estado biológico se descarta (33 silvestres y 1 cultivar).
### F-51 · Plan de análisis del color de la flor
- **Fecha**: 2026-11-28, fijado antes de calcular el color con los cuatro métodos. Una exploración previa con el clásico (0.5-C05) mostró que el color de la imagen reproduce el grupo y el orden de la carta RHS; se declara.
- **Decisión**: (1) **Color con los cuatro métodos**: color calibrado de la flor y del pétalo (L*, a*, b*, croma y tono), dispersión del color (DE y rango intercuartílico de L* y del croma) y fracciones pigmentada y verde, en las 804 fotos, con las funciones del pipeline (0.5-C03). (2) **Sensibilidad al método**: ΔE2000 entre el color del pétalo de cada método y el del clásico, por flor (primera foto); referencias prácticas: < 1 imperceptible, 1 a 2 apenas perceptible. (3) **Robustez (F-47)**: estabilidad entre tomas, acuerdo entre métodos y repetibilidad entre flores de los rasgos de color. (4) **Familias de color por accesión**, con el método de la tabla de color de semillas (sin usar sus datos): media y DE del color del pétalo por accesión; k-means con k por la silueta máxima entre 2 y 8; comparadas con la familia de F-10 y con el grupo de la carta del código RHS mayoritario. (5) **Validación frente al código RHS, sin excluir flores**: principal, el análisis ordinal (Spearman del tono, la luminosidad y el croma del pétalo con el número y la letra RHS dentro del violeta azulado, IC por remuestreo de accesiones); secundario, la clasificación blanco frente a color (regresión logística y Random Forest, validación cruzada agrupada por accesión, exactitud balanceada, F1 macro y matriz de confusión); con cada método de segmentación. Flores emparejadas con su repetición como en 3.1 (protocolo y confirmatorias).
- **Motivo**: el código RHS resume con una sola muestra un estandarte con degradado; la imagen mide su distribución de color. Validar el orden y el grupo usa todas las flores, sin agrupar ni excluir códigos poco frecuentes.
- **Precisa**: F-40.
- **Estado**: vigente.

- **Resultado (2026-11-28)**: el color del pétalo no depende del método de segmentación (ΔE2000 frente al clásico, mediana de 0,003 a 0,034, P95 de 0,06 a 0,14, < 1 en el 99,7 al 100 % de las flores). Familias por accesión: k = 2 por la silueta (0,80), blancas (18) y de color (108), idénticas con los cuatro métodos (ARI 1,0); dentro del color (exploratorio, post hoc), estructura moderada (silueta 0,62 con k = 2) y sobre todo un gradiente continuo de luminosidad. Validación ordinal en el violeta azulado (295 flores): L* del pétalo con el número RHS 0,69 (IC 0,58 a 0,77) y con la letra 0,51; tono con el número -0,66; croma con la letra -0,43; idéntica con los cuatro métodos. Blanco frente a color: exactitud balanceada de 0,995 a 0,998 (regresión logística y Random Forest). La variación dentro de cada código RHS es grande (RHS 93: L* de 20 a 34): el código aproxima un color continuo (`results/tables/articulo/3.2-jep-color-rhs/`).
### F-52 · Paleta de color de la flor: vocabulario común y paletas por accesión
- **Fecha**: 2026-11-28, fijado antes de calcular. Inspirada en el método de paletas de la tabla de color de semillas, sin usar sus datos.
- **Decisión**: (1) **Píxeles**: color calibrado (F-09) de cada píxel de la flor con la máscara de consenso de 3 de 4 métodos (F-50), en la primera foto de cada flor; muestra de 4000 píxeles por flor (semilla 2026); en la segunda foto, para la estabilidad entre tomas. (2) **Paleta global (vocabulario común)**: k-means en CIELAB sobre los píxeles de todas las flores, con k por la silueta máxima entre 4 y 10 (submuestra de 20 000 píxeles). (3) **Rasgos**: proporción de los píxeles de cada flor en cada color común; por accesión, la media de sus flores; pasan las pruebas de F-47 (estabilidad entre tomas y repetibilidad entre flores) antes de entrar en 4.0, donde se transforman con la razón logarítmica centrada por ser composicionales. (4) **Paletas propias de cada accesión**, solo para la figura: k-means con k = 4 sobre los píxeles de sus flores.
- **Motivo**: el estandarte tiene un degradado (borde pigmentado, mancha central, cáliz verde) que ni el código RHS ni la mediana del pétalo recogen; un vocabulario común hace las proporciones comparables entre accesiones.
- **Precisa**: F-50, F-51.
- **Estado**: vigente.

- **Resultado (2026-11-28)**: los píxeles calibrados reproducen el color del pétalo (diferencia de L* mediana +0,07). Paleta global con k = 4 (silueta 0,515): C1 blanco crema (L* 74; 19 % de los píxeles), C2 verde amarillento (L* 55, tono 108; 15 %, mezcla cáliz, pedúnculo y mancha amarilla), C3 violeta azulado claro (L* 43; 15 %) y C4 violeta oscuro (L* 27; 51 %). Las cuatro proporciones son robustas (ICC técnico de 0,996 a 1,00; F-12 de 0,78 a 0,92). C4 repite la fracción pigmentada (Spearman 0,95) y C2 se parece a la verde (0,88); C3 es independiente de ambas (0,00) y mide la zona de transición y los pétalos claros. La fracción verde se relaciona con el blanco crema (0,81): en las flores blancas, la regla cuenta parte del pétalo crema como verde (hipótesis para 2.5). Paletas propias por accesión (k = 4) para la figura (`paleta_*.csv`, `paletas_locales_accesion.csv`; 3.2-C06 a C08).

### F-53 · Plan de análisis de las partes de la flor
- **Fecha**: 2026-11-28, fijado antes de calcular.
- **Decisión**: (1) **Clases** (F-41): pigmentado, zona clara (mancha central y pétalo sin pigmento) y verde. (2) **Ámbito**: dentro del contorno de la referencia (principal, sin errores de contorno) y dentro de la máscara de consenso de 3 de 4 métodos (de extremo a extremo). (3) **Reglas existentes** (``color_petalo``): pigmentado si croma >= 10 y tono >= 200; verde si croma >= 15 y tono entre 85 y 170; el resto, zona clara. (4) **Random Forest multiclase por píxel**: color calibrado (L*, a*, b*, croma, tono), el mismo suavizado a varias escalas, y dos rasgos de posición invariantes a la orientación gracias al eje anatómico (F-46): posición a lo largo del eje, del extremo del pedúnculo a la punta del estandarte, y distancia al borde; validación cruzada de 5 pliegues agrupada por accesión dentro de las 50 flores de prueba (excepción declarada a F-37, F-41), con hiperparámetros fijos (200 árboles, 5 píxeles por hoja) por el tiempo; modelo final con las 50 flores aplicado a la colección para la estabilidad entre tomas y la repetibilidad de las proporciones (F-12). (5) **Métricas**: IoU y Dice por clase frente a la referencia y frente al techo entre anotadoras; error de las proporciones de cada parte; matrices de confusión por píxel; comparación pareada reglas frente a Random Forest (Wilcoxon sobre las medias por accesión); flores blancas aparte (F-41) y por persona de la referencia (1.3). (6) **Hipótesis de F-52**: en las flores blancas, la regla del verde cuenta parte del pétalo crema como verde.
- **Resultado esperado, escrito antes de calcular**: el Random Forest mejora a las reglas sobre todo en el verde de las flores blancas y en la zona clara; en el pigmentado de las flores de color, ambos se parecen.
- **Precisa**: F-41.
- **Estado**: vigente.

- **Resultado (2026-11-28)**: se cumple lo esperado. Reglas (50 flores, dentro del contorno de la referencia): pigmentado 0,945, zona clara 0,31 y verde 0,54 de IoU en las flores de color; la regla del verde clasifica como verde el 41 % de la mancha amarilla y, en las blancas, el 18 % del pétalo crema (hipótesis de F-52, confirmada). Random Forest (validación cruzada agrupada por accesión): 0,937, 0,71 y 0,90 en las flores de color, y 0,98 (zona clara) y 0,91 (verde) en las blancas; diferencia con las reglas +0,33 en la zona clara y +0,39 en el verde (Wilcoxon p < 1e-7), y -0,008 en el pigmentado (p 0,04). Techo entre anotadoras (10 flores dobles): 0,935, 0,70 y 0,97: el Random Forest lo alcanza en el pigmentado y la zona clara. De extremo a extremo (máscara de consenso): 0,92, 0,71 y 0,88. La posición a lo largo del eje es el rasgo más importante; los errores se concentran en los límites entre partes. En 12 flores de la colección sin referencia (al azar, semilla 2026), las partes son coherentes a la vista. En la colección (699 fotos), las reglas sobrestiman el verde (0,16 frente a 0,10) y subestiman la zona clara (0,18 frente a 0,28); las proporciones son estables (ICC técnico >= 0,94) y repetibles (F-12 de 0,80 a 0,94); el verde de las reglas es más repetible que el del Random Forest (0,94 frente a 0,80) porque mezcla la mancha y el crema, que varían entre accesiones: la repetibilidad no basta para validar un rasgo (`results/tables/articulo/2.5-jep-partes-flor/`).
- **Exploratorio post hoc (2026-11-28)**: curvas de aprendizaje con los mismos 5 pliegues (2.5-C04e a C04i). Combinada (5, 10, 20 y 38 a 40 flores): pigmentado en su máximo con 5 flores (0,94); zona clara aplanada desde 20 (0,71, en el techo); verde de 0,88 a 0,90, aún subiendo. Solo una anotadora: el modelo aprende la convención de quien anota (con A, zona clara 0,76 frente a A y 0,59 frente a B), pero todos los modelos coinciden más con A (flores dobles: 0,72 a 0,76 frente a 0,65 a 0,69): la convención de A para la mancha es más consistente (P-25). Entrenado solo con las flores de B, el modelo pinta de violeta el borde de las cinco flores blancas trazadas por B (zona clara 0,64 a 0,68), pero no el de las cuatro trazadas por A (0,96 a 0,99); no se debe a la falta de flores blancas (empeora al añadir flores de B) ni a pigmentado en sus referencias (0 % en todas las blancas, 2.5-C04j); tampoco a un contorno más amplio (los de B son algo más ajustados: 0,986 frente a 0,992 del área de consenso, 2.5-C04k); causa no determinada (P-25). El modelo final, con las dos anotadoras, no lo hace. Figuras: `partes_curva_aprendizaje.png` y `partes_aprendizaje_anotadoras_v2.gif`.

### F-54 · Objetivo 3: tres familias de descriptores, tipos florales o variación continua
- **Fecha**: 2026-11-28, antes de calcular. El conjunto manual estaba en el objetivo 3 de la propuesta y faltaba en 4.0; la comparación de familias y métodos se decide después de ver los primeros agrupamientos de 4.0-C03, y se declara así. Revisado antes de registrarse con seis correcciones (resultado nulo, día, RHS, unidad, color y alcance) y sin referencias a la genética.
- **Objetivo 3 (redacción)**: describir la estructura fenotípica de la colección a partir de tres familias de descriptores (manuales, del calibrador y la carta RHS; de imagen interpretables; y características aprendidas por redes profundas), por separado y combinadas; determinar si definen tipos florales estables, coherentes e independientes de las condiciones de captura, o una variación continua; y preparar el conjunto de imágenes, máscaras y medidas de referencia.
- **Decisión (asignatura)**: (1) Familias: manual (M), imagen interpretable (I; los 6 de F-50) y profundas (E; ResNet-50, 20 componentes), y M+I+E; sin color (F-25): M, I y M+I sin sus descriptores de color (E no se separa del color, se declara). (2) M: medidas continuas y conteos con variación de la hoja Flowers con repetibilidad F-12 >= 0,6 y sin redundancia (regla de F-50); grupos de la carta RHS del estandarte y del ala como categorías (los números RHS son índices de catálogo). (3) Distancia de Gower (Gower, 1971); en M+I+E cada familia pesa lo mismo (peso 1 / número de variables de la familia). (4) Métodos: Ward sobre Gower (aproximación declarada), k por la silueta entre 2 y 8, y HDBSCAN (tamaño mínimo de grupo 5; con su fracción de atípicas). (5) Nivel: accesiones de color (las blancas son un tipo ya establecido, F-51). Unidad: la accesión (media de sus flores o de sus repeticiones); la coherencia asigna cada flor o repetición al medoide más cercano (en M+I+E, la flor con su repetición emparejada, F-34). (6) Métricas: estabilidad por grupo (Jaccard medio con 100 remuestreos de accesiones, semilla 2026; estable si >= 0,75, Hennig, 2007) y ARI; 50 conjuntos nulos con cada variable barajada (20 remuestreos cada uno, por el tiempo); coherencia frente a 2000 permutaciones; V de Cramér con el día y el bloque, con intervalo por remuestreo, comparada con la de M; validez externa descriptiva (grupos RHS y variedad de alas agrandadas definida por el ancho de ala del calibrador, P-20). (7) Regla: un agrupamiento define tipos florales si todos sus grupos son estables, su silueta y su estabilidad superan el percentil 95 de los nulos y es coherente (p < 0,05); entre ellos, la mayor silueta. Si ninguno lo cumple, la variación floral de la colección es continua; es un resultado válido. El día no excluye: un exceso claro de asociación frente a M (límite inferior del intervalo por encima del superior de M) se señala como posible artefacto de captura.
- **Sin datos genéticos**: el análisis y su interpretación se sostienen solo con el fenotipo (F-24); la comparación con la estructura genética queda para el producto de integración (F-15), después de cerrar el análisis fenotípico.
- **Artículo para CIAT**: la matriz completa (M, I, E, M+I, M+E, I+E y M+I+E; k-means, Ward, mezcla de gaussianas y HDBSCAN; toda la colección y solo color).
- **Referencias**: Conejo-Rodríguez et al. (2024); Hennig (2007); Gower (1971).
- **Terminología**: descriptores manuales, rasgos de imagen interpretables y características profundas.
- **Precisa**: F-25, F-50.
- **Estado**: vigente.

- **Precisión del nivel (2026-11-29, antes de calcular el nivel completo)**: el análisis principal se hace en toda la colección (incluidas las accesiones blancas); el de las accesiones de color queda como secundario (4.0-C10b). Motivo: excluir las blancas solo se justificaba en los conjuntos con color, donde la separación blanca frente a color es conocida (F-51) y tapa la estructura fina; en los conjuntos sin color, excluirlas retiraba el 15 % de la colección y su variación de tamaño y forma (en 4.0-C03 apareció un grupo de 5 blancas pequeñas). Decidido después de ver el nivel de color, y declarado así; la regla de decisión, las métricas y los nulos no cambian. La redundancia de los descriptores manuales se calcula en toda la colección.

- **Precisión de métodos (2026-11-29, antes de calcular 4.2)**: se añade k-means a Ward y HDBSCAN, con k por la silueta entre 2 y 8, sobre las variables numéricas estandarizadas (sin las categorías RHS, por lo que en k-means M y M sin color coinciden) y, en las combinaciones, cada columna multiplicada por la raíz del peso de su familia para que las familias pesen lo mismo; en los remuestreos de la estabilidad, k-means con el k elegido (como en el método de Hennig); en los nulos, k por la silueta y 20 remuestreos. Se añade la matriz de acuerdo (ARI) entre los agrupamientos de las familias, por método y nivel. Motivo: la pregunta del autor, agrupar con lo que ve el modelo y compararlo con los descriptores manuales y de imagen. La regla de decisión no cambia. La sensibilidad a la postura (características promediadas sobre volteos y giros) queda para el artículo de CIAT.
- **Resultado (2026-11-29, 4.2)**: en toda la colección, tres tipos florales y el resto continuo: (1) blancas frente a color (18 y 108) con los rasgos de imagen y con las tres familias juntas, con k-means, Ward y HDBSCAN (Jaccard 0,94 a 1,00; ARI con la referencia 0,95 a 0,96); (2) blancas pequeñas (5 o 6 accesiones), sin color, con los descriptores manuales (Ward, Jaccard 0,83, 5 de 5 semillas) y con manuales e imagen (Ward, 0,97; ARI con la referencia 0,78 a 0,90); (3) variedad de alas agrandadas dentro del color, identificada exactamente por el encoder (Ward, ARI 1,00) y por los descriptores manuales (HDBSCAN, 1,00), no por los rasgos de imagen (-0,07), con estabilidad en el límite (pasa en 2 a 5 de 5 semillas). En toda la colección, el encoder agrupa como las medidas manuales (ARI 0,90) y los rasgos de imagen (0,94), y con Ward separa también las blancas pequeñas de las grandes. El nivel de color reproduce la exploración en 13 de 14 configuraciones (E · Ward cambia por estar en el límite). Limitación: el nulo con variables barajadas rompe las correlaciones y k-means lo supera cortando el continuo correlacionado; sus grupos adicionales no son tipos; un nulo con la covarianza conservada queda para el artículo de CIAT. Sin exceso de asociación con el día en la imagen frente a los manuales (``results/tables/articulo/4.2-jep-tipos-florales/``).
- **Estructura jerárquica (2026-11-29, exploratorio, posterior; no cambia la regla)**: el árbol de Ward de M+I+E en toda la colección, cortado en 4 grupos, reproduce las cuatro clases de referencia (blancas grandes, blancas pequeñas, alas agrandadas y resto de color; ARI 0,96): primero el color (altura 1,78) y después, dentro de las blancas, el tamaño de toda la flor (0,70) y, dentro de las de color, el ala (0,55). La colección tiene una estructura jerárquica de dos niveles más una variación continua dentro de cada rama; solo la combinación de las tres familias ve los dos niveles (``jerarquia_arbol_MIE.png``; 4.2-C11).
### F-55 · Organización de la etapa 4: exploración y notebooks ejecutables
- **Fecha**: 2026-11-29.
- **Decisión**: el notebook 4.0 queda como exploración: respalda F-50 y F-54, que citan sus celdas, pero no se ejecuta de principio a fin (celdas corregidas por otras, funciones redefinidas y variables que cambian de valor). Los resultados válidos se reproducen en dos notebooks ejecutables, que leen solo tablas guardadas y terminan con una comprobación frente a la exploración: **4.1-jep-descriptores-accesion** (las tres familias de descriptores por accesión, los factores y el diagnóstico de los encoders) y **4.2-jep-tipos-florales** (F-54 en toda la colección como análisis principal y en las accesiones de color como secundario, con sus figuras). El Grad-CAM de 4.1 usa direcciones fenotípicas (alas agrandadas frente al resto, P-20; blancas frente a color), no grupos. Las cifras de la etapa 4 salen de las tablas de 4.1 y 4.2.
- **Motivo**: trazabilidad y reproducibilidad del repositorio; cada cifra de la presentación con un notebook limpio detrás.
- **Precisa**: F-23, F-54.
- **Estado**: vigente.

- **Resultado de 4.1 (2026-11-29)**: reproduce la exploración en todos los valores que se mantienen (4.1-C08): los 6 rasgos de imagen elegidos, las 6 accesiones de alas agrandadas, 20, 20 y 14 componentes de los encoders con la misma estabilidad entre tomas, y los 12 descriptores manuales, también sin redundancia en toda la colección. Grad-CAM con direcciones fenotípicas: ResNet-50 y MobileNetV2 miran las alas y el pétalo; el autoencoder, puntos sueltos del borde (``results/tables/articulo/4.1-jep-descriptores-accesion/``).

### F-56 · Título del artículo y de la aplicación
- **Fecha**: 2026-11-30
- **Decisión**: el artículo del curso (IEEE, en español), el artículo para CIAT (en inglés) y la aplicación comparten el título «Medición manual y modelos de aprendizaje automático y profundo para comprender la variación morfológica floral en la colección de *Clitoria ternatea* de la Alianza de Bioversity International y el CIAT» / *Manual measurement, machine learning and deep learning models to understand floral morphological variation in the* Clitoria ternatea *collection of the Alliance of Bioversity International and CIAT*. En la aplicación, el título completo es el titular principal, sin frase corta.
- **Motivo**: nombra las tres formas de medir que se comparan (manual, aprendizaje automático y aprendizaje profundo), el propósito (comprender la variación morfológica floral, objetivo 3) y la colección con su institución (nombre oficial: Alianza de Bioversity International y el CIAT; en inglés, Alliance of Bioversity International and CIAT). Se descartaron títulos centrados en un solo resultado («Más allá de la máscara», F-49) porque el trabajo abarca los tres objetivos.
- **Sustituye a**: el título de trabajo «From calipers to neural networks: digital characterization of a *Clitoria ternatea* germplasm collection» (provisional).
- **Estado**: vigente.
