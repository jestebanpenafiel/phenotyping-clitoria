# Bitácora del proyecto

Registro cronológico del trabajo, una entrada por sesión, la más reciente arriba. Cada entrada dice qué se hizo, qué se obtuvo y qué se decidió, con referencias a notebooks, decisiones (F-xx), preguntas (P-xx) y cifras.

---

## 2026-12-01 · Título del artículo y sitio web

- **Título** (F-56): «Medición manual y modelos de aprendizaje automático y profundo para comprender la variación morfológica floral en la colección de *Clitoria ternatea* de la Alianza de Bioversity International y el CIAT», en español e inglés, común al artículo del curso, al de CIAT y a la aplicación.
- **Sitio web en FastAPI** (precisión de F-43): portada con la flor en 3D por órganos, mapa de la colección, flujos de Archify y medición en vivo con los cuatro métodos; español e inglés.
- **Pendiente**: el recorrido del video.

## 2026-11-30 · Título del artículo y de la aplicación

- **Título** (F-56): «Medición manual y modelos de aprendizaje automático y profundo para comprender la variación morfológica floral en la colección de *Clitoria ternatea* de la Alianza de Bioversity International y el CIAT», en español e inglés, común al artículo del curso, al de CIAT y a la aplicación.
- **Aplicación**: sitio en FastAPI (`web/`): portada con la flor real en 3D, mapa de la colección, flujos de Archify y medición de una flor con los cuatro métodos y registro en vivo.

## 2026-11-30 · Notebook 5.2: demostración de inferencia

- **Script**: ``scripts/medir_flor.py`` mide una flor de principio a fin desde su RAW (escala, U-Net, extremo del pedúnculo automático, largo y ancho calibrados, color del pétalo y grupo de color), con figura (pedúnculo abajo) e informe.
- **Demostración**: CIAT32175 (IMG_0545), de prueba y típica: largo 57,7 mm (calibrador 54,0) y ancho 29,3 mm (calibrador 27,5), iguales al análisis; de 4 a 7 s en CPU.
- **Límite**: requiere el protocolo de captura (carta y cuadro de escala).
- **Siguiente**: aplicación de demostración en Streamlit, diapositivas (Claude Design), video, README con la declaración de uso de IA y ensayo.

## 2026-11-30 · Notebook 5.4: cifras clave

- **Generador**: seis bloques nuevos (SG, HP, TM, CR, PT, ES; 177 cifras) con el formato de ``generar_cifras_clave.py``; 367 cifras en total, sin errores ni identificadores movidos (precisión de F-21).
- **Estructura**: ARI y contribuciones guardados en ``estructura_resumen.csv``; por familias, imagen 55,5 %, manual 31,9 % y ResNet-50 12,6 % de la separación.
- **Siguiente**: demostración de inferencia (5.2), diapositivas, video y README.

## 2026-11-30 · Notebook 5.1: figuras definitivas y tablas

- **Organización**: tres destinos y dos idiomas por figura, catálogo único y copias con el nombre del marcador de Claude Design (precisión de F-26); guion en ``docs/guion_presentacion.md``.
- **Figuras y tablas**: acuerdo de la máscara, entrenamiento de la U-Net, calibración del tamaño (distribución acumulada del error, en lugar de cajas y quintiles, que se descartaron), color frente a la carta RHS, partes y estructura (variables que explican el 90 % de la separación, flores a escala); tablas de la búsqueda del Random Forest, la rejilla de la U-Net, el costo, el error frente al calibrador, el color y las partes.
- **Interpretación**: el tamaño manual aporta más que el de la imagen al árbol conjunto, por el diseño (peso por familia, redundancia) y porque el calibrador mide órganos que la foto no ve; la imagen reemplaza al calibrador en lo que ve, no en los órganos internos.
- **Incidencias de Git**: el 5.3 llegó a 189 MB por las salidas (se limpiaron); el commit 991f4f3 había subido el 4.0 incompleto (completado en 41e12f9); el 5.0 y el 5.3 se guardaron con sus celdas en 3f0f8d2.
- **Cifras**: registradas después en 5.4. **Pendiente**: diapositivas 01, 02 y 04; respaldo. P-26 abierta.

