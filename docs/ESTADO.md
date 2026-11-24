# Estado del proyecto — Fenotipado de *Clitoria ternatea*

*Actualizado: 2026-11-24. Las cifras se citan por su identificador en `docs/cifras_clave.csv`.*

## Qué es

Caracterización por imagen de la colección de *Clitoria ternatea* del banco de germoplasma de CIAT (`CO-01` accesiones, `CO-02` con país de origen). Se fotografiaron vainas, hojas y flores en un photobox con carta de color y cuadro de escala, en formato RAW, y se midieron a mano con calibrador y carta RHS. La integración con los datos genómicos DArTseq se hace en un proyecto aparte.

## Dónde vive

| qué | dónde |
|---|---|
| Fenotipado | `D:\phenotyping clitoria` · GitHub `jestebanpenafiel/phenotyping-clitoria` |
| Genética (proyecto aparte) | `D:\Dartseq clitoria` · GitHub `jestebanpenafiel/Dartseq-clitoria`; se consume solo a través de `data/external/dartseq` |
| Fotos RAW, máscaras y figuras | solo en el disco D: (sin respaldo; ver P-07) |
| Documentos del proyecto | `docs/`: este archivo, `decisiones.md` (F-xx), `preguntas_abiertas.md` (P-xx), `cifras_clave.csv`, `archivo_manifiesto.csv` |

## Estado por componente

| componente | estado | referencia |
|---|---|---|
| Identificación de fotos, escala, segmentación, calibración de color | terminado | F-01 a F-10; `CB-*`, `CL-*`, `HA-*` |
| Curación de datos manuales y repetibilidad | terminado | F-11, F-12; `RP-*` |
| Validación imagen frente a calibrador (Bland-Altman, concordancia de Lin) | calculada; interpretación parcial | F-13; `VA-*`; P-01 |
| Integración con la genómica | exploratoria, en pausa | F-15; P-09 a P-11 |
| Representaciones aprendidas (PCA y autoencoder sobre flores) | exploración previa; no forma parte de los productos actuales | `notebooks/13_reporte.ipynb`; recortes en `data/interim/cnn_flores_224` |

## Productos

| producto | estado | plazo |
|---|---|---|
| **Artículo para la asignatura Sistemas Inteligentes** (5 páginas, IEEE, en inglés) | en preparación | entrega 2 o 3 de diciembre de 2026 |
| **Artículo para una revista de fenotipado** (CIAT) | por iniciar después del anterior | por definir |
| Integración de la estructura fenotípica con la genómica | posterior | por definir |
| Borrador anterior en plantilla MDPI | trabajo de curso, no enviado; base reutilizable de introducción y metodología | — |

**Pregunta del artículo de la asignatura**: ¿las representaciones aprendidas por redes neuronales recuperan información de forma de la flor que los descriptores clásicos pierden? Punto de partida: con Fourier, la forma de flor es casi toda poco repetible (`RP-12`). Se comparan los descriptores clásicos de forma —coeficientes de Fourier y rasgos geométricos— con las características extraídas por una red preentrenada, por su repetibilidad y por su capacidad de predecir las medidas del calibrador, con validación agrupada por accesión. El autoencoder del notebook 13 fue una exploración y no forma parte del artículo. Sin GPU (P-13): todo debe correr en CPU.

**Título de trabajo del artículo de CIAT**: *From calipers to neural networks: digital characterization of a* Clitoria ternatea *germplasm collection* (provisional).

## Riesgos

- **Fotos sin respaldo** fuera del disco D: (P-07).
- **Plazo corto** del artículo de la asignatura: el alcance debe limitarse a lo que corre en CPU con los datos existentes.

## Próximos pasos

1. Revisar `notebooks/13_reporte.ipynb` para reutilizar lo que sirva (recortes de flor, extracción de características).
2. Calcular la repetibilidad y la validez predictiva de los descriptores clásicos y de las características de la red preentrenada.
3. Redactar el artículo de la asignatura en la plantilla IEEE.
4. Actualizar `PROGRESS.md` y `README.md` cuando esté definida la exploración robusta.
