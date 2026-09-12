# Bitácora del proyecto

## Fase 1 — Marcaje de vainas (534 fotos)

### Resultado
524 de 534 fotos con accesión identificada (98.1%). 107 accesiones distintas.
92 de ellas con las 5 repeticiones esperadas.

### Decisiones metodológicas

**Marcar ≠ renombrar.** La fuente de verdad es `metadata/image_metadata.csv`.
El nombre estandarizado (`CIAT#####_REP#`) es una columna derivada, no el
identificador. Corregir una lectura errónea es editar una celda.

**No se pre-rota el archivo.** Se probaron las 4 rotaciones y se registró
cuál funcionó (`rotacion_grados`). Rotar y volver a guardar recomprime el
JPEG y degrada píxeles que después se usarán para medir color contra el
ColorChecker. La orientación es metadato, no transformación.

**Se guarda el texto OCR crudo.** Permitió corregir tres bugs de parseo
re-interpretando el CSV en segundos, sin volver a pasar el OCR por 534 fotos.

**Origen explícito.** La columna `origen` distingue lectura de máquina (`ocr`)
de lectura humana (`ojo`).

### Qué falló y cómo se corrigió

1. **Truncamiento silencioso de accesión.** El OCR leyó `CIAT217O0` (letra O
   por cero) y el regex `CIAT(\d+)` se detuvo en la O, produciendo `CIAT217`
   — un número plausible y por tanto indetectable a posteriori. Corregido
   capturando el token completo y no
   rmalizando O→0, marcando la fila como
   REVISAR porque la sustitución no es verificable automáticamente.

2. **Falso positivo de parcela introducido por el propio código.** Los
   fragmentos del OCR se unían con `" | "`, y el carácter `|` estaba en la
   clase de dígitos confundibles. En fotos donde el OCR fragmentó la etiqueta,
   los separadores formaron un `P1N-1-1` inexistente. Corregido separando el
   texto que se guarda del que se analiza.

3. **Prefijo en minúscula.** `CIAt22621` no coincidía con el patrón por no
   pasar el texto a mayúsculas. Se perdía una etiqueta perfectamente legible.

### Validación
Control cruzado por parcela: las 5 fotos de una accesión deben compartir
código de parcela. Detectó los dos falsos positivos del punto 2.

Triaje por consistencia interna de las 54 lecturas dudosas (accesión
corroborada en lecturas de alta confianza + parcela coherente + vecinas de
la misma accesión): las 54 pasaron los tres criterios.


### Limitaciones explícitas

- El triaje usa las lecturas `OK` como referencia. Si alguna de esas 470
  estuviera errada, podría avalar una dudosa equivocada. Riesgo bajo pero
  no nulo.
- El campo de órgano impreso en la etiqueta dice `HOJAS` en todas las fotos,
  incluidas las de vaina. **No sirve para validar la clasificación por
  órgano**; esa información proviene únicamente del modelo EfficientNet.
- 10 fotos no tienen etiqueta visible (verificado a ojo, no es fallo de OCR).
- La precisión del clasificador de órganos (100%) se midió sobre los mismos
  datos de entrenamiento. No es una estimación válida de su desempeño real.

### Hipótesis abierta
Cinco accesiones con una sola foto de vaina y ocho con más de cinco sugieren
error de clasificación por órgano, no pérdida de muestreo. Se verifica
marcando `hojas` y `flores` y cruzando por accesión.

## Fase 4 — Recuperación de fotos no copiadas

### El hallazgo que invalida la Fase 3
La tabla de vacíos de muestreo estaba equivocada. 363 fotos tomadas en campo
nunca se copiaron al proyecto: existían en `D:\OneDrive - CGIAR\FOTOS CLITORIA`
pero no en el directorio de trabajo. Como el pipeline opera sobre las carpetas
del proyecto, fueron invisibles desde el inicio.

