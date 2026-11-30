# Diccionario de datos

Generado por `notebooks/articulo/5.0-jep-conjunto-datos.ipynb` a partir de las tablas de `data/muestra/`.
Las mismas columnas aparecen en las tablas completas de `results/tables/articulo/`. Sufijos: `_primera`, primera foto de la flor; `_media`, media de sus tomas.

## `estructura_accesion.csv` (5 filas)

| Columna | Tipo | Ejemplo | Descripción |
|---|---|---|---|
| `accesion` | str | CIAT32162 | Código de la accesión en el banco de germoplasma de CIAT |
| `largo` | float64 | 53.7 | Largo de la flor sobre el eje anatómico, media de la accesión (mm; F-46) |
| `ancho` | float64 | 38 | Ancho del estandarte, media de la accesión (mm; F-46) |
| `razon_LA` | float64 | 1.42 | Razón largo/ancho (F-46) |
| `area` | float64 | 1.21e+03 | Área de la silueta, media de la accesión (mm²) |
| `perimetro` | float64 | 166 | Perímetro de la silueta (mm) |
| `area_envolvente` | float64 | 1.36e+03 | Área de la envolvente convexa, media de la accesión (mm²) |
| `efd_d1` | float64 | 0.67 | Valor absoluto del coeficiente d1 de Fourier elíptico (F-31) |
| `solidez` | float64 | 0.891 | Solidez: área / área de la envolvente convexa |
| `petalo_L` | float64 | 24.7 | L* del pétalo pigmentado, color calibrado (CIELAB; F-09, F-51) |
| `petalo_a` | float64 | 25 | a* del pétalo (CIELAB) |
| `petalo_b` | float64 | -38.2 | b* del pétalo (CIELAB) |
| `paleta_C1_clr` | float64 | -1.01 | Proporción del color común de la paleta, con razón logarítmica centrada (F-52, F-50) |
| `paleta_C2_clr` | float64 | 0.0126 | Proporción del color común de la paleta, con razón logarítmica centrada (F-52, F-50) |
| `paleta_C3_clr` | float64 | -0.414 | Proporción del color común de la paleta, con razón logarítmica centrada (F-52, F-50) |
| `paleta_C4_clr` | float64 | 1.42 | Proporción del color común de la paleta, con razón logarítmica centrada (F-52, F-50) |
| `partes_pigmentado_clr` | float64 | 1.15 | Proporción de la parte, con razón logarítmica centrada (F-53, F-50) |
| `partes_zona_clara_clr` | float64 | -0.412 | Proporción de la parte, con razón logarítmica centrada (F-53, F-50) |
| `partes_verde_clr` | float64 | -0.74 | Proporción de la parte, con razón logarítmica centrada (F-53, F-50) |
| `n_flores` | int64 | 3 | Número de flores de la accesión |
| `grupo_color_F10` | str | purpura oscura | Grupo de color de la flor dominante en la accesión (F-10) |
| `dia` | str | 2026-03-17 | Día de fotografía |
| `fecha` | str | 2026-03-17 09:43:11 | Día de fotografía |
| `bloque` | str | marzo (carta) | Bloque de normalización del color: febrero (fondo) o marzo (carta) (F-09) |
| `origin_country` | str | KEN | País de origen del pasaporte |
| `elevation` | float64 | 60 | Elevación del sitio de origen (m) |
| `biological_status` | str | Wild | Estado biológico del pasaporte |
| `region` | str | Africa | Región de origen (P-19) |
| `alas_agrandadas` | bool | False | Variedad de alas agrandadas: ancho de ala del calibrador > 2 x la mediana (P-20) |
| `toda la colección · M · Ward` | int64 | 0 | Grupo de la accesión en el agrupamiento indicado (nivel · conjunto · método; F-54) |
| `toda la colección · I · Ward` | int64 | 1 | Grupo de la accesión en el agrupamiento indicado (nivel · conjunto · método; F-54) |
| `toda la colección · E · Ward` | int64 | 0 | Grupo de la accesión en el agrupamiento indicado (nivel · conjunto · método; F-54) |
| `toda la colección · M+I+E · Ward` | int64 | 0 | Grupo de la accesión en el agrupamiento indicado (nivel · conjunto · método; F-54) |
| `toda la colección · M sin color · Ward` | int64 | 1 | Grupo de la accesión en el agrupamiento indicado (nivel · conjunto · método; F-54) |
| `toda la colección · I sin color · Ward` | int64 | 0 | Grupo de la accesión en el agrupamiento indicado (nivel · conjunto · método; F-54) |
| `toda la colección · M+I sin color · Ward` | int64 | 1 | Grupo de la accesión en el agrupamiento indicado (nivel · conjunto · método; F-54) |
| `clase_muestra` | str | color oscuro | Clase de la estructura de la colección a la que representa (5.0) |