## 2026-11-30 · Notebook 5.3: animaciones de los métodos

- **Animaciones**: cinco por flor (clásico, Random Forest, U-Net, aprendizaje de la U-Net y SAM), con datos reales y los modelos guardados, para tres flores (violeta azulada, blanca y púrpura), todas con el pedúnculo abajo.
- **Estilo**: contorno con filo blanco en los pasos y fondo atenuado en el final, tras explorar tres estilos (precisión de F-26).
- **Organización**: las figuras de hiperparámetros pasan al 5.1.
- **Siguiente**: figuras definitivas y cifras (5.1) e inferencia (5.2).

## 2026-11-30 · Notebook 5.0: conjunto de datos, muestra y diccionario

- **Muestra**: cinco accesiones, una por clase de la estructura, con flores derechas y todas giradas con el pedúnculo abajo (precisión de F-43).
- **Documentación**: ``data/README.md`` (contenido y cómo obtener los datos completos) y ``docs/diccionario_datos.md``.
- **Siguiente**: animaciones de los métodos (5.3), figuras y cifras (5.1) e inferencia (5.2).

## 2026-11-29 · Notebook 4.2: tipos florales

- **Análisis**: F-54 en toda la colección y en las de color, con k-means, Ward y HDBSCAN, nulos, estabilidad de Hennig y variabilidad con la semilla.
- **Resultado**: tres tipos florales (blancas frente a color, blancas pequeñas y variedad de alas agrandadas) y el resto continuo; el encoder agrupa como las medidas manuales y ve las alas agrandadas que los rasgos de imagen no ven.
- **Estructura jerárquica**: el árbol de las tres familias juntas, cortado en 4 grupos, reproduce las cuatro clases (ARI 0,96): primero el color, después el tamaño o el ala.
- **Limitaciones**: el nulo barajado rompe las correlaciones (k-means corta el continuo); las decisiones en el límite dependen de la semilla.
- **Siguiente**: conjunto de datos (5.0), figuras y cifras (5.1), demostración de inferencia (5.2) y presentación.

## 2026-11-29 · Notebook 4.1: descriptores por accesión y diagnóstico de los encoders

- **Reorganización**: el 4.0 queda como exploración; los resultados válidos se rehacen en notebooks ejecutables (F-55). El nivel principal de F-54 pasa a toda la colección.
- **Tres familias de descriptores**: 6 rasgos de imagen, 12 descriptores manuales y las características de tres encoders; todo reproduce la exploración.
- **Encoders**: sensibles al giro; captan el color y el tamaño, no la forma fina; las redes preentrenadas miran las alas y el pétalo.
- **Registro**: Cortex XDR bloquea los bloques largos de PowerShell; el registro se hace desde Python.

## 2026-11-28 · Notebook 2.5: partes de la flor

- **Reglas de color**: bien en el pigmentado; mal en la zona clara (la mancha amarilla sale verde) y en el verde de las blancas (el crema sale verde).
- **Random Forest con la posición en la flor**: al nivel de las anotadoras en el pigmentado y la zona clara; la posición a lo largo del eje es el rasgo más importante; los errores, en los límites entre partes (F-53).
- **Curvas de aprendizaje** (exploratorio): más flores apenas mejoran; limita la convención de la mancha (P-25); entrenado solo con B, el modelo pinta un anillo violeta en las blancas trazadas por B, por una causa no determinada (P-25); el modelo final no lo hace.
- **Colección**: partes coherentes en una muestra sin referencia; proporciones estables y repetibles; un rasgo repetible puede estar sesgado.
- **Encoder**: características de ResNet-50, MobileNetV2 y un autoencoder extraídas durante la noche (F-50).
- **Siguiente**: estructura de la colección con rasgos a mano y encoders (4.0).

