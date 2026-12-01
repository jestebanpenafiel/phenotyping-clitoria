# Preguntas abiertas — Fenotipado de *Clitoria ternatea*

Lo que todavía no sabemos, no hemos verificado o no hemos decidido. Cada pregunta dice por qué importa y cómo se resolvería.

**Reglas**

- Los códigos `P-xx` no se reutilizan.
- Cuando una pregunta se resuelve, pasa a la sección **Resueltas** con la fecha, la respuesta y, si genera una decisión, su código `F-xx` en `docs/decisiones.md`.
- Las cifras se citan por su identificador en `docs/cifras_clave.csv`.

---

## 1. Datos y medición

### P-01 · ¿Cómo se midió cada órgano con el calibrador?
- **Pregunta**: ¿el largo de hoja incluye el peciolo? ¿El largo de vaina incluye el pico y el pedúnculo? ¿En qué posición se midió el largo de la flor?
- **Por qué importa**: la imagen ordena las accesiones casi igual que el calibrador, pero mide sistemáticamente menos en el largo de hoja (`VA-28`) y de flor (`VA-44`), con una concordancia baja en flor (`VA-48`). Ese patrón apunta a una diferencia de definición, no a un error de medida. Sin saber la definición, la validación no se puede interpretar del todo.
- **Respuesta parcial (2026-11-24)**: el calibrador midió la hoja **con peciolo**, la vaina **con pico** y la flor **con pedúnculo**.
- **Lo que falta**: comprobar qué incluye la medida de imagen. Si en las fotos el peciolo o el pedúnculo quedaron cortados, o la máscara no los recoge, eso explicaría que la imagen mida menos en hoja y flor. Se comprueba revisando máscaras.
- **Hoja (2026-11-24)**: la imagen recoge la lámina y parte del peciolo: frente al largo manual sin peciolo, el sesgo cambia de signo, y la diferencia entre imagen y calibrador se relaciona con la longitud del peciolo. Probablemente la segmentación pierde la parte más fina del peciolo; falta confirmarlo en las máscaras. En vaina, el calibrador mide el ancho máximo (P-23). Evidencia: notebook `0.3-jep-validacion-repetibilidad`, celdas 0.3-C17 y 0.3-C29.

- **Ancho de flor (2026-11-27)**: el calibrador midió el ancho en la parte más ancha del estandarte (dato del autor). La imagen lo reproduce con la cuerda más ancha perpendicular al eje en la mitad distal (F-46).
- **Flor (2026-11-27)**: según el Cuadro 1 del borrador anterior, el largo de la flor se midió desde el pedúnculo hasta la punta del estandarte, y el ancho en la sección más ancha del estandarte; la imagen lo reproduce con F-46. Queda abierto el estado de la flor al medirla (P-24).
### P-05 · ¿Dónde está la tabla de equivalencias RHS a CIELAB?
- **Pregunta**: un registro dice que los valores CIELAB publicados de la carta RHS no bastaron y que se construyó una tabla propia con fotos del proyecto. No se ha localizado el archivo.
- **Por qué importa**: es la referencia para traducir el color medido a códigos RHS.
- **Cómo se resuelve**: buscar el archivo; si no existe, decidir qué referencia usar.

- **Nota (2026-11-25)**: la clasificación por grupos RHS (F-40) compara clases y no convierte a CIELAB, así que no depende de esta tabla.
### P-06 · ¿Las celdas en error de los notebooks son inofensivas?
- **Pregunta**: los notebooks 01, 03, 04, 05, 07, 09 y 10 quedaron guardados con alguna celda en error.
- **Por qué importa**: una celda en error puede significar que una tabla vigente se generó sin un paso.
- **Cómo se resuelve**: revisar cada celda y anotar si es una prueba descartada o un paso del flujo.

- **Nota (2026-11-25)**: pospuesta hasta después de la entrega del 2 de diciembre; la serie `articulo/` es el flujo reproducible del repositorio (F-43).
---

## 2. Respaldo y organización

### P-07 · ¿Dónde se respaldan las fotos, las máscaras y las figuras?
- **Pregunta**: unos 64 GB que Git no guarda viven solo en el disco D:.
- **Por qué importa**: es el único riesgo de pérdida irrecuperable del proyecto.
- **Cómo se resuelve**: disco externo u OneDrive, cuando haya un medio disponible.
- **Relacionada con**: F-18.

