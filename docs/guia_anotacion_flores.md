# Guía de anotación de máscaras de flor

*Proyecto: caracterización por imagen de la colección de* Clitoria ternatea *(CIAT). Versión 1, 2026-11-25. Decisión de diseño: F-33.*

## 1. Para qué sirven estas máscaras

Vamos a comparar varios métodos automáticos que separan la flor del fondo en una foto (segmentación). Para saber cuál lo hace mejor necesitamos una **referencia hecha a mano**: el contorno exacto de cada flor, trazado por una persona con cuidado.

Esa referencia solo vale si es **independiente de los métodos que se van a evaluar**. Por eso cada flor se anota desde cero, sin ayudas automáticas y sin mirar ningún resultado previo.

Hay dos personas anotadoras, **A** y **B**. Cada una tiene su propio proyecto en Roboflow con sus imágenes. Diez flores aparecen en los dos proyectos con códigos distintos: sirven para medir cuánto difieren dos personas al anotar la misma flor, que es el límite de precisión al que puede aspirar cualquier método. Por eso es tan importante que cada persona trabaje sola.

## 2. Reglas de independencia

Estas reglas no son opcionales: si se rompe alguna, la anotación de esa flor no sirve.

1. **No uses ninguna herramienta de anotación asistida.** Nada de polígono inteligente (*Smart Polygon*), asistente de etiquetado (*Label Assist*), autoetiquetado, modelos preentrenados ni cualquier función con un nombre parecido que dibuje o sugiera el contorno por ti. Uno de los métodos que se comparan es un modelo de ese tipo (SAM); si la referencia se hace con su ayuda, la comparación queda sesgada. **Usa solo la herramienta de polígono manual.**
2. **No mires el proyecto de la otra persona** ni comentes con ella cómo resolviste una flor concreta. Si tienes dudas generales, pregúntale al responsable del proyecto.
3. **No busques la accesión ni la foto original.** Los nombres de las imágenes (A01, B07…) son anónimos a propósito.
4. **No mires máscaras, figuras ni resultados del proyecto** mientras anotas.

## 3. Preparación en Roboflow

Esto lo hace el responsable antes de que empieces; compruébalo al entrar.

1. El espacio de trabajo es **privado**, y en la configuración de proyectos está desactivada la opción **"Data Licensing and Model Training"**.
2. Tu proyecto es de tipo **segmentación de instancias** (*Instance Segmentation*) y tiene **una sola clase: `flower`**.
3. Las imágenes se subieron **tal cual**, sin redimensionar ni recortar. Cada imagen es un recorte cuadrado alrededor de una flor; puede verse también parte de la etiqueta, de la carta de color o del cuadro blanco de escala.

## 4. Qué es flor y qué no

La regla general: **la flor es todo el órgano tal como está sobre el fondo, con su silueta exterior completa.** Es la misma definición que se usó al medir las flores con calibrador.

**Sí es flor:**

- **Todos los pétalos:** el estandarte (el pétalo grande), las alas y la quilla, aunque estén doblados, arrugados o abiertos.
- **El cáliz:** la parte verde en la base de la flor.
- **El pedúnculo completo,** hasta su extremo cortado, aunque sea fino, verde pálido o marrón y tenga poco contraste con el fondo. Es la parte que más fácilmente se pierde; síguelo con cuidado hasta el final.
- **Los bordes finos y translúcidos de los pétalos blancos o pálidos,** aunque a través de ellos se vea un poco el gris del fondo. Si el borde del pétalo está ahí, es flor.
- **Las alas abiertas y grandes** de algunas flores: forman parte de la silueta.
- **Los huecos cerrados por pétalos** por los que se ve el fondo: cuentan como flor, porque la flor se mide por su silueta exterior. No dejes agujeros.

**No es flor:**