## `indice.csv` (33 filas)

| Columna | Tipo | Ejemplo | Descripción |
|---|---|---|---|
| `accesion` | str | CIAT19213 | Código de la accesión en el banco de germoplasma de CIAT |
| `clase` | str | blanca pequeña | Clase de la estructura de la colección a la que representa (5.0) |
| `flor` | float64 | 1 | Número de la flor dentro de la accesión (individuo; F-03, F-34) |
| `orden_en_flor` | int64 | 1 | Orden de la toma dentro de la flor (tomas repetidas de la misma flor) |
| `foto` | str | IMG_9972.JPG | Archivo de la foto original |
| `rep` | float64 | 1 | Repetición del calibrador emparejada con la flor (F-34) |
| `emparejamiento` | str | protocolo | Tipo de emparejamiento foto-repetición: protocolo, supuesto_confirmatorio, sin_par o excluida_instrumento (F-34) |
| `foto_principal` | bool | True | Toma más simétrica de la flor (la que se muestra) |
| `simetria` | float64 | 0.84 | IoU de la silueta estandarizada con su reflejo izquierda-derecha (1 = simétrica) |
| `giro_grados` | float64 | 0.97 | Giro aplicado para dejar el pedúnculo abajo (grados) |
| `alto_px` | int64 | 377 | Tamaño del recorte (píxeles de la rejilla de trabajo) |
| `ancho_px` | int64 | 242 | Tamaño del recorte (píxeles de la rejilla de trabajo) |
| `escala_foto_jpg` | float64 | 1 | Escala de la foto (píxeles por mm; F-05) |
| `con_referencia` | bool | True | La flor tiene referencia manual de contorno y partes (1.2, 1.3) |

## `medidas_imagen_flor.csv` (60 filas)