### P-08 · ¿`results/tablas` o `results/tables`? ¿`results/figuras` o `results/figures`?
- **Pregunta**: hay dos pares de carpetas con el mismo propósito. `results/tablas` solo contiene `metano_anio/replicas_tecnicas_laboratorio.xlsx`; `results/figures` está vacía y `results/figuras` está en uso (comprobado el 2026-11-24).
- **Por qué importa**: dos carpetas con el mismo propósito invitan a perder archivos.
- **Cómo se resuelve**: comprobar que ningún script ni notebook escribe en `results/tablas` ni en `results/figures`; mover el archivo de metano a su ubicación correcta y archivar ambas carpetas según F-20.

---

## 3. Relación con el proyecto genético

### P-09 · ¿Qué versión del paquete genético está vigente?
- **Pregunta**: `grupos_redundancia.csv` existe en tres versiones: la de octubre en `results/integracion_morfologia` del proyecto genético, y la de noviembre en `data/external/dartseq` de este proyecto y en las copias para Claude. Además, el proyecto genético añadió en noviembre un módulo de redundancia con réplicas (081) y un documento de contexto nuevo.
- **Por qué importa**: el producto de integración con la genómica debe usar una sola versión, declarada.
- **Cómo se resuelve**: confirmarlo en el proyecto genético y actualizar `data/external/dartseq`.
- **Estado (2026-11-24)**: en pausa. El proyecto genético sigue explorando en R; la prioridad es el producto de fenotipado.

### P-10 · ¿Debe este proyecto leer archivos del proyecto genético por ruta?
- **Pregunta**: el notebook 10 lee `accesiones_genetica.csv` y las matrices de distancia directamente desde `D:\Dartseq clitoria`.
- **Por qué importa**: si el otro proyecto cambia o se mueve, este deja de funcionar, y no queda registro de qué versión se usó.
- **Cómo se resuelve**: copiar esos archivos a `data/external/dartseq` con su fecha de origen.
- **Otros casos (2026-11-24)**: `data/interim/cnn_flores_224/etiquetas.csv` tiene una columna `linaje`, y `results/tables/ml/` contiene SNP filtrados (`GP01_snp_filtrado.csv`), predicción genómica (`GP02_prediccion_genomica.csv`) y un conjunto de modelo con linaje y grupos de redundancia (`M01_datos.csv`), probablemente del notebook 11. Son datos genéticos dentro del repositorio de fenotipado y versionados en Git. No afectan al artículo mientras rija F-24.

### P-11 · ¿La selección de 40 rasgos sigue siendo válida?
- **Pregunta**: se hizo con el criterio binario de repetibilidad, que F-12 reemplazó.
- **Por qué importa**: rasgos con cautela, como el área de vaina, quedaron fuera.
- **Cómo se resuelve**: repetir la selección con los tres niveles de F-12 y comparar.
- **Relacionada con**: F-12, F-14.

---

## 4. Producto y recursos

### P-19 · ¿Cómo se agrupan los países de origen en regiones para el objetivo 3?
- **Pregunta**: qué regiones usar y cómo tratar las accesiones sin país de origen.
- **Por qué importa**: solo `CO-02` de `CO-01` accesiones tienen país, repartidas en `CO-03` países, y muchos países tienen una sola accesión; el contraste por país casi no tiene potencia.
- **Cómo se resuelve**: definir la agrupación antes de ver los resultados de la etapa 4 y registrarla como decisión.
- **Relacionada con**: F-25.

- **Respuesta (2026-11-28, antes de agrupar)**: regiones por continente: América (COL, MEX, ATG, DOM, BRA, PER, KNA, BLZ, GTM; 22 accesiones con flor), Asia (THA, VNM; 8) y África (KEN; 4). Solo 34 de las 126 accesiones con flor tienen pasaporte; el contraste por región es exploratorio y las accesiones sin país no entran en él. Decisión en F-50.
### P-20 · ¿Cómo se definen morfotipos fenotípicos?
- **Pregunta**: qué criterio solo fenotípico define morfotipos (por ejemplo, la variedad de alas agrandadas, F-16), sin usar los grupos de redundancia genética.
- **Por qué importa**: el objetivo 3 los necesita como factor de contraste; los grupos R1 a R6 son genéticos (F-24).
- **Cuándo**: al agrupar accesiones (etapa 4) o en el artículo para CIAT.
- **Relacionada con**: F-24, F-25.
- **Respuesta parcial (2026-11-24)**: la variedad de alas agrandadas (F-16) se puede definir solo por fenotipo: ancho de ala del calibrador mayor que el doble de la mediana de la colección, con un hueco natural entre las accesiones que lo cumplen (`VA-85`) y las demás. Es un primer morfotipo fenotípico; falta decidir si entra como factor de contraste en el objetivo 3 (F-25). Evidencia: `0.3-jep-validacion-repetibilidad`, celdas 0.3-C24 y 0.3-C25.

