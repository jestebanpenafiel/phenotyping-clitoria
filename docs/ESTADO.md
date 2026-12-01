# Estado del proyecto — Fenotipado de *Clitoria ternatea*

*Actualizado: 2026-11-25. Las cifras se citan por su identificador en `docs/cifras_clave.csv`.*

## Qué es
Caracterización por imagen de la colección de *Clitoria ternatea* del banco de germoplasma de CIAT (`CO-01` accesiones): vainas, hojas y flores fotografiadas en RAW con carta de color y cuadro de escala, y medidas a mano con calibrador y carta RHS. La genómica va en un proyecto aparte (F-15).

## Productos
| producto | estado | fecha |
|---|---|---|
| **Proyecto final de Sistemas Inteligentes** (flores; F-42): presentación de 20 min, repositorio, video de 5 min, declaración de IA | en preparación | entrega y presentación: 2 de diciembre de 2026 |
| Artículo opcional del curso (IEEE, 4 páginas, español) | desde el borrador MDPI y la revisión bibliográfica | 2 de diciembre de 2026 |
| **Artículo para CIAT** (`propuesta_articulo.md`) | producto robusto; el del curso se extrae de él | después |

## Estado por etapa
| etapa | estado |
|---|---|
| 0 · Recapitulación | 0.1 a 0.4 cerrados (F-34); 0.5 hecho: inventario RHS y color reproducible desde la caché |
| 1 · Referencia | cerrada: partición (F-33), exportación, referencia del contorno (1.2) y de las partes (1.3) de las 50 flores de prueba (F-36, F-41) |
| 2 · Segmentación | 2.0 a 2.4 hechos: máscaras de los cuatro métodos, evaluación frente a la referencia y costos (F-44); 2.5 hecho: partes con Random Forest al nivel de las anotadoras (F-53) |
| 3 · Descriptores | 3.0 y 3.1 hechos: correspondencia revisada, definiciones de F-46 y validación frente al calibrador (métodos equivalentes; F-48); 3.4 hecho: tamaño y alargamiento robustos, forma fina dependiente del método (F-47); 3.3 hecho: la calidad de la máscara no predice el error frente al calibrador; las diferencias entre métodos vienen sobre todo de la convención de borde (F-49); 3.2 hecho: color robusto e independiente del método; reproduce el grupo y el orden RHS (F-51) |
| 4 · Estructura | 4.0 exploración; 4.1 y 4.2 hechos: tres familias de descriptores; estructura jerárquica con tres tipos florales (blancas frente a color, blancas pequeñas, alas agrandadas) y el resto continuo (F-54, F-55) |
| 5 · Datos y comunicación | 5.0 a 5.4 hechos (muestra, figuras y tablas, inferencia con medir_flor.py, animaciones, 367 cifras clave); pendientes: aplicación Streamlit, diapositivas 01, 02 y 04 |

## Calendario
| día | trabajo |
|---|---|
| mié 25 nov | documentación; proyectos de Roboflow y prueba piloto; entorno |
| jue 26 nov | anotación del contorno; inventario de color; clásico en las 804 fotos; SAM |
| vie 27 nov | anotación de partes; control del contorno; Random Forest; U-Net |
| sáb 28 nov | control de partes; evaluación de máscaras y costos; partes; descriptores |
| dom 29 nov | tamaño, color, máscara frente a descriptor, estructura, conjunto de datos; **cierre del análisis** |
| lun 30 nov | figuras finales y diapositivas |
| mar 1 dic | video, README y declaración de IA, ensayo; artículo opcional |
| mié 2 dic | entrega y presentación oral |

## Riesgos
- **Volumen de anotación** (contorno y partes) en dos días.
- **Cómputo en CPU** de la U-Net en 5 pliegues y de SAM en 804 fotos.
- **Alcance del objetivo 2** frente al tiempo de la presentación y el repositorio.
- **Fotos sin respaldo** fuera del disco D: (P-07).

## Orden de recorte del curso, si no alcanza
1. Artículo opcional. 2. Objetivo 3 reducido al conjunto de datos y una figura. 3. Random Forest de partes (quedan las reglas frente a la referencia). 4. U-Net solo con el modelo final. 5. Random Forest de grupos RHS (queda la regresión logística).