| Columna | Tipo | Ejemplo | Descripción |
|---|---|---|---|
| `accesion` | str | CIAT19213 | Código de la accesión en el banco de germoplasma de CIAT |
| `flor` | float64 | 1 | Número de la flor dentro de la accesión (individuo; F-03, F-34) |
| `metodo` | str | Random Forest | Método de segmentación: clásico (reglas), Random Forest, U-Net o SAM (F-38) |
| `n_fotos` | int64 | 2 | Número de tomas de la flor |
| `n_fotos_con_extremo` | int64 | 2 | Tomas de la flor con extremo del pedúnculo detectado |
| `primera_foto` | str | IMG_9972.JPG | Archivo de la foto original |
| `primera_foto_es_la_primera` | bool | True | La foto principal del análisis es la primera toma de la flor (valor de la primera foto de la flor) |
| `rep` | float64 | 1 | Repetición del calibrador emparejada con la flor (F-34) |
| `emparejamiento` | str | protocolo | Tipo de emparejamiento foto-repetición: protocolo, supuesto_confirmatorio, sin_par o excluida_instrumento (F-34) |
| `cal_largo` | float64 | 49.2 | Largo de la flor medido con calibrador en la repetición emparejada (mm; F-34) |
| `cal_ancho` | float64 | 23 | Ancho de la flor medido con calibrador en la repetición emparejada (mm; F-34) |
| `alas_agrandadas` | bool | False | Variedad de alas agrandadas: ancho de ala del calibrador > 2 x la mediana (P-20) |
| `eje_dudoso_primera` | bool | False | El eje anatómico se marcó como dudoso en la revisión del pedúnculo (3.1) (valor de la primera foto de la flor) |
| `eje_dudoso_alguna` | bool | False | El eje anatómico se marcó como dudoso en la revisión del pedúnculo (3.1) |
| `extremo_revisado_primera` | bool | False | El extremo del pedúnculo se revisó a la vista (3.1) (valor de la primera foto de la flor) |
| `confianza_extremo_primera` | str | alta | Confianza en el extremo del pedúnculo detectado (alta, media o baja; 3.1) (valor de la primera foto de la flor) |
| `largo_eje_mm_primera` | float64 | 41.9 | Largo de la flor sobre el eje anatómico, del extremo del pedúnculo a la punta del estandarte (mm; F-46) (valor de la primera foto de la flor) |
| `largo_eje_mm_media` | float64 | 41.9 | Largo de la flor sobre el eje anatómico, del extremo del pedúnculo a la punta del estandarte (mm; F-46) (media de las tomas de la flor) |
| `ancho_estandarte_mm_primera` | float64 | 24 | Ancho del estandarte en su parte más ancha (mm; F-46) (valor de la primera foto de la flor) |
| `ancho_estandarte_mm_media` | float64 | 23.9 | Ancho del estandarte en su parte más ancha (mm; F-46) (media de las tomas de la flor) |
| `largo_rect_mm_primera` | float64 | 39.8 | Medida con el rectángulo de área mínima (definición anterior; sensibilidad de F-46) (mm) (valor de la primera foto de la flor) |
| `largo_rect_mm_media` | float64 | 39.8 | Medida con el rectángulo de área mínima (definición anterior; sensibilidad de F-46) (mm) (media de las tomas de la flor) |
| `ancho_rect_mm_primera` | float64 | 22.9 | Medida con el rectángulo de área mínima (definición anterior; sensibilidad de F-46) (mm) (valor de la primera foto de la flor) |
| `ancho_rect_mm_media` | float64 | 22.9 | Medida con el rectángulo de área mínima (definición anterior; sensibilidad de F-46) (mm) (media de las tomas de la flor) |
| `largo_feret_mm_primera` | float64 | 41.9 | Diámetro de Feret máximo (sensibilidad de F-46) (mm) (valor de la primera foto de la flor) |
| `largo_feret_mm_media` | float64 | 41.9 | Diámetro de Feret máximo (sensibilidad de F-46) (mm) (media de las tomas de la flor) |
| `ancho_total_mm_primera` | float64 | 23.9 | Extensión total perpendicular al eje, alas incluidas (sensibilidad de F-46) (mm) (valor de la primera foto de la flor) |
| `ancho_total_mm_media` | float64 | 23.8 | Extensión total perpendicular al eje, alas incluidas (sensibilidad de F-46) (mm) (media de las tomas de la flor) |
| `primera_foto_color` | str | IMG_9972.JPG | Archivo de la foto original (duplicado de `primera_foto`, de la tabla de color) |
| `rep_color` | float64 | 1 | Repetición del calibrador emparejada (duplicado de `rep`, de la tabla de color; F-34) |
| `emparejamiento_color` | str | protocolo | Tipo de emparejamiento foto-repetición (duplicado de `emparejamiento`, de la tabla de color; F-34) |
| `R_rgb_primera` | float64 | 193 | Color medio en sRGB calibrado (valor de la primera foto de la flor) |
| `G_rgb_primera` | float64 | 193 | Color medio en sRGB calibrado (valor de la primera foto de la flor) |
| `B_rgb_primera` | float64 | 176 | Color medio en sRGB calibrado (valor de la primera foto de la flor) |
| `L_med_primera` | float64 | 77.5 | Color mediano de la flor completa (CIELAB; F-09) (valor de la primera foto de la flor) |
| `a_med_primera` | float64 | -2.72 | Color mediano de la flor completa (CIELAB; F-09) (valor de la primera foto de la flor) |
| `b_med_primera` | float64 | 8.09 | Color mediano de la flor completa (CIELAB; F-09) (valor de la primera foto de la flor) |
| `L_sd_primera` | float64 | 7.37 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (valor de la primera foto de la flor) |
| `a_sd_primera` | float64 | 5 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (valor de la primera foto de la flor) |
| `b_sd_primera` | float64 | 14.4 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (valor de la primera foto de la flor) |
| `croma_primera` | float64 | 8.49 | Croma de la flor completa (valor de la primera foto de la flor) |
| `tono_hab_primera` | float64 | 109 | Tono de la flor completa (grados) (valor de la primera foto de la flor) |
| `verde_norm_primera` | float64 | 0.342 | Verde normalizado g / (r + g + b) (valor de la primera foto de la flor) |
| `exg_primera` | float64 | 15.3 | Índice de exceso de verde (2g - r - b) (valor de la primera foto de la flor) |
| `gli_primera` | float64 | 0.0199 | Índice de hoja verde (GLI) (valor de la primera foto de la flor) |
| `n_px_primera` | int64 | 26888 | Número de píxeles de la máscara (valor de la primera foto de la flor) |
| `L_iqr_primera` | float64 | 5.21 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (valor de la primera foto de la flor) |
| `croma_sd_primera` | float64 | 15.2 | Croma de la flor completa (valor de la primera foto de la flor) |
| `croma_iqr_primera` | float64 | 22.7 | Croma de la flor completa (valor de la primera foto de la flor) |
| `L_p90_p10_primera` | float64 | 18.5 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (valor de la primera foto de la flor) |
| `croma_p90_p10_primera` | float64 | 39.2 | Croma de la flor completa (valor de la primera foto de la flor) |
| `petalo_L_primera` | float64 | 78.6 | L* del pétalo pigmentado, color calibrado (CIELAB; F-09, F-51) (valor de la primera foto de la flor) |
| `petalo_a_primera` | float64 | -1.67 | a* del pétalo (CIELAB) (valor de la primera foto de la flor) |
| `petalo_b_primera` | float64 | 5.27 | b* del pétalo (CIELAB) (valor de la primera foto de la flor) |
| `petalo_croma_primera` | float64 | 5.52 | Croma del pétalo (CIELAB) (valor de la primera foto de la flor) |
| `petalo_tono_primera` | float64 | 108 | Tono del pétalo (grados, CIELAB) (valor de la primera foto de la flor) |
| `frac_pigmentada_primera` | float64 | 0 | Fracción de píxeles pigmentados según las reglas de color (F-41) (valor de la primera foto de la flor) |
| `frac_verde_primera` | float64 | 0.375 | Fracción de píxeles verdes según las reglas de color (F-41) (valor de la primera foto de la flor) |
| `R_rgb_media` | float64 | 194 | Color medio en sRGB calibrado (media de las tomas de la flor) |
| `G_rgb_media` | float64 | 193 | Color medio en sRGB calibrado (media de las tomas de la flor) |
| `B_rgb_media` | float64 | 177 | Color medio en sRGB calibrado (media de las tomas de la flor) |
| `L_med_media` | float64 | 77.7 | Color mediano de la flor completa (CIELAB; F-09) (media de las tomas de la flor) |
| `a_med_media` | float64 | -2.67 | Color mediano de la flor completa (CIELAB; F-09) (media de las tomas de la flor) |
| `b_med_media` | float64 | 8.08 | Color mediano de la flor completa (CIELAB; F-09) (media de las tomas de la flor) |
| `L_sd_media` | float64 | 7.38 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (media de las tomas de la flor) |
| `a_sd_media` | float64 | 5.01 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (media de las tomas de la flor) |
| `b_sd_media` | float64 | 14.4 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (media de las tomas de la flor) |
| `croma_media` | float64 | 8.46 | Croma de la flor completa (media de las tomas de la flor) |
| `tono_hab_media` | float64 | 108 | Tono de la flor completa (grados) (media de las tomas de la flor) |
| `verde_norm_media` | float64 | 0.342 | Verde normalizado g / (r + g + b) (media de las tomas de la flor) |
| `exg_media` | float64 | 15.2 | Índice de exceso de verde (2g - r - b) (media de las tomas de la flor) |
| `gli_media` | float64 | 0.0197 | Índice de hoja verde (GLI) (media de las tomas de la flor) |
| `n_px_media` | float64 | 2.69e+04 | Número de píxeles de la máscara (media de las tomas de la flor) |
| `L_iqr_media` | float64 | 5.21 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (media de las tomas de la flor) |
| `croma_sd_media` | float64 | 15.2 | Croma de la flor completa (media de las tomas de la flor) |
| `croma_iqr_media` | float64 | 22.8 | Croma de la flor completa (media de las tomas de la flor) |
| `L_p90_p10_media` | float64 | 18.6 | Dispersión del color dentro de la flor (DE, rango intercuartílico o P90-P10) (media de las tomas de la flor) |
| `croma_p90_p10_media` | float64 | 39.3 | Croma de la flor completa (media de las tomas de la flor) |
| `petalo_L_media` | float64 | 78.8 | L* del pétalo pigmentado, color calibrado (CIELAB; F-09, F-51) (media de las tomas de la flor) |
| `petalo_a_media` | float64 | -1.63 | a* del pétalo (CIELAB) (media de las tomas de la flor) |
| `petalo_b_media` | float64 | 5.26 | b* del pétalo (CIELAB) (media de las tomas de la flor) |
| `petalo_croma_media` | float64 | 5.5 | Croma del pétalo (CIELAB) (media de las tomas de la flor) |
| `petalo_tono_media` | float64 | 107 | Tono del pétalo (grados, CIELAB) (media de las tomas de la flor) |
| `frac_pigmentada_media` | float64 | 0 | Fracción de píxeles pigmentados según las reglas de color (F-41) (media de las tomas de la flor) |
| `frac_verde_media` | float64 | 0.375 | Fracción de píxeles verdes según las reglas de color (F-41) (media de las tomas de la flor) |
| `C1_toma1` | float64 | 0.714 | Proporción de píxeles en el color común C1-C4 de la paleta (F-52), en la toma indicada |
| `C2_toma1` | float64 | 0.286 | Proporción de píxeles en el color común C1-C4 de la paleta (F-52), en la toma indicada |
| `C3_toma1` | float64 | 0 | Proporción de píxeles en el color común C1-C4 de la paleta (F-52), en la toma indicada |
| `C4_toma1` | float64 | 0 | Proporción de píxeles en el color común C1-C4 de la paleta (F-52), en la toma indicada |
| `C1_toma2` | float64 | 0.722 | Proporción de píxeles en el color común C1-C4 de la paleta (F-52), en la toma indicada |
| `C2_toma2` | float64 | 0.278 | Proporción de píxeles en el color común C1-C4 de la paleta (F-52), en la toma indicada |
| `C3_toma2` | float64 | 0 | Proporción de píxeles en el color común C1-C4 de la paleta (F-52), en la toma indicada |
| `C4_toma2` | float64 | 0 | Proporción de píxeles en el color común C1-C4 de la paleta (F-52), en la toma indicada |
| `primera_foto_paleta` | str | IMG_9972.JPG | Archivo de la foto original (duplicado de `primera_foto`, de la tabla de la paleta) |
| `emparejamiento_paleta` | str | protocolo | Tipo de emparejamiento foto-repetición (duplicado de `emparejamiento`, de la tabla de la paleta; F-34) |