Se detectaron comparando nombres base de CR3 contra JPG: 2338 CR3 frente a
1978 JPG. 343 de las 363 faltantes caían en `IMG_8266–8674`, el tramo de los
surcos 1 a 7, con un bloque de 240 fotos consecutivas sin ninguna conversión.

**Antes:** 49 accesiones con vacíos, 24 sin hoja ni vaina.
**Después:** 27 con vacíos, 1 sin hoja ni vaina. 109 de 136 completas.

Lección: verificar la integridad del conjunto de datos contra su origen
**antes** de sacar conclusiones sobre el muestreo. Casi generamos un plan de
trabajo de campo para material que ya estaba fotografiado.

### Descartado: convertir los CR3
Se evaluó convertir los RAW con `rawpy`. Se descartó al medir la diferencia
contra el JPG de cámara: el brillo medio caía a la mitad (167→85, factor ~1.96
constante en cuatro pruebas). Canon aplica su *picture style* al generar el
JPG; `rawpy` con parámetros neutros no. Convertir solo las 363 habría creado
dos poblaciones con procesamiento distinto, y como esas fotos son casi todas
de los surcos 1 a 7, la diferencia habría quedado **confundida con la posición
en campo**. Las JPG originales estaban disponibles, así que no hizo falta.

Efecto secundario útil: `rawpy` aplica la orientación EXIF y la cámara no.
Eso explica el problema de rotación de las primeras sesiones — las fotos
siempre estuvieron horizontales, pero llevaban una marca EXIF que PIL ignora
al abrir y otros visores sí aplican.

### El diseño de campo como validación externa
`SURCO` y `CELDA` del diseño corresponden exactamente al código de parcela de
la etiqueta (`P1N-surco-celda`). 27 de 27 comprobaciones manuales coinciden.
Es la primera validación contra una referencia independiente del pipeline.

### Hallazgo: el hueco de flores es contiguo
Las 10 accesiones sin ninguna flor ocupan posiciones consecutivas en campo,
del surco 6 celda 2 al surco 7 celda 6 (más `CIAT21698` en 7-6 con 3
faltantes). Las parcelas inmediatamente anterior y posterior están completas.
La sesión de flores saltó ese tramo; no es ausencia de floración.

### Bug corregido: fragmentos pegados en el parseo
`parse_accesion` hacía `texto.replace(" ", "")`, innecesario porque el regex
ya lleva `\s*`. Al unir fragmentos del OCR con espacio y luego quitarlos,
pegaba tokens vecinos: `CIAT32155` + `14` (del código de parcela) producía
`CIAT3215514`. Saltó por tener 7 dígitos, pero `CIAT712` + `2` habría dado
`CIAT7122` — cuatro dígitos, plausible, indetectable. Tercer bug de la misma
familia: **el preprocesamiento fabricando datos que el OCR nunca leyó**.

### Bug de diseño: dependencia circular
La celda de carga leía `image_metadata.csv`, que es la salida de la celda de
consolidación. Al re-ejecutar en orden, las 1937 filas de los tres órganos se
releyeron como si fueran solo vainas y el conjunto creció a 3340. Corregido
leyendo siempre de los `ocr_*.csv` y añadiendo `assert` sobre el número de
filas y la unicidad de nombres.

### Estado
2300 fotos, 2241 identificadas (97.4%), 136 accesiones — todas las del diseño.
109 completas en los tres órganos. Pendientes en
`results/tables/vacios_muestreo.csv`.
## Fase 5 — Conjunto balanceado

135 accesiones × 5 hojas × 5 vainas = 1350 filas.
`CIAT955` excluida: no tiene ninguna foto de hoja ni de vaina.

### Criterio de selección, y el que se descartó
Primero se probó seleccionar por nitidez (varianza del laplaciano). **Se
descartó al ver los datos**: el rango entre percentiles 1 y 99 fue de 125 a
193, un factor de 1.55. Un desenfoque apenas perceptible reduce esa medida
unas 46 veces, así que un factor 1.55 no es enfoque — es contenido. Lo
confirmó la comparación por órgano: hojas 161.9 contra vainas 146.5 de
mediana, con el mismo montaje y enfoque. La métrica mide cantidad de bordes.