## 2026-11-28 · Notebook 3.2 (anexo): paleta de color

- **Método**: el de las paletas de la tabla de semillas, sin sus datos: vocabulario común de colores y paletas propias por accesión (F-52).
- **Resultado**: cuatro colores comunes (blanco crema, verde amarillento, violeta azulado claro y violeta oscuro), con proporciones robustas; el violeta claro es información nueva, independiente de las fracciones pigmentada y verde.
- **Para 4.0**: bloque de color con el color del pétalo y la paleta; sin las fracciones (precisión de F-50).
- **Para 2.5**: la fracción verde podría contar el pétalo crema como verde en las flores blancas.
- **Siguiente**: partes de la flor (2.5).

## 2026-11-28 · Notebook 3.2: color de la flor y códigos RHS

- **Color con los cuatro métodos**: reproducible desde la caché; independiente del método (ΔE2000 < 1 en el 99,7 % de las flores).
- **Robustez**: los 14 rasgos de color son robustos y más repetibles entre flores que el tamaño (precisión de F-47).
- **Familias**: dos familias por accesión (blancas y de color); dentro del color, un gradiente continuo de luminosidad.
- **Validación frente al RHS**: la imagen reproduce el grupo (blanco frente a color) y el orden de los números y letras de la carta (F-51).
- **Siguiente**: paleta de color por accesión (figura), partes de la flor (2.5) y estructura con encoder (4.0).

## 2026-11-28 · Notebook 0.5: inventario de color

- **Códigos RHS**: 24 códigos del estandarte; cinco números concentran casi todas las flores; 27 accesiones polimórficas.
- **Color**: reproducible exactamente desde la caché con las funciones del pipeline.
- **Alcance**: color (3.2) y partes (2.5) completos; estructura con encoder (F-50). Las familias de color se definen en el plan de 3.2.
- **Siguiente**: color con las cuatro máscaras, familias de color por accesión y validación frente al código RHS (3.2).

## 2026-11-28 · Notebook 3.3: máscara frente a descriptor

- **Plan**: fijado antes de calcular (F-49), con la referencia (50 flores), con el consenso (358 flores), dentro de cada flor y entre métodos.
- **Resultado**: las diferencias entre métodos vienen sobre todo de la convención de borde de SAM y, en menor medida, de la calidad de la máscara (Spearman de -0,15 a -0,30 dentro de cada método); la calidad de la máscara no predice el error frente al calibrador, que domina la medida manual.
- **Figuras**: guion de la presentación acordado (P04 a P16); borrador de P13.
- **Siguiente**: decidir el alcance del color (3.2) y las partes (2.5); estructura de la colección (4.0).

## 2026-11-28 · Notebook 3.4: robustez y comparabilidad de los rasgos

- **Pruebas de F-47**: estabilidad técnica, acuerdo entre métodos, invariancia, repetibilidad biológica (F-12) y validez, en 18 rasgos de tamaño, forma y Fourier.
- **Invariancia**: el ancho del estandarte se calcula ahora por intersección con el contorno (precisión de F-46).
- **Resultado**: tamaño y alargamiento robustos; la forma fina (Fourier, circularidad) depende del trazado del borde de cada método; la solidez es robusta con control de calidad de la máscara.
- **Siguiente**: máscara frente a descriptor (3.3), color (3.2) y estructura de la colección con los rasgos robustos (4.0).

## 2026-11-27 · Notebook 3.1: cierre