## `medidas_manuales.csv` (15 filas)

| Columna | Tipo | Ejemplo | Descripción |
|---|---|---|---|
| `accesion` | str | CIAT32034 | Código de la accesión en el banco de germoplasma de CIAT |
| `rep` | int64 | 3 | Repetición del calibrador emparejada con la flor (F-34) |
| `Flower Length (mm)` | float64 | 74.4 | Medida manual con calibrador (mm; F-11) |
| `Flower Width (mm)` | float64 | 37.1 | Medida manual con calibrador (mm; F-11) |
| `Calyx Length (mm)` | float64 | 26.7 | Medida manual con calibrador (mm; F-11) |
| `Calyx Width (mm)` | float64 | 5.52 | Medida manual con calibrador (mm; F-11) |
| `Bract Length (mm)` | float64 | 4.98 | Medida manual con calibrador (mm; F-11) |
| `Bract Width (mm)` | float64 | 1.11 | Medida manual con calibrador (mm; F-11) |
| `Wing Length (mm)` | float64 | 30.8 | Medida manual con calibrador (mm; F-11) |
| `Wing Width (mm)` | float64 | 8.84 | Medida manual con calibrador (mm; F-11) |
| `Vexillum Length (mm)` | float64 | 51.7 | Medida manual con calibrador (mm; F-11) |
| `Vexillum Width (mm)` | float64 | 27 | Medida manual con calibrador (mm; F-11) |
| `Pistil Length (mm)` | float64 | 30.3 | Medida manual con calibrador (mm; F-11) |
| `Pistil Width (mm)` | float64 | 5.48 | Medida manual con calibrador (mm; F-11) |
| `Style Length (mm)` | float64 | 24.3 | Medida manual con calibrador (mm; F-11) |
| `Stamen Length (mm)` | float64 | 28.5 | Medida manual con calibrador (mm; F-11) |
| `g_est` | str | azul | Grupo de la carta RHS del estandarte o del ala (moda de las repeticiones) |
| `g_ala` | str | azul | Grupo de la carta RHS del estandarte o del ala (moda de las repeticiones) |

