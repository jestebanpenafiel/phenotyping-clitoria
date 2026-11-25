# Guía de anotación de flores — versión 2

*Proyecto Clitoria ternatea (CIAT). 2026-11-25. Decisiones: F-36 (referencia asistida) y F-41 (partes).*

## 1. Para qué sirve
Las máscaras anotadas son la referencia con la que se compara a cuatro métodos automáticos. La referencia es **asistida**: se parte de la propuesta de Smart Select y se corrige a mano hasta que el contorno sea el correcto. Diez flores aparecen en los dos proyectos (A y B) para medir cuánto difieren dos personas.

## 2. Reglas
1. **Herramienta:** Smart Select de Roboflow, siempre seguida de corrección manual con el polígono. **Prohibidos** Label Assist, Auto Label y cualquier modelo entrenado.
2. **Nunca aceptes la propuesta sin revisarla:** comprueba el pedúnculo, los bordes translúcidos y la sombra antes de guardar.
3. **Trabaja sola o solo:** no mires el proyecto de la otra persona ni compares resultados hasta la entrega.
4. **No busques la accesión** ni mires máscaras o resultados del proyecto mientras anotas.
5. **Registra el tiempo** de cada flor (sección 7).

## 3. Proyectos en Roboflow
- Espacio de trabajo privado, con "Data Licensing and Model Training" desactivado.
- **Sesión 1, contorno:** proyecto `clitoria-flores-contorno-A` (o `-B`), tipo Instance Segmentation, una clase: `flower`.
- **Sesión 2, partes:** proyecto `clitoria-flores-partes-A` (o `-B`), tipo Instance Segmentation, tres clases: `pigmentado`, `zona_clara`, `verde`.
- Imágenes subidas tal cual, sin redimensionar. Exportación sin preprocesamiento ni aumentos, en formato COCO Segmentation.

## 4. Sesión 1: contorno
**Es flor:** todos los pétalos, el cáliz, el pedúnculo completo hasta su extremo cortado, los bordes translúcidos de los pétalos pálidos, las alas abiertas y los huecos cerrados por pétalos (no se dejan agujeros).
**No es flor:** la sombra (franja gris más oscura que el fondo y sin color), la etiqueta, la carta, el cuadro blanco, el polvo, el polen suelto y los restos sueltos.
Un objeto `flower` por imagen.

## 5. Sesión 2: partes
| clase | qué incluye |
|---|---|
| `pigmentado` | pétalo con tinte púrpura, violeta o azul visible, a cualquier intensidad, con sus nervaduras |
| `zona_clara` | pétalo sin tinte visible: la mancha central blanca y amarilla y cualquier zona blanca o crema |
| `verde` | cáliz, pedúnculo, brácteas y cualquier tejido verde |
- **Borde de la mancha:** se traza en la mitad del degradado, donde el color está a medio camino entre el pétalo pigmentado vecino y el centro claro. El amarillo central es `zona_clara`.
- **Flores blancas o crema:** todo el pétalo es `zona_clara`; no hay `pigmentado`.
- Las clases no se superponen y juntas cubren la flor, sin la sombra.

## 6. Cómo trabajar
Amplía al 200 % o más en los bordes; corrige con vértices densos en curvas, entrantes y pedúnculo; revisa al final con la flor entera a la vista. Con tableta, el polígono manual o un trazo a mano alzada sin ajuste automático. Misma pantalla y brillo, sin luz nocturna. Sesiones de 45 a 60 minutos.

## 7. Registro
Una fila por imagen y sesión: código, sesión (contorno o partes), fecha, minutos, dudas. Anota también si una imagen se rehizo.

## 8. Antes de exportar
Un objeto `flower` por imagen en el contorno; tres clases sin superponerse en las partes; pedúnculo completo; sombra fuera; sin herramientas prohibidas.