- **Pedúnculo**: la detección por tramo recto fallaba en flores de lado; nueva detección con esqueleto y color, revisada a la vista en 99 fotos y común a los cuatro métodos (precisión de F-46). Se corrigió y archivó una versión con IMG_0465 mal asignada.
- **Resultado**: los cuatro métodos son equivalentes frente al calibrador (diferencias < 0,09 mm en el largo y < 0,03 mm en el ancho, calibrados).
- **Repetibilidad**: en el largo la imagen distingue las accesiones mejor que el calibrador (ICC 0,53 frente a 0,37), también sin el efecto del día y con los cuatro métodos; en el ancho son equivalentes.
- **Diferencias grandes**: largo, sobre todo posibles errores del calibrador; ancho, sobre todo la variedad de alas agrandadas con las alas extendidas (precisión de F-35).
- **Siguiente**: robustez de los rasgos (3.4, F-47) y máscara frente a descriptor (3.3).

## 2026-11-27 · Notebook 3.1 (avance): tamaño frente al calibrador

- **Primera validación**: los cuatro métodos difieren entre sí en 0,1 a 0,3 mm, y del calibrador en 3 a 8 mm; el orden entre métodos dependía del signo del sesgo.
- **Definición de los rasgos**: el rectángulo de área mínima se orienta en diagonal y subestima el largo; nuevas definiciones por el protocolo del borrador anterior (F-46): largo sobre el eje anatómico y ancho en la parte más ancha del estandarte. El sesgo del largo pasa de -8 a -5 mm.
- **Diagnóstico del desfase**: no viene de la escala, del día, del tamaño ni de la segmentación; es estable entre accesiones y su causa queda abierta (P-24). En el largo, la imagen distingue las accesiones al menos tan bien como el calibrador.
- **Calibración**: razón con validación cruzada por accesión; dos resultados principales, sin calibrar (sesgo) y calibrado (reproducción del valor manual y comparación entre métodos) (F-48, decidida tras ver los resultados).
- **Criterio de robustez de los rasgos**: cinco pruebas fijadas antes de calcular (F-47).
- **Siguiente**: comparación entre métodos calibrada, diferencias grandes (F-35) y robustez de los rasgos (3.4).

## 2026-11-27 · Notebook 3.0: descriptores por método y correspondencia revisada

- **Descriptores**: los cuatro métodos con la misma geometría del clásico, por foto y por flor.
- **Tomas**: las fotos de un individuo son la misma flor fotografiada de nuevo (5 s entre fotos, IoU 0,985); la fusión de F-03 promedia todas las tomas (precisión de F-03).
- **Revisión**: agrupación verificada con un método independiente (110 de 126 accesiones coinciden) y 17 accesiones revisadas a la vista, con propuesta de IA confirmada por el autor; corrige dos emparejamientos y recupera pares (precisión de F-34).
- **Resultado**: 358 flores en el análisis principal; la medida varía unos 0,06 mm entre fotos de la misma flor, igual en los cuatro métodos.
- **Plan de 3.1**: fijado antes de comparar con el calibrador (F-45).
- **Siguiente**: tamaño frente al calibrador (3.1).

## 2026-11-27 · Notebook 2.4: evaluación de las máscaras y costos

- **Plan**: diseño de medidas repetidas fijado antes de ver resultados (F-44); 50 flores de 25 accesiones; IoU como variable principal.
- **Resultado**: SAM se parece más a la referencia (IoU 0,988, al nivel de las anotadoras); clásico, Random Forest y U-Net no se distinguen entre sí y dibujan la flor un 1,5 % más grande; en las colas, la U-Net y SAM son los más robustos.
- **Sensibilidad (post hoc)**: con 2 a 3 px de tolerancia de borde los cuatro métodos coinciden; la ventaja de SAM es sobre todo la convención del borde de la referencia (F-36).
- **Costos**: desarrollo, dependencias y cómputo de cada método (F-39).
- **Siguiente**: descriptores por método (3.0) y tamaño frente al calibrador (3.1), que deciden el borde correcto.

## 2026-11-28 · Notebook 2.2: U-Net MobileNetV2

