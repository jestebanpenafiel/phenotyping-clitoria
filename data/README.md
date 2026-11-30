# Datos

Este directorio contiene una **muestra pequeña y versionada** del conjunto de datos del proyecto. El conjunto completo (fotos RAW,
caché de imágenes, máscaras y características) **no se versiona** (F-18) y su publicación requiere el permiso de CIAT (F-42).

## La muestra (`data/muestra/`)

Cinco accesiones, una por clase de la estructura de la colección (notebook `4.2-jep-tipos-florales`), con todas las tomas de sus flores:

| Clase | Accesión | Fotos | Flores |
|---|---|---|---|
| color oscuro | CIAT32162 | 6 | 3 |
| color claro | CIAT32034 | 6 | 3 |
| blanca grande | CIAT22614 | 6 | 3 |
| blanca pequeña | CIAT19213 | 7 | 3 |
| alas agrandadas | CIAT32161 | 8 | 3 |

**Cómo se eligieron** (notebook `5.0-jep-conjunto-datos`, regla fijada antes de verlas): en cada clase, entre las accesiones con
referencia manual y en la mitad más típica de la clase (color del pétalo y perímetro), la de flores más simétricas. En cada flor, la
toma más simétrica es la **foto principal**. Todas las imágenes están **giradas con el pedúnculo hacia abajo** (eje del centro de la
flor al extremo del pedúnculo) y recortadas a la flor; las máscaras y las referencias tienen el mismo giro y recorte que la foto.

| Archivo o carpeta | Contenido |
|---|---|
| `indice.csv` | Una fila por foto: accesión, clase, flor, foto, repetición del calibrador, foto principal, simetría, giro y recorte |
| `fotos/` | Foto recortada a la flor (JPG, calidad 92, máximo 800 px de lado; ver `escala_foto_jpg`) |
| `estandarizadas/` | Imagen que recibieron los encoders: color calibrado, fondo gris, 96 x 96 mm a 224 px |
| `mascaras/{clasico,rf,unet,sam}/` | Máscara de la flor de cada método de segmentación (0 fondo, 255 flor) |
| `referencia/contorno/`, `referencia/partes/` | Referencia trazada a mano, si la flor es de prueba (partes: 0 fondo, 1 pigmentado, 2 pétalo sin pigmento, 3 mancha central, 4 verde) |
| `medidas_manuales.csv` | Medidas del calibrador y códigos RHS, por repetición |
| `medidas_imagen_flor.csv` | Tamaño (F-46), forma, color y paleta medidos en la imagen, por flor y método |
| `partes_por_foto.csv` | Proporciones de las partes de la flor (Random Forest y reglas), por foto |
| `estructura_accesion.csv` | Rasgos por accesión, factores y grupos de la estructura (F-54) |

El significado, la unidad y el origen de cada columna están en `docs/diccionario_datos.md`.

## Los datos completos

- **Fotos originales**: RAW (`.CR3`) con carta de color y cuadro de escala de 2 cm; 804 fotos de flor de 126 accesiones (y vainas y hojas).
  Se solicitan al autor y a CIAT; no son públicas.
- **Medidas manuales**: `metadata/DATOS_CLITORIA_REVISADO.xlsx` (F-11).
- **Datos intermedios** (`data/interim/`, no versionados): caché de imágenes decodificadas, máscaras de los métodos, referencias, imágenes
  estandarizadas y características de los encoders.

## Cómo se regeneran

1. Decodificación de los RAW y segmentación clásica: `scripts/procesar_flores.py` y `scripts/recalcular_flores.py`.
2. Serie de notebooks `notebooks/articulo/`, en orden (0.x recapitulación, 1.x referencia, 2.x segmentación, 3.x descriptores, 4.x
   estructura, 5.x datos y comunicación); cada notebook escribe sus tablas en `results/tables/articulo/<notebook>/`.
3. Características de los encoders: `scripts/extraer_encoder.py` (F-50).
