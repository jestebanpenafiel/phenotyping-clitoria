# Flujo de trabajo — fenotipado de *Clitoria ternatea*

*Versión 2026-11-25. Complementa `propuesta_articulo.md` (qué se hace), `decisiones.md` (por qué) y `estructura_proyecto.md` (dónde va cada cosa). Este documento fija el orden, las dependencias y cuándo se da por cerrado cada paso.*

## 1. Cómo se trabaja

1. **Una celda a la vez.** El usuario ejecuta en VS Code y pega la salida; se decide la siguiente celda con esa salida a la vista.
2. **Solo lectura antes de escribir.** Toda celda que escribe va precedida de otra que muestra qué escribiría.
3. **Nada se sobrescribe ni se borra.** Las celdas que escriben se detienen si el archivo existe; lo superado va a `_archivo/` (F-20).
4. **Las cifras salen del generador** (`scripts/generar_cifras_clave.py`, F-21); en documentos se citan por identificador.
5. **Cada notebook se cierra** con una celda Markdown de resumen, una entrada en `docs/bitacora.md` y un commit. Antes del commit se guarda el notebook en VS Code y se borran las salidas con imágenes pesadas.
6. **Las decisiones se registran** como F-xx y las dudas como P-xx, con su evidencia.

## 2. Orden de trabajo y dependencias

El trabajo avanza en tres pistas que corren en paralelo. Cada paso solo empieza cuando sus dependencias están cerradas.

| Paso | Qué produce | Depende de | Se da por cerrado cuando |
|---|---|---|---|
| **0.4** correspondencia foto-medida | Emparejamiento por protocolo y por similitud; acotación del error individual | — | C10 a C15 ejecutadas y escritas; celda de cierre; bitácora; commit |
| **0.5** inventario de color | Códigos RHS de flor con frecuencias; tabla de grupos RHS; origen y definición de `frac_pigmentada` y `frac_verde` | — | Agrupación RHS acordada y escrita; columna objetivo de F-40 fijada |
| **1.2a** prueba piloto | 2 flores por persona exportadas desde Roboflow | Guía v2 | Dimensiones COCO = manifiesto; máscaras devueltas a la rejilla de trabajo sin desplazamiento |
| **Anotación del contorno** | 60 anotaciones (50 flores; 10 dobles) con tiempos | 1.2a | Las dos exportaciones COCO entregadas con su registro de tiempos |
| **1.2** control del contorno | Máscaras de referencia en la rejilla de trabajo; acuerdo entre personas | Anotación del contorno | Tabla de referencia escrita; acuerdo entre anotadores calculado |
| **Anotación de partes** | 50 flores con tres clases, con tiempos | Guía v2 (puede ir antes o después del contorno, en otra sesión) | Exportación COCO entregada con su registro |
| **1.3** control de las partes | Máscaras de partes en la rejilla de trabajo | Anotación de partes | Tabla de referencia de partes escrita |
| **2.0** clásico y entorno | Entorno instalado; tiempos del clásico; caché de imágenes decodificadas | — | Máscaras clásicas de las 804 fotos con tiempos; caché lista |
| **2.1** Random Forest por píxel | Búsqueda anidada; predicciones fuera de pliegue (101 accesiones) y del modelo final (25 de prueba); tiempos | 2.0 | Máscaras de las 804 fotos; hiperparámetros elegidos y tiempos guardados |
| **2.2** U-Net MobileNetV2 | Rejilla corta con la validación; 5 pliegues; modelo final; tiempos | 2.0 | Máscaras de las 804 fotos; curvas de entrenamiento y tiempos guardados |
| **2.3** SAM ViT-B | Máscaras con la indicación del clásico; tiempos | 2.0 | Máscaras de las 804 fotos y tiempos guardados |
| **2.4** evaluación de máscaras y costos | IoU, Dice, HD95 y F1 por método frente a la referencia; tiempos | 1.2, 2.0 a 2.3 | Tabla y figura de comparación con intervalos por accesión |
| **2.5** partes | Reglas frente a Random Forest multiclase (validación cruzada en las 50); repetibilidad de proporciones en la colección | 1.3, 0.5, 2.0 | Tabla de acuerdo por clase y de repetibilidad |
| **3.0** descriptores por método | Tamaño, forma y color de cada máscara, con las definiciones del clásico; tomas fusionadas por individuo (F-03) | 2.0 a 2.3 | Tabla de descriptores por método e individuo |
| **3.1** tamaño frente al calibrador | Flor a flor (F-34) y por medias de accesión; diferencias grandes descritas (F-35) | 3.0, 0.4 | Tabla y figura por método; sensibilidades |
| **3.2** color y grupos RHS | ΔE2000 entre métodos; clasificación RHS con regresión logística y Random Forest | 3.0, 0.5 | Métricas, matrices de confusión y tiempos |
| **3.3** máscara frente a descriptor | Relación entre acuerdo de la máscara y error del descriptor | 2.4, 3.1 | Tabla y figura |
| **4.0** estructura (versión ligera) | Agrupamiento con descriptores manuales y de imagen; contraste con factores no genómicos (F-25) | 3.0 | Una figura y una tabla |
| **5.0** conjunto de datos | Muestra para `data/` e instrucciones; diccionario de datos | 3.0 | Muestra versionada; diccionario en `docs/` |
| **5.1** figuras y cifras | Figuras finales; cifras nuevas en el generador | 2.4 a 4.0 | `cifras_clave.csv` regenerado; catálogo de figuras al día |
| **5.2** demostración de inferencia | Script que mide una flor nueva de principio a fin | 2.x (método elegido) | El script corre sobre un RAW nuevo en el equipo del video |
| **Comunicación** | Diapositivas (20 min), video (≤ 5 min), README, declaración de IA, artículo opcional | 5.1, 5.2 | Ensayo cronometrado; README completo; enlaces funcionando |

