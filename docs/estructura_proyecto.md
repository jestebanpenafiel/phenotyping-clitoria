# Estructura y convenciones del proyecto

*Adoptada el 2026-11-24 (F-23). Combina las convenciones de Cookiecutter Data Science con las de Noble (2009), "A Quick Guide to Organizing Computational Biology Projects".*

## Principios

1. **Un notebook por paso.** Cada notebook responde una sola pregunta y produce salidas propias. Si un paso crece, se divide en subnotebooks (2.0, 2.1, 2.2…).
2. **Los datos de origen no se modifican.** Cada notebook lee de etapas anteriores y escribe solo en su propia carpeta.
3. **Cada cifra se verifica.** Las cifras que ya existen se comprueban contra `docs/cifras_clave.csv`; las nuevas se añaden a `scripts/generar_cifras_clave.py`.
4. **Todo queda registrado.** Cada sesión deja una entrada en `docs/bitacora.md`, y cada etapa cerrada, un commit.

## Carpetas

| carpeta | contenido |
|---|---|
| `notebooks/01_…` a `13_…` | Serie original del pipeline. **No se renombra ni se mueve**: otros archivos la referencian. |
| `notebooks/articulo/` | Serie nueva del artículo, numerada por etapas. |
| `results/tables/articulo/<notebook>/` | Tablas que produce cada notebook de la serie nueva. Se versionan. |
| `results/figuras/articulo/<notebook>/` | Figuras de cada notebook. No se versionan. |
| `results/figuras/presentacion/` | Figuras seleccionadas para la presentación de lo hecho, con su catálogo. |
| `data/external/`, `data/interim/`, `metadata/` | Como hasta ahora: datos de terceros, intermedios y de origen. |
| `docs/` | Documentos base, propuesta, estructura y bitácora. |
| `_archivo/` | Versiones superadas, con su manifiesto. |

## Nombres de los notebooks

`<etapa>.<paso>-jep-<descripcion-corta>.ipynb`, por ejemplo `2.1-jep-clasificador-pixeles.ipynb`.

| etapa | notebooks |
|---|---|
| **0 · Recapitulación** | 0.1 colección y datos · 0.2 calidad de imagen (escala, color, halo, tomas repetidas) · 0.3 validación y repetibilidad |
| **1 · Conjunto de prueba** | 1.0 partición por accesión · 1.1 exportar las flores para anotar · 1.2 control de las anotaciones |
| **2 · Segmentación** (objetivo 1) | 2.0 método clásico · 2.1 clasificador de píxeles · 2.2 red pequeña en CPU · 2.3 SAM · 2.4 evaluación de máscaras |
| **3 · Descriptores** (objetivo 2) | 3.0 extracción por método · 3.1 validación frente al calibrador y la carta RHS · 3.2 relación entre el error de la máscara y el del descriptor |
| **4 · Estructura** (objetivo 3) | 4.0 consolidación de datos · 4.1 agrupamiento · 4.2 contraste con país, clases de color y morfotipos |
| **5 · Datos y artículo** (objetivo 4) | 5.0 preparar el conjunto de datos · 5.1 figuras finales y cifras nuevas |

La lista puede crecer con subnotebooks; los números ya usados no se reutilizan.

## Dentro de cada notebook

**Primera celda, en Markdown**: propósito, entradas, salidas, decisiones (F-xx) y preguntas (P-xx) relacionadas, y fecha.

**Celdas de código** con un identificador formado por el número del notebook y un consecutivo: `2.1-C01`, `2.1-C02`… Cada celda empieza con un comentario que dice qué hace y qué produce. Se trabaja una celda a la vez: se ejecuta, se revisa la salida y se decide la siguiente.

**Última celda**: resumen de lo obtenido, las cifras nuevas propuestas y la entrada para la bitácora.

## Comprobaciones de rigor

Tomadas de la revisión bibliográfica y de las decisiones del proyecto:

- **Cifras**: cada cifra que aparezca en una figura o tabla se compara con su identificador en `cifras_clave.csv`; si no coincide, el notebook se detiene.
- **Particiones**: siempre por accesión, estratificadas por día de fotografía y grupo de color (F-27). Las fotos de una accesión nunca se reparten entre entrenamiento y prueba; las métricas se reportan también por día y por bloque de normalización del color.
- **Referencia independiente**: las máscaras de referencia se anotan desde cero, sin partir de ningún método, y una parte se anota dos veces.
- **Métricas**: máscara con IoU, Dice y HD95; descriptor con Bland-Altman, concordancia de Lin y error absoluto; repetibilidad en tres niveles (F-12); color con ΔE2000.
- **Incertidumbre**: toda comparación entre métodos se reporta con intervalos de confianza.
- **Trazabilidad de figuras**: cada figura de presentación se registra en `results/figuras/presentacion/catalogo.csv` con su archivo, el notebook que la produjo, la tabla de origen y las cifras que muestra.

## Nombres de las figuras de presentación

`P<NN>_<tema>.png`, por ejemplo `P03_calibracion_color.png`, numeradas en el orden en que se presentarían.