- **Precisión (2026-11-29, 4.2)**: en toda la colección aparece un segundo morfotipo fenotípico, las blancas pequeñas (5 o 6 accesiones; flores pequeñas en todos sus órganos), sin color y con los descriptores manuales, firme en todas las semillas; la variedad de alas agrandadas se mantiene como tipo dentro de las flores de color, con estabilidad en el límite. La colección tiene una estructura jerárquica de dos niveles: color, y después tamaño o ala. Ambos morfotipos se definen solo con fenotipo (F-24).
### P-22 · ¿Puede la imagen contar los folíolos?
- **Pregunta**: el conteo de folíolos de la imagen (`n_foliolos`) no concuerda con el del calibrador: subestima y apenas se correlaciona, probablemente porque los folíolos que se tocan se unen en la máscara.
- **Por qué importa**: el número de folíolos es un descriptor de la colección que hoy no se obtiene de la imagen.
- **Cómo se resuelve**: separar los folíolos en la máscara (por ejemplo, por su esqueleto o por distancia) o con un detector; queda para el artículo para CIAT.
- **Evidencia**: notebook `0.3-jep-validacion-repetibilidad`, celda 0.3-C17.

---

## 5. Insumos externos pendientes

### P-15 · Análisis de semillas
- **Pregunta**: qué contiene el análisis de semillas de Miguel: medidas, resultados de imagen o ambos, y cuántas accesiones cubre.
- **Estado**: a la espera de que llegue.

### P-16 · Imágenes de Genesys
- **Pregunta**: cobertura, resolución y condiciones de uso de las fotos de semillas y de las 25 fotos de flor en campo.

### P-17 · Unidades y categorías de los datos de metano
- **Pregunta**: el diccionario de `fenotipos_metano_composicion` marca varias unidades como "por confirmar", y falta el significado de las categorías funcionales (1a, 1b, 2 y 4).
- **Cómo se resuelve**: el proyecto que generó esos datos.

---

### P-24 · ¿En qué estado estaba la flor al medirla con el calibrador?
- **Pregunta**: ¿se cortó o acortó el pedúnculo entre la medida y la foto? ¿Se midió el estandarte sin aplanar, con su curvatura natural?
- **Por qué importa**: con las definiciones de F-46, el calibrador sigue midiendo de 3 a 10 mm más de largo y varios mm menos de ancho que la imagen en muchas flores, con la flor bien segmentada y el eje bien detectado. Ninguna definición de la imagen corrige una diferencia en el estado de la flor; sin saberlo, el acuerdo absoluto no se puede interpretar del todo.
- **Cómo se resuelve**: preguntar a quien hizo la medición en campo; si no se sabe, declararlo como limitación y apoyar las conclusiones en la correlación y en la comparación entre métodos, que no dependen del sesgo.
- **Evidencia**: notebook ``3.1-jep-tamano-calibrador``, celdas 3.1-C02a y 3.1-C02b.
- **Relacionada con**: P-01, F-46.

