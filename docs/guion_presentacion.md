# Guion de la presentación (20 minutos)

Proyecto final de Sistemas Inteligentes, 2 de diciembre de 2026. Sistema visual de las presentaciones del autor (Claude Design).
Figuras y tablas en `results/figuras/presentacion/diapositivas/` con el nombre de su marcador (notebook 5.1). Las tablas (`_TAB_`) se pegan como tabla nativa.

| N.º | Título (mensaje) | Insignia | Figuras (marcador, proporción) | Tabla | Min. |
|---|---|---|---|---|---|
| 01 | Portada | — | `[CLITORIA_01_IMG_FLOR_PORTADA.png]` 3:4 | — | 0,5 |
| 02 | Caracterizar 136 accesiones a mano es lento y no escala | Apoyo | `[CLITORIA_02_IMG_COLECCION.png]` 16:9 | — | 1,5 |
| 03 | Pregunta y tres objetivos | Método | — | — | 1 |
| 04 | 804 fotos calibradas y tres tipos de características | Método | `[CLITORIA_04_IMG_DATOS_CARACTERISTICAS.png]` 16:9 | — | 1,5 |
| 05 | Cómo evaluamos sin fuga | Método | — | — | 1,5 |
| 06 | Cuatro métodos, de las reglas al modelo fundacional | Método | `[CLITORIA_06_IMG_COL1_REGLAS.png]` 3:4<br>`[CLITORIA_06_IMG_COL2_RANDOM_FOREST.png]` 3:4<br>`[CLITORIA_06_IMG_COL3_UNET.png]` 3:4<br>`[CLITORIA_06_IMG_COL4_SAM.png]` 3:4 | — | 1,5 |
| 07 | Random Forest: 31 rasgos por píxel y una elección estable | Método | — | `CLITORIA_07_TAB_RF_BUSQUEDA.md` | 1,5 |
| 08 | U-Net: aprender en CPU con una rejilla corta | Método | `[CLITORIA_08_IMG_UNET_CURVAS.png]` 4:3 | `CLITORIA_08_TAB_UNET_REJILLA.md` | 1,5 |
| 09 | Los cuatro coinciden; difieren en costo | Hallazgo | `[CLITORIA_09_IMG_ACUERDO_COSTOS.png]` 3:1 | `CLITORIA_09_TAB_COSTOS.md` | 1,5 |
| 10 | El tamaño reproduce el calibrador, y la máscara no predice el error | Hallazgo | `[CLITORIA_10_IMG_TAMANO_CALIBRADOR.png]` 3:1 | `CLITORIA_10_TAB_MAE_CALIBRADOR.md` | 1,5 |
| 11 | El color no depende del método y ordena la carta RHS | Hallazgo | `[CLITORIA_11_IMG_COLOR_RHS.png]` 3:1 | — | 1 |
| 12 | Las partes, al nivel de las anotadoras | Hallazgo | `[CLITORIA_12_IMG_PARTES.png]` 3:1 | — | 1 |
| 13 | Aprendizaje no supervisado: dos niveles, tres tipos y un continuo | Hallazgo | `[CLITORIA_13_IMG_ESTRUCTURA.png]` 3:1 | — | 1,5 |
| 14 | Qué método usar, y cuándo | Recomendación | — | — | 1 |
| 15 | Límites y lo que sigue | Respaldo | — | — | 1 |
| 16 | Declaración de uso de IA | — | — | — | 0,5 |
| R1 | Respaldo: robustez de los rasgos | Respaldo | `[CLITORIA_R1_IMG_ROBUSTEZ_RASGOS.png]` 3:1 | — |  |
| R2 | Respaldo: paleta de color | Respaldo | `[CLITORIA_R2_IMG_PALETA_COLOR.png]` 3:1 | — |  |
| R3 | Respaldo: tipos florales | Respaldo | `[CLITORIA_R3_IMG_TIPOS_FLORALES.png]` 3:1 | — |  |
| R4 | Respaldo: animaciones de los métodos | Respaldo | — | — |  |
| R5 | Respaldo: los cuatro métodos frente a la referencia | Respaldo | `[CLITORIA_R5_IMG_CUATRO_METODOS.png]` 16:9 | — |  |

## 05 · Cómo evaluamos sin fuga (sin imagen; componentes nativos)

- **Cifras grandes**: 126 accesiones · 25 de prueba (50 flores, 10 anotadas por las dos personas) · 101 en validación cruzada de 5 pliegues agrupada por accesión.
- **Flujo 1, la máscara**: método > referencia asistida (Smart Select con corrección; 50 flores de prueba) > IoU · Dice · HD95.
- **Flujo 2, el descriptor**: método > largo, ancho y color > **calibrador y carta RHS (358 flores)** (paso clave, en amarillo) > MAE · Bland-Altman · Lin.
- **Recuadro destacado**: el calibrador es independiente de toda segmentación: mide la exactitud que la referencia asistida no puede medir.
- **Texto**: intervalos de confianza remuestreando accesiones; ninguna accesión de prueba entra en el entrenamiento ni en la elección de hiperparámetros.

## 06 · Cuatro métodos (cuatro columnas con barra del color del método)

| | Reglas | Random Forest | U-Net | SAM |
|---|---|---|---|---|
| Entrada | foto calibrada | 31 rasgos por píxel | foto completa | foto + indicación del clásico |
| Qué hace | distancia a un fondo local; umbral elegido en cada foto donde el área se estabiliza; retira el halo de sombra | 100 árboles votan flor o fondo | codificador MobileNetV2 preentrenado + decodificador en U | propone 3 máscaras; se elige la de mayor IoU estimada |
| Qué se ajustó | peso de la sombra (3 valores en 18 fotos); fondo local; GrabCut descartado | búsqueda anidada: 10 de 24 combinaciones; la misma en 5 de 5 pliegues | rejilla tasa × épocas (6 puntos) | indicación probada en 6 fotos; ViT-B por costo |
| Costo | sin entrenamiento · 2 jornadas · 9,9 s/foto | 2,0 h · 1 jornada · 5,4 s/foto | 12,8 h · 1 jornada · 2,4 s/foto | sin entrenamiento · 0,5 jornada · 9,9 s/foto |

Colores de los métodos: Reglas #8A93A0, Random Forest #8FBE41, U-Net #2A9F72, SAM #0B6353.

## 07 a 10 · Tablas

La 07 es solo tabla (la búsqueda del Random Forest); la 08, tabla de la rejilla y figura de las curvas; la 09, figura del acuerdo y tabla de costos; la 10, tabla del MAE y figura del Bland-Altman y de la calidad de la máscara.

Los GIF de los métodos van al video y a la diapositiva R4.