Usarla habría seleccionado las hojas con más foliolos y las vainas más
texturadas: una variable correlacionada con los rasgos morfológicos que se
van a medir. Sesgo dirigido, peor que elegir al azar.

**Criterio adoptado:** descartar fotos sin ColorChecker (no calibrables) y
tomar las 5 primeras por orden de captura. Transparente, ligado a una
necesidad real del análisis, e independiente de la morfología.

### Hallazgo derivado
La foto con menor "nitidez" (`IMG_8638`, 89 frente a ~148 de sus compañeras)
no estaba desenfocada: **le faltaba el ColorChecker**. La carta aporta 24
parches saturados que dominan la varianza del laplaciano.

Eso llevó a un detector específico —número de sectores de tono con píxeles
saturados— que dio separación total: `IMG_8638` con 3, las otras 1436 entre
12 y 16. Es la única foto no calibrable del conjunto.

### Duplicación
4 filas duplicadas (0.30%): `CIAT22450` en vainas, y `CIAT22624`, `CIAT7883`
y `CIAT9343` en hojas, todas con 4 fotos disponibles. Marcadas con
`es_duplicado = si` en `conjunto_balanceado.csv` para poder excluirlas en un
análisis de sensibilidad.

A esta escala el efecto sobre la varianza intra-accesión es despreciable.
Con proporciones mayores no sería defendible.

### Nada se borró
La selección es un dato, no una operación sobre archivos. Las 90 fotos
recortadas siguen en su carpeta y en `image_metadata.csv`. El criterio se
puede cambiar y volver a correr sin pérdida.
## Fase 6 — Extracción de rasgos de vaina (prototipo)

### Escala: el hallazgo más importante
La altura de la cámara **varió un 32% entre fotos**. Se detectó porque el
cuadro de calibración de 1 cm² medía entre 104 y 138 px. Se confirmó que era
real y no error de detección: la carta de color escala junto con el cuadro
(razón entre ambos constante al 4.8%, correlación 0.985).

Sin corregir, ese 32% en escala lineal es un **70% en área**, indistinguible
de variación biológica entre accesiones. El cuadro no es accesorio del
protocolo: sin él estos datos no permiten comparar tamaños.

Precisión de la escala: 0.4% entre fotos. Sesgo sistemático de 2% entre medir
el cuadro por √área o por su borde exterior (esquinas redondeadas del papel);
se usa el borde exterior. **Pendiente:** medir el cuadro con calibrador — si
es recortado a mano, su error de fabricación puede superar ese 2%.

### Sesgo por curvatura, corregido
`minAreaRect` sobre una vaina arqueada da un ancho que incluye la flecha del
arco. Verificado con cintas sintéticas de ancho constante: minRect reporta de
40 a 119 px según la curvatura; el ancho derivado del esqueleto se mantiene
entre 39.8 y 42.9.

En los datos reales, la razón minRect/ancho-máximo va de 1.09 en las vainas
rectas a 1.42 en la más curvada. Como la curvatura varía entre accesiones,
el sesgo se habría confundido con señal biológica.

Se usan largo del eje medial y ancho medio (área/eje). La curvatura relativa
pasa a ser un **rasgo fenotípico** propio.

### Forma: Fourier elíptico
Implementado en `src/features/efourier.py`. Invariancia verificada a escala,
rotación, traslación y punto de inicio: coeficientes idénticos en las cuatro
transformaciones. La forma no depende de cómo quedó colocada la vaina.

### Color: alcance real de la calibración
La carta es CameraTrax 24ColorCard, no X-Rite. `cv2.mcc` asume la X-Rite y
habría aplicado valores de referencia equivocados de forma silenciosa. Sin
valores de fábrica **no hay colorimetría absoluta**; se normaliza a una escala
neutra común usando la fila de grises, ajustando en espacio lineal.