**Pistas en paralelo:**

| Pista | Contenido | Cuándo |
|---|---|---|
| A · Anotación | Prueba piloto, contorno, partes | Desde que la guía v2 está lista; no depende del código |
| B · Cómputo | 0.4, 0.5, 2.0 a 2.3 (SAM y la U-Net pueden correr de noche) | En cuanto 0.4 está cerrado |
| C · Comunicación | Esqueleto de diapositivas y README, guion del video, artículo desde el borrador | Puede empezar en cuanto se cierra 2.0, con huecos para resultados |

## 3. Hitos

Las fechas son límites, no metas: si un hito se cierra antes, se adelanta el siguiente.

| Hito | Contenido | A más tardar |
|---|---|---|
| **H0** | 0.4 y 0.5 cerrados; entorno listo; prueba piloto validada | 26 de noviembre |
| **H1** | Referencia completa: contorno y partes controlados (1.2, 1.3) | 27 de noviembre |
| **H2** | Máscaras de los cuatro métodos en las 804 fotos, con tiempos (2.0 a 2.3) | 28 de noviembre |
| **H3** | Análisis cerrado: 2.4, 2.5, 3.0 a 3.3, 4.0 y 5.0 | 29 de noviembre |
| **H4** | Figuras, diapositivas, video, README y declaración de IA | 1 de diciembre |
| **Entrega** | Entrega y presentación oral | 2 de diciembre de 2026 |

## 4. Orden de recorte, si un hito se atrasa

1. Artículo opcional.
2. Objetivo 3 reducido al conjunto de datos y una figura.
3. Random Forest de partes (quedan las reglas frente a la referencia).
4. U-Net solo con el modelo final y validación del tamaño en las 25 accesiones de prueba.
5. Random Forest de grupos RHS (queda la regresión logística).

No se recortan: los cuatro métodos de contorno, la búsqueda de hiperparámetros, el control de fuga, los tiempos, la validación del tamaño flor a flor, el README con la declaración de IA y el video.

## 5. Lista de entregables de la rúbrica

- [ ] Presentación de 20 minutos: introducción, problema, objetivos (máximo 3), dataset y características, metodología con al menos dos métodos de clase, resultados comparativos con métricas y tiempos, conclusiones; diapositiva final con la declaración de IA.
- [ ] Repositorio: `README.md` completo (descripción, instalación, ejecución, estructura, resultados, enlace al video, declaración de IA), `data/`, `notebooks/` y `src/`, `docs/` (presentación, diccionario de datos), `paper/`; acceso para la docente.
- [ ] Video de máximo 5 minutos: código corriendo, inferencia en vivo y recorrido por el repositorio.
- [ ] Artículo opcional: plantilla IEEE a doble columna, exactamente 4 páginas, en español.
