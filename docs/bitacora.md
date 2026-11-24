# Bitácora del proyecto

Registro cronológico del trabajo, una entrada por sesión, la más reciente arriba. Cada entrada dice qué se hizo, qué se obtuvo y qué se decidió, con referencias a notebooks, decisiones (F-xx), preguntas (P-xx) y cifras.

---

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