- **GPU**: la NVIDIA MX550 rinde unas 100 veces por debajo de lo esperable; todo se entrenó en CPU (precisión de P-13).
- **Rejilla**: lr 0,001 y 8 épocas, elegidos frente al clásico con las 20 accesiones de validación; diferencias mínimas entre las dos tasas (precisión de F-37).
- **Modelos**: final y 5 pliegues por accesión; predicciones de las 804 fotos (fuera de pliegue y de prueba) en 13,5 h.
- **Resultado**: la U-Net se separa del clásico justo en sus casos difíciles (azules pálidas, sombra, bordes pálidos), donde a la vista tiene razón.
- **Hito H2**: máscaras de los cuatro métodos en las 804 fotos, con tiempos.
- **Siguiente**: evaluación de las máscaras frente a la referencia (2.4).

## 2026-11-27 · Notebook 1.3: control de las partes

- **Flores blancas**: las dos personas anotaron solo la mancha amarilla; se usan cuatro regiones (verde, mancha, pigmentado y pétalo sin pigmento), con 9 flores blancas elegidas a la vista (precisión de F-41).
- **Referencia**: 50 imágenes de etiquetas de partes y las 60 por persona; tablas de proporciones, acuerdo, flores blancas y leyenda.
- **Acuerdo entre personas**: alto en pétalo sin pigmento, verde y pigmentado (0,92 a 0,96); 0,70 en la mancha, en parte por una diferencia de definición (zonas crema junto a la quilla) que se declara.
- **Hito H1**: referencia de contorno y partes completa.
- **Siguiente**: U-Net en la GPU (2.2) y evaluación de las máscaras (2.4).

## 2026-11-27 · Notebook 1.2: control del contorno

- **Exportaciones**: contorno y partes de las dos personas exportados de Roboflow; Roboflow renombró las 10 imágenes de flores dobles del proyecto de A con el código de B, y se reasignan con el manifiesto.
- **Referencia**: 50 máscaras de contorno, de la persona principal de cada flor (precisión de F-36); corrigen al clásico en sus muescas, en las azules pálidas y en la sombra de las flores pálidas.
- **Acuerdo entre personas**: IoU mediano 0,989 y HD95 mediano 0,22 mm en las 10 flores dobles; techo optimista por la propuesta común de Smart Select.
- **Tiempos**: contorno 1,6 min por flor y partes 5,1, con dos correcciones de horas registradas (F-39).
- **Siguiente**: control de las partes (1.3) y U-Net en la GPU (2.2).

## 2026-11-27 · Notebook 2.3: SAM ViT-B

- **GPU**: PyTorch con CUDA 12.6 instalado sin cambiar las demás librerías; la NVIDIA MX550 (2 GB) funciona, pero SAM casi no se acelera en ella por falta de memoria, y se ejecutó en CPU (P-13, precisión de F-39).
- **Indicación**: recuadro del clásico + 25 px, punto en el centroide y candidata de mayor puntuación, fijados antes de ver la referencia (precisión de F-38).
- **Resultado**: máscaras de las 804 fotos, unos 10 s por foto en CPU; el borde queda unos 0,5 a 0,7 px por dentro del clásico en los tres grupos de color; el contorno es el más suave de los tres métodos.
- **Siguiente**: partes en Roboflow, control de la referencia (1.2, 1.3) y U-Net en la GPU (2.2).

## 2026-11-26 · Notebook 2.1: Random Forest por píxel

- **Pliegues**: 5 pliegues por accesión, estratificados por día y color, para todos los métodos entrenados (F-37).
- **Rasgos**: 31 por píxel (color, color suavizado, bordes, curvatura, distancia al fondo, luminosidad relativa y textura).
- **Búsqueda anidada**: 10 combinaciones con una submuestra de 500 píxeles por foto; la misma gana en los 5 pliegues; el mínimo de píxeles por hoja es lo que más importa (precisión de F-37).
- **Predicción**: las 804 fotos (fuera de pliegue y modelo final); reproduce al clásico, como se espera de un método que aprende de él.
- **Memoria**: el kernel acumuló memoria y el equipo se ralentizó; se reanudó tras reiniciarlo. Los tiempos se comparan con medianas.
- **Siguiente**: decidir el uso de la GPU (NVIDIA MX550) y seguir con SAM (2.3) y la U-Net (2.2).

