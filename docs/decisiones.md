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
- **Pendiente**: hay 816 JPG en `flores/`, mientras otro registro dice que solo 229 flores tenían JPG; ver `preguntas_abiertas.md`.
- **Estado**: vigente.

### F-03 · Tomas repetidas de flor como un solo individuo
- **Decisión**: fusionar como un solo individuo las fotos de la misma flor, con tres criterios: solapamiento de contorno ≥ 0.85, diferencia de área ≤ 6 % y diferencia de color ΔE ≤ 1.5.
- **Motivo**: cerca de la mitad de las fotos de flor eran tomas repetidas; contarlas como flores distintas inflaba la muestra y la repetibilidad.
- **Evidencia**: `CB-15` (fotos) frente a `CB-16` (individuos).
- **Fuente**: registro de sesión; *por confirmar* el notebook exacto (probablemente 09).
- **Estado**: vigente.

### F-04 · Conjunto balanceado
- **Decisión**: para los análisis entre accesiones, usar 5 vainas, 5 hojas y 3 flores por accesión (`results/tables/balanceado_*.csv`).
- **Evidencia**: `CB-05`, `CB-06`, `CB-11`, `CB-12`, `CB-17`, `CB-18`.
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
- **Evidencia**: `RP-01` a `RP-11`. La mayoría de los rasgos no útiles son coeficientes de Fourier (`RP-07`).
- **Sustituye a**: el uso de la columna `util` como único filtro.
- **Estado**: vigente.

### F-13 · Validación por medias de accesión
- **Decisión**: comparar la imagen con el calibrador usando medias por accesión, con sesgo, límites de acuerdo de Bland-Altman, correlación y concordancia de Lin.
- **Motivo**: no hay identificador de planta. En vainas y hojas el número de foto no corresponde a la repetición manual; en flores la flor fotografiada *k* tiende a ser la repetición manual *k*, pero la correspondencia es parcial y no permite emparejar individuo por individuo con certeza.
- **Fuente de la precisión sobre flores**: registro de sesión; *por confirmar* con una cifra en `cifras_clave.csv`.
- **Evidencia**: `VA-01` a `VA-56`. Las cifras de validación de registros anteriores quedan sustituidas por estas.
- **Estado**: vigente.

### F-14 · Selección de rasgos para la integración
- **Decisión**: seleccionar 40 rasgos agrupando los muy correlacionados (|ρ| > 0.8) y eligiendo en cada grupo el más repetible.
- **Evidencia**: `IN-01`; `results/tables/integracion/I03_seleccion_final.csv`.
- **Estado**: vigente para la integración ya hecha; *por revisar* con el criterio de F-12.

---

## 5. Alcance y productos

### F-15 · La genómica va en un producto aparte
- **Fecha**: 2026-11
- **Decisión**: el análisis de fenómica no incluye la estructura genómica. La integración de los grupos con la genómica irá en un producto posterior.
- **Estado**: vigente.

### F-16 · Terminología
- **Decisión**: no llamar "flor doble" a las accesiones del grupo R2; tienen las alas mucho más grandes, y se usa un término técnico ("variedad de alas agrandadas").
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

### F-23 · Estructura de notebooks por etapas
- **Fecha**: 2026-11-24
- **Decisión**: el trabajo nuevo se organiza en una serie de notebooks numerados por etapa y paso (`<etapa>.<paso>-jep-<descripcion>.ipynb`), en `notebooks/articulo/`, con una carpeta de resultados por notebook y una bitácora cronológica (`docs/bitacora.md`). Los notebooks 01 a 13 no se renombran.
- **Motivo**: un notebook por paso hace visible qué se está haciendo y permite revisar cada paso por separado.
- **Fuente**: Cookiecutter Data Science y Noble (2009); detalle en `docs/estructura_proyecto.md`.
- **Estado**: vigente.