- **Diagnóstico (2026-11-27)**: el desfase no viene de la imagen: no se relaciona con la escala de la foto (Spearman 0,07) ni con el día (razón del largo de 0,90 a 0,93 en los seis días) ni con el tamaño de la flor; la segmentación coincide con la referencia trazada a mano; la escala se verificó de forma independiente en vaina (P-23). El desfase es estable entre accesiones (una razón estimada en unas accesiones lo elimina en otras; F-48). En el largo, el calibrador tiene al menos tanto error aleatorio como la imagen: ICC entre flores de una accesión 0,37 frente a 0,50 (diferencia +0,14, IC 95 % 0,00 a 0,25); en el ancho son equivalentes (+0,02, IC -0,08 a 0,12). Una prueba con el largo del pedúnculo visible fue inconclusa (medida aproximada mal definida por las bractéolas). Evidencia: 3.1-C06 a C08. El experimento de calibración con flores frescas (fotografiar y medir con el protocolo, con un objeto de tamaño conocido) no es posible antes de la entrega y queda para el artículo para CIAT.
- **ICC con la versión 2 (2026-11-27)**: con la definición corregida del largo (F-46), la imagen distingue las accesiones mejor que el calibrador: ICC 0,53 frente a 0,37, diferencia +0,17 (IC 95 % 0,03 a 0,27); también sin el efecto del día de fotografía (+0,18, IC 0,04 a 0,29), con los cuatro métodos (límite inferior de 0,01 a 0,03) y con la media de las fotos; con el rectángulo la ventaja era menor (+0,13, IC -0,01 a 0,25). En el ancho son equivalentes en todas las variantes (con el rectángulo, ICC de la imagen 0,59 frente a 0,56 con el estandarte). El ICC de cada instrumento no depende del emparejamiento (`icc_imagen_calibrador.csv`; 3.1-C18 y C19).
### P-25 · ¿Qué convenciones de anotación de las partes se usan en la referencia?
- **Pregunta**: las dos anotadoras trazaron la mancha central (zona clara) de forma distinta (IoU 0,70 entre ellas). Los modelos de partes, incluso el entrenado solo con la anotadora B, coinciden más con la convención de A (flores dobles: 0,72 a 0,76 frente a 0,65 a 0,69), que parece más consistente con el color y la posición. Además, un modelo entrenado solo con B pinta un anillo violeta en las flores blancas trazadas por B (no en las de A), aunque ninguna referencia blanca tiene pigmentado y los contornos de B no son más amplios que los de A; causa no determinada.
- **Por qué importa**: el techo de la zona clara, y con él el acuerdo del Random Forest, lo limita la convención, no la cantidad de flores (la curva de aprendizaje se aplana desde 20 flores; F-53).
- **Cómo se resuelve**: escribir en la guía una definición operativa de la mancha y del margen del pétalo (siguiendo la convención de A), comparar los contornos de las dos anotadoras en las flores blancas, rehacer las flores de B y medir de nuevo el techo y el acuerdo; para el artículo de CIAT.
- **Evidencia**: notebook ``2.5-jep-partes-flor``, celdas 2.5-C03 y 2.5-C04e a C04k.

### P-26 · ¿Por qué la imagen estandarizada de CIAT32209 se ve defectuosa?
- **Pregunta**: la imagen que recibieron los encoders para CIAT32209 (IMG_0730) se ve grisácea y con bordes irregulares, pero el control de calidad de las máscaras (3.4) no la marca como defectuosa.
- **Por qué importa**: esa imagen alimentó las características de ResNet-50, MobileNetV2 y el autoencoder del objetivo 3; si el control no la detectó, puede haber otras.
- **Cómo se resuelve**: revisar su máscara de consenso y su imagen estandarizada; buscar otras con un criterio sobre la propia imagen (fracción de fondo gris dentro de la silueta); repetir el análisis de 4.2 sin ellas como sensibilidad.
- **Efecto esperado**: pequeño (una accesión de 126; la estructura se sostiene con las tres familias). Detectada en 5.1-C20h, al elegir las flores de la figura P12.

## Resueltas

### P-23 · ¿Qué midió el calibrador como ancho de vaina? — resuelta 2026-11-24
- **Hallazgo**: varias accesiones de la serie CIAT32164 a CIAT32211 tienen un ancho de vaina del calibrador muy por debajo del que muestran sus fotos.
- **Respuesta**: una medida independiente del ancho (color verde de la vaina, con la escala del cuadro de 2 cm) coincide con el calibrador en el resto de la colección, pero en las accesiones de `exclusiones_calibrador.csv` (`VA-86`) el calibrador registra aproximadamente la mitad del ancho real en dos o más repeticiones, probablemente el grosor de la vaina. El problema es de esas accesiones, no de todo el surco 16. El calibrador de hoja y vaina se registró en milímetros enteros. La limpieza de F-11 no lo detectó porque cada valor, por separado, es plausible.
- **Consecuencias**: F-32. El calibrador mide el ancho máximo de la vaina. La repetibilidad del calibrador en el ancho de vaina estaba inflada por este lote; sin él, imagen y calibrador son comparables (`ancho_vaina_escenarios.csv`).
- **Evidencia**: notebook `0.3-jep-validacion-repetibilidad`, celdas 0.3-C23 a 0.3-C31; tablas `ancho_independiente_vainas.csv`, `exclusiones_calibrador.csv` y `ancho_vaina_escenarios.csv`.

