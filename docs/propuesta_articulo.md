# Propuesta de artículo — Medición manual y modelos de aprendizaje automático y profundo (F-56)

*Acordada el 2026-11-25. Alcance y productos: F-42. Las cifras se citan por su identificador en `docs/cifras_clave.csv`.*

## Título
Medición manual y modelos de aprendizaje automático y profundo para comprender la variación morfológica floral en la colección de *Clitoria ternatea* de la Alianza de Bioversity International y el CIAT

*Manual measurement, machine learning and deep learning models to understand floral morphological variation in the* Clitoria ternatea *collection of the Alliance of Bioversity International and CIAT* (F-56)

## Pregunta
¿Qué método de segmentación —reglas, aprendizaje automático, aprendizaje profundo o un modelo fundacional— produce descriptores florales de tamaño y color que reproducen la caracterización manual, a qué costo computacional, y qué estructura de la colección revelan esos descriptores frente a los manuales?

## Objetivo general
Evaluar si la caracterización por imagen reproduce la caracterización manual de la colección de *C. ternatea*, qué método de segmentación la hace más fiable y a qué costo.

## Objetivos específicos
1. **Segmentación.** Comparar cuatro métodos de segmentación de flores (pipeline clásico, Random Forest por píxel, U-Net con codificador MobileNetV2 entrenada en CPU y SAM ViT-B sin entrenar; F-38) por su acuerdo con una referencia asistida (IoU, Dice, HD95; F-36) y por sus tiempos de entrenamiento e inferencia (F-39).
2. **Descriptores.** Validar los descriptores florales de cada método frente a la medición manual: tamaño frente al calibrador, flor a flor (F-34); color calibrado: sensibilidad al método con ΔE2000 y clasificación del grupo RHS (F-40); y proporción de cada región de color (pétalo pigmentado, zona clara y partes verdes), comparando las reglas existentes con un Random Forest multiclase (F-41). Determinar si el acuerdo de la máscara predice el error del descriptor.
3. **Colección y datos.** Describir la estructura fenotípica de la colección a partir de tres familias de descriptores (manuales, del calibrador y la carta RHS; de imagen interpretables; y características aprendidas por redes profundas), por separado y combinadas; determinar si definen tipos florales estables, coherentes e independientes de las condiciones de captura, o una variación continua, contrastada con factores no genómicos (F-25); y preparar el conjunto de imágenes, máscaras y medidas de referencia (F-54).

## Productos
| | proyecto final de la asignatura | artículo para CIAT |
|---|---|---|
| Fecha | entrega y presentación oral el 2 de diciembre de 2026 | después |
| Órganos | flores | flores, hojas y vainas |
| Objetivo 1 | los cuatro métodos en flores | ampliable a hojas y vainas |
| Objetivo 2 | tamaño, color RHS y partes en flores | todos los órganos, con medias por accesión y emparejamiento individual |
| Objetivo 3 | versión ligera; conjunto preparado, sin publicar | completo; conjunto publicado con permisos de CIAT |
| Entregables | presentación de 20 min, repositorio, video de 5 min, declaración de IA; artículo opcional IEEE de 4 páginas en español | artículo en revista de fenotipado |

## Diseño, en resumen
- **Partición (F-37).** Las 25 accesiones de prueba (F-33) no se usan para entrenar ni ajustar los métodos de contorno. Las 101 restantes forman una validación cruzada de 5 pliegues agrupada por accesión y estratificada por día y color; el Random Forest busca hiperparámetros por validación anidada y la U-Net con una rejilla corta sobre las accesiones de validación. Descriptores sin fuga para toda la colección: fuera de pliegue en las 101 y con los modelos finales en las 25.
- **Referencia asistida (F-36).** Smart Select con corrección en Roboflow para el contorno y, en otra sesión, para las partes de las 50 flores de prueba; 10 flores anotadas por las dos personas; tiempo por flor registrado.
- **Validación frente al calibrador (F-34, F-35).** Cada foto se empareja con su medida manual por orden de captura; análisis principal flor a flor con todos los pares y medias por accesión como complemento; las diferencias grandes se describen con una regla fijada de antemano y las causas conocidas se tratan como sensibilidad.
- **Métricas.** Máscara: IoU, Dice, HD95 y F1 por píxel. Tamaño: sesgo, límites de acuerdo de Bland-Altman, concordancia de Lin, MAE, RMSE y R². Color: ΔE2000; grupos RHS con exactitud balanceada, F1 macro y matrices de confusión. Partes: acuerdo por clase y repetibilidad de las proporciones (F-12). Todas con intervalos que remuestrean accesiones, y por día y bloque de color (F-27).

## Limitaciones conocidas
- La referencia asistida no es independiente de SAM (misma familia que Smart Select) y la reproducibilidad entre personas sale optimista; una de las personas es autora del método clásico (F-36).
- Los métodos entrenados aprenden de las máscaras clásicas (F-38).
- El clasificador de partes se evalúa dentro de las flores de prueba, con validación cruzada agrupada (F-41).
- En vaina y hoja la correlación imagen-calibrador del par es baja dentro de las accesiones, por causas no determinadas (F-34); el calibrador de hoja y vaina registra milímetros enteros (F-32).

## Fuera del proyecto
La genómica (F-15), el autoencoder del notebook 13, las semillas (P-15), la tabla RHS a CIELAB (P-05) y, en la asignatura, hojas y vainas en la segmentación.

## Lo que lo hace novedoso
Casi ningún trabajo valida el descriptor final frente a la medida manual, y no solo la máscara; no hay segmentación publicada de flores papilionáceas; no hay un conjunto público de flores con escala, color calibrado y medidas de referencia; y se compara el costo de cada familia de métodos con la exactitud del descriptor que produce.