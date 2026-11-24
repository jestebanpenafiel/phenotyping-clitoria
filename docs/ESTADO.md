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
| **Artículo para la asignatura Sistemas Inteligentes** (5 páginas, IEEE, en inglés): la propuesta completa con alcance acotado (`propuesta_articulo.md`, F-22) | en preparación | entrega 2 o 3 de diciembre de 2026 |
| **Artículo para una revista de fenotipado** (CIAT): la misma propuesta con alcance completo | después del anterior | por definir |
| Integración de la estructura fenotípica con la genómica | posterior | por definir |
| Borrador anterior en plantilla MDPI | trabajo de curso, no enviado; base reutilizable de introducción y metodología | — |

**La propuesta de artículo** —título de trabajo, pregunta, cuatro objetivos, alcance por producto y diseño— está en `docs/propuesta_articulo.md`. Para la asignatura se mantienen los cuatro objetivos, con la comparación de segmentación solo en flores, el conjunto de datos preparado pero no publicado, y sin semillas (F-22). El autoencoder del notebook 13 fue una exploración previa y no forma parte del artículo. Sin GPU (P-13): todo debe correr en CPU.

## Riesgos

- **Fotos sin respaldo** fuera del disco D: (P-07).
- **Plazo corto** del artículo de la asignatura: el camino crítico es la anotación manual de las máscaras de referencia de flor, a cargo de dos personas desde esta semana.
- **Sin GPU**: la red de segmentación debe ser pequeña y entrenar en CPU a baja resolución.

## Próximos pasos

1. Escribir la guía de anotación y elegir las flores de prueba (partición por accesión).
2. Anotar las máscaras de referencia de flor, con una parte anotada dos veces.
3. Aplicar los cuatro métodos de segmentación a las flores de prueba.
4. Evaluar máscaras y descriptores; calcular la estructura de la colección.
5. Preparar el conjunto de datos y añadir las cifras nuevas a `generar_cifras_clave.py`.
6. Redactar el artículo en la plantilla IEEE.
7. Actualizar `PROGRESS.md` y `README.md`.