Validación con los 18 parches de color, que no intervienen en el ajuste:
dE de 2.55 a 1.89 (−25.8%); grises de 2.32 a 0.82 (−64.8%).

**Matiz:** en los parches de color `L*` mejora un 67% pero `a*` empeora
(0.91→1.27). La corrección de **luminancia** es sólida; la **cromática** es
marginal. Con 5 grises para 3 rectas y sin anclaje colorimétrico, no da para
más. La deriva de exposición era el problema serio y queda resuelta.

### Errores de método detectados por el camino
1. **Detección por saturación, frágil.** Fallaba en las fotos más oscuras
   (w/h caía de 2.05 a 1.51). Sustituida por detección de regiones planas,
   estable frente a exposición y que además incluye los grises.
2. **Intrusos en la rejilla.** La vaina y el cuadro también son planos y
   entraban como parches falsos. Se filtran por proximidad.
3. **Emparejamiento geométrico erróneo.** El sentido de las columnas se
   invertía con la rotación, espejando las filas centrales: se comparaban
   parches distintos (dE de 16, implausible en photobox). Un resultado previo
   de −2.9% era espurio. Corregido emparejando por color.
4. **Cuantización en Lab.** Convertir a uint8 antes de pasar a Lab cuantiza
   `a*` y `b*` a pasos de 1 unidad, del orden de la dispersión a medir. Se
   calcula en punto flotante.

### Pendiente
Validar la calibración sobre las 5 repeticiones de una misma accesión, donde
toda la variación es técnica más diferencias entre vainas individuales.
## Fase 8 — Rasgos de vaina, versión definitiva

**673 de 675 extraídos.** 2 errores, ambos por no detectar el parche
*foliage* de la carta (sin él no hay factor de calibración de color).
**132 de 135 accesiones con las 5 repeticiones completas.**

### Rangos observados
| rasgo | rango | mediana |
|---|---|---|
| largo_eje_mm | 28.3 – 78.2 | 53.7 |
| ancho_medio_mm | 2.86 – 5.55 | 4.21 |
| area_mm2 | 80 – 389 | 224 |
| L* | 31.4 – 63.3 | 55.2 |
| a* | −17.1 – −6.4 | −14.8 |
| b* | 22.7 – 38.2 | 32.0 |

Los dos largos fuera del rango de plausibilidad inicial [30, 90] se
verificaron visualmente: son vainas reales, una pequeña y una larga, con
contorno correcto. Los límites eran demasiado estrechos.

Control interno: `px_por_mm` entre 10.5 y 15.4 (variación de altura de
cámara), `saturacion_mascara` entre 19.4 y 48.4, `k_umbral` entre 5 y 24 sin
alcanzar el borde del rango ampliado a 30.

### Correcciones finales de segmentación
- **Umbral de saturación de 20 a 12.** `CIAT19211` es una accesión de vainas
  pardas con saturación 19.4 y contorno correcto; los fallos reales daban 1.4.
- **Filtro de saturación dentro del bucle**, no al final. Antes, si la máscara
  de referencia de área ya era fondo, la restricción comparaba contra un valor
  equivocado y el óptimo quedaba en el umbral mínimo. Con el cambio, 2 casos
  que medían fondo (k=2, saturación 1.4) pasaron a medir vaina real.
- **Umbral de área reducida de 0.65 a 0.55.** Las 8 fotos que lo disparaban
  estaban bien segmentadas: el aviso salta cuando el halo era grande, es decir
  cuando la corrección más trabajó.
- **Rango de k ampliado a 30.** Tres casos tenían óptimo genuino en k=24;
  verificado con rango hasta 40, el óptimo y el área no cambian.

Resultado: de 16 fotos marcadas, 13 pasaron a OK tras las correcciones.

