# Fenotipado por imagen de la colección de *Clitoria ternatea* del CIAT

**Medición manual y modelos de aprendizaje automático y profundo para comprender la variación morfológica floral en la colección de *Clitoria ternatea* de la Alianza de Bioversity International y el CIAT**

Proyecto final de la asignatura Sistemas Inteligentes · Maestría en Ingeniería y Ciencias, Pontificia Universidad Javeriana Cali · Jorge Esteban Peñafiel Martínez · 2026

- **Video (5 min):** [enlace al video](PEGAR_AQUÍ_EL_ENLACE)
- **Presentación:** `docs/presentacion/`
- **Artículo (IEEE):** `paper/`

---

## Descripción

La colección de *Clitoria ternatea* del banco de germoplasma del CIAT (136 accesiones) se caracteriza hoy con calibrador y comparando el color de la flor con la carta de la Royal Horticultural Society (RHS). Es un trabajo lento, que depende de quien mide y que no deja registro visual.

Este proyecto evalúa si una fotografía puede reemplazar parte de ese trabajo. Se fotografiaron 804 flores de 126 accesiones en una caja de fotografía, con carta de color y cuadro de escala, y se compararon cuatro métodos de segmentación:

| Método | Familia | Aprende de |
|---|---|---|
| Reglas de color | sin aprendizaje | umbrales fijados a mano |
| Random Forest por píxel | aprendizaje automático | las máscaras de las reglas (31 rasgos por píxel) |
| U-Net con codificador MobileNetV2 | aprendizaje profundo | las máscaras de las reglas (codificador preentrenado en ImageNet) |
| SAM (ViT-B) | modelo fundacional | sin entrenamiento: recibe una indicación tomada de las reglas |

La evaluación tiene dos niveles: la **máscara**, frente a una referencia anotada en 50 flores de prueba (IoU, Dice, HD95), y el **descriptor**, frente a la medida con calibrador (MAE, Bland-Altman, concordancia de Lin). La partición de los datos es **por accesión**: ninguna accesión de prueba interviene en el entrenamiento ni en la elección de hiperparámetros.

## Resultados principales

- Los cuatro métodos producen máscaras casi equivalentes: **IoU mediano entre 0,981 y 0,989**. SAM es el más preciso en el borde; el Random Forest y la U-Net, los que menos flor dejan fuera.
- Se diferencian sobre todo en el **costo en CPU**: la U-Net es la más rápida por foto (2,4 s), pero necesita 12,8 h de entrenamiento; las reglas y SAM no se entrenan.
- Tras corregir la escala, el error en el largo de la flor frente al calibrador es de **unos 3,3 mm con cualquier método**, y **una mejor máscara no da una mejor medida**.
- El color calibrado casi no depende del método (ΔE2000 entre 0,003 y 0,034), y la colección se organiza por el color de la flor y por la variedad de alas agrandadas.

Todas las cifras del proyecto salen de `docs/cifras_clave.csv`, que genera `scripts/generar_cifras_clave.py` a partir de las tablas de resultados.

## Estructura del repositorio

```
├── README.md
├── data/                 muestra pequeña (fotos, máscaras y medidas) e instrucciones para obtener los RAW
├── notebooks/
│   ├── articulo/         serie reproducible del proyecto, un notebook por paso
│   └── 01_… a 13_…       exploración inicial (ver el aviso de abajo)
├── scripts/              código reutilizable: método de reglas, generador de cifras, estilo de figuras
├── src/                  módulos del proyecto
├── results/
│   ├── tables/articulo/<notebook>/   tablas de cada notebook
│   └── figuras/          figuras (no versionadas, salvo el catálogo)
├── docs/                 decisiones, bitácora, preguntas abiertas, cifras clave, guías y presentación
├── web/                  aplicación para explorar los resultados y medir una flor
└── paper/                artículo IEEE
```

### Las dos series de notebooks

- **`notebooks/articulo/` es el flujo válido y reproducible.** Los notebooks están numerados por etapa (`<etapa>.<paso>-jep-<descripción>.ipynb`) y se ejecutan en orden:

| Etapa | Contenido |
|---|---|
| 0 · Recapitulación | colección y datos, calidad de imagen, validación y repetibilidad, correspondencia foto-medida |
| 1 · Referencia | partición por accesión, exportación para anotar, control de la referencia |
| 2 · Segmentación | reglas, Random Forest, U-Net, SAM, evaluación de máscaras y costos, partes de la flor |
| 3 · Descriptores | descriptores por método, tamaño frente al calibrador, color, máscara frente a descriptor |
| 4 · Estructura | estructura de la colección (aprendizaje no supervisado) |
| 5 · Datos y comunicación | conjunto de datos, figuras y cifras |

- **`notebooks/01_…` a `13_…` son la exploración inicial.** Se conservan por trazabilidad: varias tablas validadas del proyecto salieron de ellos. No forman parte del flujo reproducible.

### Documentos del proyecto (`docs/`)

- `decisiones.md`: cada decisión que cambia cómo se miden, procesan o interpretan los datos, con su código (F-xx), su motivo y su evidencia.
- `bitacora.md`: registro cronológico de cada sesión de trabajo.
- `preguntas_abiertas.md`: lo que aún no se sabe o no se ha decidido (P-xx).
- `cifras_clave.csv`: todas las cifras citadas, con su fuente y su cálculo.
- `guia_anotacion_flores.md`: el protocolo de la referencia anotada.

## Instalación

Requiere Python 3.12. Desde la raíz del repositorio:

```bash
python -m venv .venv
.venv\Scripts\activate          # en Windows (en Linux o macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

Las principales dependencias son `numpy`, `pandas`, `scipy`, `scikit-learn`, `opencv-python`, `scikit-image`, `rawpy`, `matplotlib`, `torch`, `segmentation-models-pytorch`, `segment-anything`, `fastapi` y `uvicorn`. Todo el entrenamiento y la inferencia se hicieron en CPU, sin GPU.

## Ejecución

**Notebooks:** abrir `notebooks/articulo/` en VS Code o Jupyter y ejecutar en orden. La primera celda de cada notebook indica qué lee, qué escribe y de qué decisiones depende.

**Aplicación:**

```bash
python web/servidor.py
```

y abrir `http://127.0.0.1:8000` en el navegador.

## Datos

Las imágenes RAW (unos 64 GB) no se versionan. La carpeta `data/` incluye una muestra de fotos, máscaras y medidas de unas pocas accesiones, suficiente para ver el formato de los datos. La publicación del conjunto completo está sujeta a la autorización de la Alianza de Bioversity International y el CIAT.

Algunas partes de la aplicación y de los notebooks necesitan las imágenes completas y el caché local, que no están en el repositorio; el video muestra la aplicación funcionando con esos datos.

## Declaración de uso de inteligencia artificial

En el desarrollo de este proyecto se usó **Claude (Anthropic)** como asistente de programación, análisis y redacción técnica, y **Roboflow Smart Select** para construir la referencia anotada, siempre con corrección manual. SAM es, además, uno de los métodos evaluados. Las decisiones de diseño y de análisis, la ejecución del código, la verificación de cada cifra y la interpretación de los resultados son responsabilidad del autor.

## Autor

Jorge Esteban Peñafiel Martínez · jpenafiel@cgiar.org
