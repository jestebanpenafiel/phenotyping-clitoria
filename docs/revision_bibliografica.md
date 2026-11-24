# Revisión bibliográfica — Fenotipado de *Clitoria ternatea*

*Hecha con Consensus en el chat principal del proyecto; registrada el 2026-11-24. Sirve para diseñar las comprobaciones de calidad del artículo: no solo repetibilidad, también calidad de la segmentación, del descriptor y del color.*

**Reglas**

- **[V]**: verificado en la fuente original. **[C]**: solo según la síntesis de Consensus; **verificar antes de citar**.
- En el artículo solo se citan referencias [V], o [C] después de verificarlas. Al verificar una, se cambia su marca aquí.
- Las cifras propias del proyecto se citan por su identificador en `docs/cifras_clave.csv`.

---

## 1. Validar la medida de imagen frente a la manual

- Práctica estándar: correlación más acuerdo (Bland-Altman: sesgo y límites de acuerdo), con RMSE, MAE o MAPE.
  - [C] Suarez et al. 2025, *Applied Sciences*, 10.3390/app15179750 (área foliar de cítricos).
  - [C] Zhan et al. 2026, *Horticulturae*, 10.3390/horticulturae12070887 (bulbos de ajo en 3D).
  - [C] Xu et al. 2026, *Plant Phenomics*, 10.1016/j.plaphe.2026.100230 (banano con NeRF).
- **En el proyecto**: `VA-01` a `VA-56`, por medias de accesión (F-13). Faltan los errores absolutos (MAE, RMSE, MAPE) que reporta la literatura.

## 2. Calidad de la segmentación y su relación con el descriptor

- Métricas de máscara: IoU, Dice y Hausdorff 95 (HD95). Revisión de métricas: [C] Vlăsceanu et al. 2024, *BRAIN*, 10.70594/brain/15.4/20.
- [V] Imagen médica (ecografía fetal, Özsoy 2026): un alto solapamiento de la máscara no garantiza una medida biométrica exacta. [V] Otro estudio médico encontró que las métricas de borde (HD95, ASSD) se relacionan mejor con las medidas que Dice e IoU. En plantas esto está casi sin probar: es el aporte del objetivo 2.
- [V] Modelo a seguir en bancos de germoplasma: DeepCob, Kienbaum et al. 2021, *Plant Methods*, 10.1186/s13007-021-00787-6. Compararon tres métodos de segmentación por la correlación del rasgo derivado (largo de mazorca) con la referencia: Mask R-CNN r 0,99–1,00, frente a 0,14–0,93 y 0,03–0,42 de los otros. Aplicado a 19 867 mazorcas de 2 484 accesiones; bastaron 10–20 imágenes para adaptar el modelo; segmentaron también la regla; datos en Zenodo.
- [V] Segmentación con aprendizaje profundo en herbario, entre 11 familias: Ariouat et al. 2025, *Applications in Plant Sciences*, 10.1002/aps3.70000; la segmentación mejoró la identificación posterior de rasgos.

## 3. Color

- [C] Calibración con carta de 24 parches como la mejor opción: Mohammadi et al. 2024, *Sensors*, 10.3390/s24237728 (CIEDE2000 < 1,97).
- [C] Corrección en campo: Lu et al. 2025, *Plant Phenomics*, 10.1016/j.plaphe.2025.100101.
- [V] Color de flor desde imágenes con IA: Wehrens et al. 2024, *Euphytica* (rosas y gerberas, ensayos DUS). Sin carta de color, que señalan como su limitación principal; sin flores azules; el aprendizaje automático superó a la tabla de equivalencias; acierto del 75–85 %, similar a la reproducibilidad entre expertos. Es la referencia para interpretar el acuerdo con el RHS. **DOI por confirmar.**
- [V] La carta RHS publica valores CIELAB: Post y Schlautman 2020, *Horticulturae*, 10.3390/horticulturae6030053; documentan también sus limitaciones (se decolora, depende de la luz y del ojo).
- [V] Referencia clásica colorímetro-RHS: Voss 1992, *HortScience*.
- **En el proyecto**: errores `CL-01` a `CL-04`; la tabla RHS propia no se ha localizado (P-05).

## 4. Aprendizaje profundo en colecciones de germoplasma

- [V] Antecedente directo en CIAT: Conejo-Rodríguez et al. 2024, *PLoS ONE*, 10.1371/journal.pone.0302158. Fríjol y maní, 30 accesiones; semillas en photobox, flores en campo, hojas escaneadas; color con la carta RHS; combinar descriptores digitales y clásicos mejoró la clasificación. No validaron la medida frente al calibrador ni calibraron el color en CIELAB.
- [V] Transferencia de aprendizaje en un banco de lechuga, rasgos UPOV: Lee et al. 2026, *Frontiers in Plant Science*, 10.3389/fpls.2026.1970840.

## 5. Generalización

- [V] Detección de flores y vainas de cowpea (tribu Phaseoleae): Kamangir et al. 2026, arXiv 2607.28796 (preprint). El rendimiento cae con genotipos y ambientes nuevos; el aumento de color genérico no basta y proponen ajustarlo a los datos.
- [C] SAM en hojas de papa, unos 10 % por debajo de un modelo entrenado, sin anotar: Williams 2024. Útil como método de referencia y para acelerar la anotación, pero **nunca para dibujar las máscaras de referencia**.

## 6. Lo que no se encontró en la literatura (novedad del artículo)

- Validación del rasgo final de flor (tamaño y color calibrado) frente a la medida manual, y no solo de la máscara.
- Segmentación publicada de flores papilionáceas.
- Un conjunto público de flores con escala, color calibrado y medidas de referencia.

## 7. Comprobaciones de calidad y dónde se aplican

| | Comprobación | Dónde | Estado |
|---|---|---|---|
| a | Máscara frente a referencia anotada a mano desde cero: IoU, Dice y HD95 por imagen, con intervalos de confianza; techo = acuerdo entre las dos personas que anotan | 1.2 (acuerdo entre anotadores), 2.4 (evaluación de máscaras) | pendiente |
| b | Descriptor frente al calibrador: sesgo, límites de acuerdo, concordancia de Lin y error absoluto (MAE, RMSE, MAPE), por medias de accesión (F-13) | 0.3 (pipeline actual), 3.1 (cada método) | 0.3 en curso |
| c | Relación entre el error de la máscara y el del descriptor, comparando métricas de solapamiento (IoU, Dice) con métricas de borde (HD95) | 3.2 | pendiente |
| d | Color: ΔE2000 frente a la carta y acuerdo con el código RHS, comparado con el 75–85 % de reproducibilidad entre expertos | 0.2 (`CL-*` verificadas), 3.1 (RHS; depende de P-05) | parcial |
| e | Repetibilidad en tres niveles (F-12) | 0.3 | verificada (`RP-01` a `RP-26`) |
| f | Sin fugas: particiones por accesión, estratificadas por día y color (F-27) | 0.2 (riesgos y controles), 1.0 (partición) | 0.2 hecho |
| g | Ruido técnico de la segmentación sin referencia: variación entre tomas repetidas de una misma flor, frente a la variación entre flores de una accesión | 0.3 | propuesta |