### Deuda técnica pendiente
Las funciones de detección de la carta (`bbox_colorchecker`, `mascara_cuadro`,
`parches_planos`, `ajustar_rejilla`, `parches_referencia`) están duplicadas
entre el notebook y `scripts/procesar_vainas.py`, y no viven en ningún módulo.
Conviene moverlas a `src/color_calibration/deteccion_carta.py` antes de
empezar con hojas, donde se necesitarán igual.

También hay una inconsistencia de firma: `mascara_cuadro` devuelve una tupla
en el notebook y un solo valor en el script.

## Fase 9 — Rasgos de hoja

**672 de 675 extraídos (99.6%).** 3 errores por carta de color no detectable:
en esas fotos la hoja toca físicamente la carta y ninguna operación
morfológica las separa. **130 de 135 accesiones con las 5 repeticiones
completas.**

### Detección de la carta: cierre adaptativo
Un cierre morfológico grande une los parches de la carta entre sí, pero si la
hoja queda cerca también la engancha y el contorno abarca ambas (aspecto
1.01-1.42 en vez de 0.50-0.57). Uno pequeño evita la fusión pero fragmenta la
carta. Se prueban de mayor a menor —25, 19, 15, 11, 9, 7— y se toma el primero
válido.

Medido: con 25 fijo fallaban 18 de 675; con el adaptativo se recuperan 15, y
las que ya funcionaban resuelven todas en el primer intento (30/30 con cierre
25), así que el coste extra recae solo en las problemáticas.

### Rasgos con límite inferior del IC ≥ 0.6

| rasgo | repet. | IC 95% |
|---|---|---|
| a_med | 0.890 | [0.841, 0.918] |
| tono_hab | 0.865 | [0.815, 0.900] |
| exg | 0.834 | [0.761, 0.876] |
| ancho_bbox_mm | 0.832 | [0.765, 0.873] |
| area_mm2 | 0.831 | [0.775, 0.868] |
| area_hull_mm2 | 0.823 | [0.760, 0.863] |
| croma | 0.821 | [0.750, 0.868] |
| b_med | 0.815 | [0.745, 0.864] |
| largo_bbox_mm | 0.788 | [0.717, 0.831] |
| L_med | 0.787 | [0.667, 0.860] |
| solidez | 0.767 | [0.658, 0.836] |
| perimetro_mm | 0.736 | [0.641, 0.797] |

Las cifras apenas cambian al pasar de 117 a 130 accesiones (diferencia máxima
0.023), lo que indica estimaciones estables.

**Cautela con `verde_norm`, `gli` y `a_sd`:** estimaciones de 0.83-0.88 pero
intervalos que bajan hasta 0.47, señal de que unas pocas accesiones dominan.

### Descartes
**Fourier:** solo dos armónicos superan 0.4 (`efd_b6` 0.444, `efd_d6` 0.425) y
ambos con intervalos que bajan de 0.25. En vainas nueve superaban 0.6. El
contorno de una hoja compuesta depende de cómo quedaron dispuestos los
folíolos al colocarla.

**Número de folíolos:** subestima sistemáticamente (14 hojas con 1 folíolo y
49 con 2, imposibles en una imparipinnada; 38.5% da número par). Verificado
que no contamina los demás rasgos: corr(n_foliolos, area_mm2) = −0.013 y las
máscaras son correctas en inspección visual de 12 casos extremos. Se conserva
como diagnóstico. El conteo manual de campo es la fuente válida.

### Redundancia
`area_hull_mm2`, `largo_bbox_mm` y `perimetro_mm` correlacionan >0.90 con
`area_mm2`. `croma` y `exg` con `b_med` (0.993 y 0.939). `gli` y `verde_norm`
son idénticos (r = 1.000).

Conjunto no redundante sugerido: `area_mm2`, `ancho_bbox_mm`, `solidez`,
`a_med`, `L_med`, `tono_hab`.

### Variación biológica
CV interno del área foliar: mediana 20.4%, 9 accesiones de 130 por encima del
40%. Inspección visual confirmó máscaras correctas: la variación es real,
hojas de distinto tamaño de la misma planta.