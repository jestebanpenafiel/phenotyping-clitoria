# Estructura y convenciones del proyecto

*Adoptada el 2026-11-24 (F-23); actualizada el 2026-11-25 (F-42, F-43). Combina Cookiecutter Data Science con Noble (2009).*

## Principios
1. **Un notebook por paso.** Cada notebook responde una sola pregunta y produce salidas propias.
2. **Los datos de origen no se modifican.** Cada notebook lee de etapas anteriores y escribe solo en su carpeta.
3. **Cada cifra se verifica** contra `docs/cifras_clave.csv`; las nuevas se añaden a `scripts/generar_cifras_clave.py` (F-21).
4. **Todo queda registrado:** bitácora por sesión y commit por etapa.
5. **Sin fuga de datos:** particiones por accesión (F-27, F-37); toda transformación aprendida se ajusta solo con entrenamiento.

## Carpetas (rúbrica del curso, F-43)
| carpeta | contenido |
|---|---|
| `README.md` | descripción, instalación, ejecución, estructura, resultados, video, declaración de uso de IA y aviso sobre las dos series de notebooks |
| `data/` | muestra pequeña versionada e instrucciones para obtener los RAW; `data/interim/` y `data/external/` como hasta ahora |
| `notebooks/01_…` a `13_…` | serie original; no se mueve (F-23); P-06 después de la entrega |
| `notebooks/articulo/` | serie del proyecto, reproducible de principio a fin |
| `src/`, `scripts/` | código de módulos y scripts |
| `results/tables/articulo/<notebook>/` | tablas de cada notebook (versionadas) |
| `results/figuras/articulo/<notebook>/`, `results/figuras/presentacion/` | figuras (no versionadas, salvo `catalogo.csv`) |
| `docs/` | documentos base, guías, diccionario de datos y presentación |
| `paper/` | artículo opcional del curso |
| `_archivo/` | versiones superadas, con su manifiesto |

## Notebooks de la serie `articulo/`
| etapa | notebooks |
|---|---|
| **0 · Recapitulación** | 0.1 colección y datos · 0.2 calidad de imagen · 0.3 validación y repetibilidad · 0.4 correspondencia foto-medida · 0.5 inventario de color |
| **1 · Referencia** | 1.0 partición · 1.1 exportación para anotar · 1.2 control del contorno · 1.3 control de las partes |
| **2 · Segmentación** (objetivo 1) | 2.0 clásico · 2.1 Random Forest por píxel · 2.2 U-Net MobileNetV2 · 2.3 SAM · 2.4 evaluación de máscaras y costos · 2.5 partes |
| **3 · Descriptores** (objetivo 2) | 3.0 descriptores por método · 3.1 tamaño frente al calibrador · 3.2 color y grupos RHS · 3.3 máscara frente a descriptor |
| **4 · Estructura** (objetivo 3) | 4.0 estructura de la colección |
| **5 · Datos y comunicación** | 5.0 conjunto de datos y muestra · 5.1 figuras y cifras · 5.2 demostración de inferencia |

Nombre: `<etapa>.<paso>-jep-<descripcion>.ipynb`. Los números usados no se reutilizan.

## Dentro de cada notebook
Primera celda en Markdown (propósito, entradas, salidas, F-xx, P-xx, fecha); celdas `<n>-C01`, `<n>-C02`…, una a la vez, con un comentario inicial; celdas de solo lectura antes de escribir; última celda con el resumen y la entrada de bitácora.

## Comprobaciones de rigor
Cifras contra `cifras_clave.csv`; particiones por accesión; referencia asistida declarada (F-36); métricas de máscara (IoU, Dice, HD95), de descriptor (Bland-Altman, Lin, MAE, RMSE, R²), de clasificación (exactitud balanceada, F1 macro, matrices de confusión) y de repetibilidad (F-12); intervalos que remuestrean accesiones; tiempos de cómputo (F-39); diferencias grandes descritas, no excluidas (F-35); trazabilidad de figuras en `catalogo.csv`.