### P-03 · ¿Dónde se fusionan las tomas repetidas de flor? — resuelta 2026-11-24
- **Respuesta**: en `notebooks/09_correcciones_y_balance.ipynb`, celda 15 ("CELDA L — Balance definitivo"), que define las reglas y las decisiones por accesión (`DECISIONES`). La celda 14 genera las fichas de decisión. Según su mensaje final, la celda 30 guarda `individuos_flor.csv` y `balanceado_flor.csv`, y la celda 31 les añade los coeficientes de Fourier anclados (F-07).
- **Hallazgos**: la regla aplicada tiene cinco pasos, no uno (precisión de F-03). Los individuos son coherentes: todas sus tomas son de una accesión y un día, casi siempre consecutivas. Los dos individuos con 15 tomas son una sola flor cada uno. Las 10 fotos que no están en ningún individuo son flores descartadas por decisión documentada: por el instrumento en CIAT32197 y CIAT32208, que salen de la validación; al azar entre tres candidatas en CIAT772; y por los pasos 4 o 5 en CIAT32191.
- **Evidencia**: notebook `0.2-jep-calidad-imagen`, celdas 0.2-C10 a 0.2-C12.
### P-21 · ¿Qué hacer con las fotos asignadas a dos repeticiones? — resuelta 2026-11-24
- **Hallazgo**: en una accesión de vaina (CIAT22450) y tres de hoja (CIAT7883, CIAT9343, CIAT22624), la misma foto figura como REP1 y como REP5, con la misma escala y la misma área.
- **Respuesta**: en los cuatro casos la foto compartida es la primera de la secuencia; las REP2 a REP4 son las tres fotos siguientes y no queda ninguna foto sin usar después de la REP4. La REP5 no se fotografió y recibió la foto de la REP1. En CIAT22624 hay dos fotos sin usar (`IMG_9001`, `IMG_9002`), tomadas siete minutos antes de la REP1, que no pueden ser la REP5.
- **Decisión**: F-28.
- **Evidencia**: notebook `0.2-jep-calidad-imagen`, celdas 0.2-C07 y 0.2-C08.
### P-04 · ¿Cuántas sesiones o días de fotografía hubo? — resuelta 2026-11-24
- **Respuesta**: vainas y hojas se fotografiaron en 5 días (16, 17, 18, 19 y 23 de febrero de 2026) y flores en 6 (23 a 26 de febrero, 17 y 18 de marzo). Cada accesión se fotografió en un solo día por órgano, salvo una accesión de hoja. En flor, todas las fotos de febrero se normalizaron con el fondo y todas las de marzo con la carta.
- **Método**: fecha de modificación de cada CR3, validada contra la fecha EXIF de su JPG (diferencia de 1 a 3 s en los 2 338 pares). Notebook `0.2-jep-calidad-imagen`, celdas 0.2-C04 a 0.2-C06; tabla `results/tables/articulo/0.2-jep-calidad-imagen/sesiones_fotos.csv`.
- **Consecuencia**: la accesión está anidada en el día. La partición se decide en F-27.
### P-12 · ¿Cuál es el producto robusto? — resuelta 2026-11-24
- **Respuesta**: la propuesta "From calipers to neural networks" (`docs/propuesta_articulo.md`), desarrollada primero con alcance acotado para la asignatura y después completa para CIAT.
- **Decisión**: F-22.

### P-02 · ¿Qué son los 816 JPG de la carpeta `flores/`? — resuelta 2026-11-24
- **Respuesta**: la cámara guardaba cada foto en RAW y en JPG a la vez; son esos JPG. El registro de 229 flores con JPG se refería, probablemente, a una copia parcial en OneDrive.
- **Consecuencia**: los JPG están procesados por la cámara. Sirven para segmentar o entrenar modelos; el color se sigue midiendo en los RAW (F-02, F-09).

### P-13 · ¿Con qué recursos se cuenta? — resuelta 2026-11-24
- **Respuesta**: hay una segunda persona que podría anotar máscaras de referencia. No hay GPU disponible.
- **Consecuencia**: es viable extraer representaciones con redes ya entrenadas en CPU; entrenar o ajustar redes requeriría un servicio externo, con permiso para subir las imágenes.

- **Precisión (2026-11-27)**: el equipo tiene una GPU NVIDIA GeForce MX550 de 2 GB, utilizable con PyTorch 2.11 y CUDA 12.6 (controlador 538.78). Sirve para la U-Net; para SAM ViT-B la memoria no alcanza y no acelera (notebook 2.3, celda 2.3-C01).
- **Precisión (2026-11-28)**: en la práctica, la GPU rinde unas 100 veces por debajo de lo esperable (0,17 TFLOPS en fp16, menos que la CPU), probablemente por la gestión de energía del portátil; la U-Net se entrenó en CPU (notebook 2.2, celdas 2.2-C01 y 2.2-C02).
### P-14 · ¿En qué estado está el borrador de artículo anterior? — resuelta 2026-11-24
- **Respuesta**: el borrador en plantilla MDPI ("Image-based phenomics and classical morphology...") fue un trabajo de curso y no se envió.
- **Consecuencia**: no hay riesgo de solapamiento con un artículo enviado; su introducción y metodología se pueden reutilizar.