## 2026-11-26 · Notebook 2.0: método clásico y entorno

- **Entorno**: librerías de la U-Net, SAM y COCO instaladas; pesos de SAM ViT-B en `models/sam/`, excluidos de Git.
- **Caché**: las 804 fotos decodificadas (`vis` y `lin` en la rejilla de trabajo); tiempo de decodificación por foto como costo común (F-39).
- **Clásico**: máscaras de las 804 fotos regeneradas desde la caché, con tiempos de segmentación y de halo; reproducen las vigentes salvo diferencias por debajo del 1 % del área en las flores refinadas con GrabCut, que no es determinista (precisión de F-38).
- **Tiempos**: por ahora, los de las ejecuciones completas con el equipo en uso (precisión de F-39).
- **Anotación**: contorno de A exportado y validado (1.2-C01); partes en curso.
- **Siguiente**: notebook 2.1, Random Forest por píxel.

## 2026-11-25 · Propuesta acordada y documentación

- **Propuesta**: tres objetivos con alcance del curso extraído del producto para CIAT (F-42); referencia asistida (F-36); partición híbrida con validación cruzada y búsqueda de hiperparámetros (F-37); métodos: clásico, Random Forest, U-Net MobileNetV2 y SAM ViT-B (F-38); costo (F-39); color RHS (F-40); partes (F-41); estructura del repositorio (F-43).
- **Validación**: alas agrandadas en el análisis principal (precisión de F-32); diferencias grandes descritas, no excluidas (F-35); IMG_8646 con escala inferida (precisión de F-29).
- **Documentos**: propuesta, estructura, estado, guía de anotación v2, flujo de trabajo y esqueleto del README.
- **Siguiente**: notebook 0.5 (inventario de color), entorno (2.0) y prueba piloto de anotación.

## 2026-11-25 · Notebook 0.4: correspondencia entre fotos y medidas manuales

- **Emparejamiento**: por orden de captura en los tres órganos, con criterio y confianza sin usar los valores medidos (F-34, sustituye a F-13).
- **Correspondencia**: clara en flor en todos los días; débil en vaina y hoja, sin un orden alternativo y sin que la explique el parecido entre órganos.
- **Acotación**: emparejamiento por similitud como cota del error individual; distribuciones dentro de la accesión desplazadas en bloque con la misma dispersión, salvo el largo de flor.
- **Producto**: `mediciones_manuales_con_fotos.xlsx`.
- **Pendiente**: RAW de IMG_8553.

## 2026-11-24 · Notebook 0.3: validación y repetibilidad

- **Cifras**: `RP-01` a `RP-26` y `VA-01` a `VA-56` verificadas contra sus fuentes; método de repetibilidad localizado (notebook 09, celda 16) y precisado en F-12.
- **Validación**: sin las accesiones elegidas con el instrumento y con errores absolutos (F-30, `VA-57` a `VA-84`); validaciones principales sin la variedad de alas agrandadas y sin el lote erróneo del calibrador (F-32, `VA-85` a `VA-122`).
- **Calibrador**: en el ancho de vaina de varias accesiones registró aproximadamente la mitad del ancho real, demostrado con una medida independiente (P-23); hoja y vaina se midieron en milímetros enteros.
- **Repetibilidad**: imagen comparable o mejor que el calibrador en todos los rasgos sin el lote erróneo; ruido técnico de la imagen despreciable.
- **Fourier**: el signo de b y c es azar de colocación (precisión de F-07); amplitudes en el objetivo 3 (F-31).
- **Preguntas**: P-01 (hoja), P-20 (alas agrandadas por fenotipo), P-22 (folíolos).
- **Figura**: P03, calidad de la medida.
- **Siguiente**: cierre de la etapa 0.