## `partes_por_foto.csv` (28 filas)

| Columna | Tipo | Ejemplo | Descripción |
|---|---|---|---|
| `accesion` | str | CIAT19213 | Código de la accesión en el banco de germoplasma de CIAT |
| `flor` | float64 | 1 | Número de la flor dentro de la accesión (individuo; F-03, F-34) |
| `foto` | str | IMG_9972.JPG | Archivo de la foto original |
| `toma` | int64 | 1 | Número de toma de la flor (1 = primera) |
| `emparejamiento` | str | protocolo | Tipo de emparejamiento foto-repetición: protocolo, supuesto_confirmatorio, sin_par o excluida_instrumento (F-34) |
| `rf_pigmentado` | float64 | 0 | Proporción de la parte indicada según el Random Forest de partes (F-53) |
| `rf_zona clara` | float64 | 0.86 | Proporción de la parte indicada según el Random Forest de partes (F-53) |
| `rf_verde` | float64 | 0.14 | Proporción de la parte indicada según el Random Forest de partes (F-53) |
| `reglas_pigmentado` | float64 | 0 | Proporción de la parte indicada según las reglas de color (F-41) |
| `reglas_zona clara` | float64 | 0.631 | Proporción de la parte indicada según las reglas de color (F-41) |
| `reglas_verde` | float64 | 0.369 | Proporción de la parte indicada según las reglas de color (F-41) |