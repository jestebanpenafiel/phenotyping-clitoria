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
   capturando el token completo y normalizando O→0, marcando la fila como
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