- **La sombra.** Alrededor de muchas flores, sobre todo las blancas y pálidas, hay una franja gris algo más oscura que el fondo, sin color propio. Eso es sombra: queda fuera. Pista: la sombra es más oscura que el fondo y gris; el pétalo tiene color (aunque sea muy claro) o textura, o es más claro que el fondo.
- La etiqueta, la carta de color, el cuadro blanco, el polvo, el polen suelto y cualquier resto que no esté unido a la flor.
- Fragmentos sueltos claramente separados de la flor. Si un trozo de pétalo está desprendido pero es evidente que pertenece a esta flor y está junto a ella, inclúyelo como un polígono más de la misma flor.

## 5. Cómo trazar el contorno

1. **Mira primero la flor entera** y localiza sus partes difíciles: el extremo del pedúnculo, los bordes translúcidos, la sombra.
2. **Amplía la imagen** (200 % o más) para trazar los bordes. El contorno se dibuja sobre el límite real entre flor y fondo: el primer píxel que ya parece fondo queda fuera.
3. **Pon vértices densos en las curvas y los entrantes** (cada pocos píxeles) y más espaciados en los tramos rectos. No simplifiques el contorno: las ondulaciones del borde de los pétalos importan.
4. **En el pedúnculo,** sigue los dos lados hasta el extremo, aunque sea muy fino.
5. **Una flor, un objeto `flower`.** Si hace falta más de un polígono (un trozo de pétalo desprendido), usa la misma clase.
6. **Revisa al final con la imagen completa a la vista:** ¿falta algún pétalo, el pedúnculo llega hasta el final, la sombra quedó fuera?

Cuenta con unos **10 a 15 minutos por flor.** Es mejor hacer pausas que trazar con prisa: la calidad del borde es lo que se mide.

## 6. Casos difíciles

| Caso | Qué hacer |
|---|---|
| Flor blanca o crema sobre fondo gris | Amplía mucho. El borde del pétalo suele verse como una línea muy fina un poco más clara o con textura; inclúyelo. La franja gris más oscura que hay por fuera es sombra. |
| Pétalo translúcido que deja ver el fondo | Sigue siendo pétalo: el contorno va por su borde exterior, no por donde deja de verse el fondo. |
| Pedúnculo de poco contraste | Síguelo hasta el extremo cortado. Si no estás segura o seguro de dónde termina, anota la duda en tu registro. |
| Alas muy grandes o abiertas | Forman parte de la flor; incluye toda la silueta. |
| Pétalos superpuestos o doblados | Solo importa la silueta exterior de todo el conjunto. |
| Zona que no sabes si es flor o sombra | Decide con la regla de la sección 4 y anota el código de la imagen y la duda en tu registro. No consultes a la otra persona. |

## 7. Registro de tu trabajo

Lleva una hoja sencilla (puede ser un Excel o un archivo de texto) con una fila por imagen:

| código | fecha | minutos | dudas o comentarios |
|---|---|---|---|
| A07 | 2026-11-26 | 12 | extremo del pedúnculo poco claro |

Las dudas registradas son útiles: ayudan a explicar dónde difieren las dos anotaciones y dónde fallan los métodos.

## 8. Antes de entregar

Comprueba en cada imagen:

- [ ] Hay exactamente un objeto `flower` (con uno o más polígonos).
- [ ] El pedúnculo llega hasta su extremo.
- [ ] Los bordes translúcidos están dentro y la sombra está fuera.
- [ ] No hay agujeros dentro de la flor.
- [ ] No se usó ninguna herramienta asistida.

## 9. Cómo exportar

1. En tu proyecto, genera una versión del conjunto (*Generate New Version*).
2. **Desactiva todo el preprocesamiento:** sin reorientar (*Auto-Orient*), sin redimensionar (*Resize*) y **sin aumentos de datos** (*Augmentations*). Las imágenes exportadas deben tener el mismo tamaño que las que se subieron.
3. Exporta en formato **COCO Segmentation** y descarga el archivo comprimido.
4. Envíalo al responsable del proyecto junto con tu hoja de registro.

No entrenes modelos ni uses ninguna otra función de Roboflow sobre estas imágenes.

## 10. Resumen en una línea

**Polígono manual, sin ayudas automáticas, contorno exterior completo con cáliz y pedúnculo, bordes translúcidos dentro, sombra fuera, y cada persona por su cuenta.**
