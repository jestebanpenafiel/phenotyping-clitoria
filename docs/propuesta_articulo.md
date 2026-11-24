# Propuesta de artículo — *From calipers to neural networks*

*Acordada el 2026-11-24. Decisión de alcance: F-22; datos genéticos: F-24; factores de contraste: F-25. Las cifras se citan por su identificador en `docs/cifras_clave.csv`.*

## Título de trabajo

*From calipers to neural networks: digital characterization of a* Clitoria ternatea *germplasm collection* (provisional; puede cambiar según el hallazgo principal).

## Pregunta

¿Pueden los descriptores obtenidos de imágenes —con métodos clásicos, aprendizaje automático y redes neuronales— reemplazar a los descriptores manuales en la caracterización de una colección de germoplasma, y una segmentación más exacta produce siempre descriptores más fiables?

## Objetivo general

Evaluar si la caracterización por imagen reproduce la caracterización manual de la colección de *C. ternatea*, y qué método de segmentación la hace más fiable.

## Objetivos específicos

1. **Segmentación**: comparar cuatro familias de segmentación —el pipeline clásico, un clasificador de píxeles con aprendizaje automático, una red de segmentación entrenada y un modelo general sin entrenar (SAM)— por la calidad de la máscara (IoU, Dice y HD95) frente a máscaras de referencia anotadas a mano.
2. **Validación**: validar los descriptores de tamaño, forma y color de cada método frente al calibrador y la carta RHS, y medir si la calidad de la máscara predice la exactitud del descriptor.
3. **Estructura**: describir la estructura fenotípica de la colección con descriptores manuales y de imagen, y contrastarla con factores no genómicos: país y región de origen (P-19), grupos de color de flor (F-10), y estado biológico y elevación del pasaporte (F-25). Los morfotipos se añadirán cuando se definan con criterios fenotípicos (P-20).
4. **Datos**: preparar el conjunto de imágenes, máscaras y medidas de referencia para su publicación.

## Alcance por producto

| | artículo de la asignatura (2-3 dic 2026) | artículo para CIAT (después) |
|---|---|---|
| Formato | IEEE, 5 páginas, inglés | revista de fenotipado |
| Objetivo 1 | **solo flores** | flores, hojas y vainas; semillas si hay datos |
| Objetivo 2 | flores frente al calibrador y la carta RHS | los órganos del objetivo 1 |
| Objetivo 3 | descriptores ya validados de vainas, hojas y flores | ampliado con los métodos nuevos |
| Objetivo 4 | conjunto preparado y declaración de disponibilidad; **sin publicar** | publicado, con permisos de CIAT |

## Diseño, en resumen

- **Partición por accesión**: todas las fotos de una accesión van al mismo grupo (prueba, validación o entrenamiento), con la selección estratificada por día de fotografía y grupo de color; las métricas se reportan también por día y por bloque de normalización del color (F-27).
- **Máscaras de referencia**: unas 25 accesiones de prueba con 2 flores cada una, anotadas **desde cero** por dos personas, sin partir de la máscara de ningún método. Una parte se anota dos veces para medir la variación entre anotadores, que es el techo de cualquier método.
- **Guía de anotación**: la flor incluye el cáliz y el pedúnculo, como la medida del calibrador (P-01); el borde translúcido de los pétalos blancos sí es flor; la sombra no (F-08).
- **Métodos de entrenamiento**: el clasificador de píxeles y la red se entrenan con las máscaras del método clásico revisadas, en CPU (P-13).
- **Evaluación en cuatro niveles**: máscara (IoU, Dice, HD95); descriptor frente al calibrador, por medias de accesión (F-13), con Bland-Altman y concordancia de Lin; relación entre el error de la máscara y el del descriptor, usando los descriptores de las máscaras manuales; y estructura de la colección, con estabilidad de los grupos y su acuerdo con los factores de contraste.
- **Repetibilidad**: con el criterio de tres niveles (F-12).

## Fuera del artículo

- La estructura genómica (F-15) y cualquier dato genético, incluidos el linaje y los grupos de redundancia R1 a R6 (F-24).
- El autoencoder del notebook 13, que fue una exploración previa.
- Las semillas, hasta que llegue su análisis (P-15).
- Hojas y vainas en el objetivo 1, para la asignatura.

## Lo que lo hace novedoso

Según la revisión bibliográfica: casi ningún trabajo valida el **descriptor final** frente a la medida manual, y no solo la máscara; no hay segmentación publicada de flores papilionáceas; y no hay un conjunto público de flores con escala, color calibrado y medidas de referencia.