## 2026-11-24 · Notebook 0.2: calidad de imagen y características

- **Cifras**: las 20 cifras de color y halo (`CL-*`, `HA-*`) coinciden con sus fuentes.
- **Sesiones**: fechas de captura tomadas de los CR3; vainas y hojas en 5 días, flores en 6; cada accesión en un solo día; en flor, febrero normalizado con el fondo y marzo con la carta (P-04 resuelta). Partición por accesión estratificada por día y color (F-27).
- **Limpieza**: REP5 con la foto de la REP1 en 4 accesiones (P-21, F-28); una escala mal detectada, `IMG_8646` (F-29); regla de fusión de tomas en el notebook 09, celda 15, con cinco pasos (P-03, precisión de F-03).
- **Características**: inventario por órgano y familia, verificado contra `RP-01` a `RP-05`.
- **Figuras**: P02 (escala por sesión); rótulos y pies en inglés (F-26).
- **Siguiente**: notebook 0.3, validación y repetibilidad.

## 2026-11-24 · Notebook 0.1: colección y datos

- **Cifras**: las 21 cifras de colección y cobertura (`CO-01` a `CO-03`, `CB-01` a `CB-18`) coinciden con sus tablas de origen (0.1-C01).
- **Conjunto balanceado**: toma *hasta* 5 vainas, 5 hojas y 3 flores por accesión; en vaina y hoja coincide con todos los individuos (precisión de F-04).
- **Sin datos genéticos**: las tablas que usa el artículo están limpias por nombre y por valor; el linaje y los grupos R1 a R6 solo están en `results/tables/ml/` (F-24, P-10).
- **Contraste del objetivo 3**: país y región (P-19), grupos de color de F-10, y estado biológico y elevación del pasaporte (F-25). Los morfotipos fenotípicos quedan pendientes (P-20).
- **Figuras**: estilo único con normas de presentación, IEEE, APA y Frontiers (F-26); figura P01 y catálogo de figuras versionado.
- **Registro**: precisiones en F-02, F-04, F-10, F-12, F-14 y F-16; P-08 ampliada.
- **Pendiente**: regenerar `cifras_clave.csv`, porque su columna `commit` no corresponde al código que lo generó.
- **Siguiente**: notebook 0.2, calidad de imagen.

## 2026-11-24 · Reorganización del proyecto

- **Respaldo**: los repositorios de fenotipado y de genética se migraron a la cuenta `jestebanpenafiel`, con su historia completa; la cuenta anterior se eliminó (F-19).
- **Git**: se versionan código, documentos y tablas de resultados (F-18).
- **Archivo**: 24 archivos superados y una copia redundante de máscaras pasaron a `_archivo/`, con manifiesto (F-20). Ninguna copia `antes_*` guardaba el estado previo.
- **Cifras**: se creó `scripts/generar_cifras_clave.py` (F-21). Primer cálculo de Bland-Altman y concordancia de Lin (`VA-*`).
- **Repetibilidad**: criterio en tres niveles (F-12). La mayoría de los rasgos no útiles son coeficientes de Fourier (`RP-07`, `RP-12`).
- **Documentos base**: `ESTADO.md`, `decisiones.md`, `preguntas_abiertas.md`, `propuesta_articulo.md` y `estructura_proyecto.md`.
- **Producto**: el artículo de la asignatura desarrolla la propuesta completa con alcance acotado (F-22).
- **Estructura**: serie nueva de notebooks numerados por etapas (F-23).
- **Siguiente**: notebooks 0.1 a 0.3 de recapitulación, y en paralelo la partición (1.0) para empezar a anotar.
