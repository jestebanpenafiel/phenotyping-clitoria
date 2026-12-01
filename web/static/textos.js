// destino: web/static/textos.js
/* Idioma de la página: español por defecto, inglés con el botón «EN» (se recuerda en el navegador y se puede compartir con #en).
   T(clave, {variables}) devuelve el texto; TV(categoría, valor) traduce valores que llegan de la API; traducirLog() traduce la terminal de medir. */
(function () {
  'use strict';
  var guardado = null; try { guardado = localStorage.getItem('idioma'); } catch (e) { /* sin almacenamiento */ }
  var LANG = location.hash === '#en' ? 'en' : location.hash === '#es' ? 'es' : (guardado || 'es');
  document.documentElement.lang = LANG;
  var D = {
    es: {
      'titulo.pagina': 'Medición manual y aprendizaje automático y profundo · Clitoria ternatea',
      'nav.inicio': 'Inicio', 'nav.coleccion': 'La colección', 'nav.flujos': 'Flujos', 'nav.medir': 'Medir una flor', 'nav.api': 'API', 'nav.repo': 'Repositorio', 'nav.idioma': 'EN', 'nav.idioma_t': 'Read in English',
      'hero.ceja': 'Fenotipado por imagen · <i>Clitoria ternatea</i> · Alianza Bioversity–CIAT',
      'hero.titulo': 'Medición manual y modelos de aprendizaje automático y profundo para comprender la variación morfológica floral en la colección de <i>Clitoria ternatea</i> de la Alianza de Bioversity International y el CIAT',
      'hero.cuerpo': 'Reglas, Random Forest, U-Net y SAM coinciden en la máscara de la flor (IoU de <span data-cifra="SG-13" data-dec="3">…</span> a <span data-cifra="SG-19" data-dec="3">…</span>). Tras calibrar, la imagen mide su largo con un error mediano de <span data-cifra="TM-51" data-dec="1">…</span> mm frente al calibrador y ordena el color de la carta RHS, en 804 fotos de 126 accesiones.',
      'hero.hallazgo': 'Hallazgo · la calidad de la máscara no predice el error frente al calibrador (ρ = <span data-cifra="TM-65" data-dec="2">…</span>)',
      'hero.medir': 'Medir una flor', 'hero.explorar': 'Explorar la colección', 'hero.github': 'Código en GitHub',
      'm.sg19': 'IoU de SAM frente a la referencia (SG-19)', 'm.tm51': 'error mediano del largo tras calibrar (TM-51)', 'm.cr02': 'L* del pétalo frente a la carta RHS (CR-02)', 'm.es01': 'estructura de la colección en 4 grupos (ES-01)',
      'flor.cargando': 'Cargando la flor…', 'flor.sin_webgl': 'Este navegador no tiene WebGL: no se puede dibujar la flor.', 'flor.pista': 'Arrastra para girarla · pasa el cursor para separar sus órganos',
      'flor.separar': 'Separar los órganos', 'flor.unir': 'Unir los órganos',
      'flor.nota': 'Silueta, tamaño y color: medidos en {foto} ({acc}). Curvatura y piezas que no se ven de frente: según la descripción botánica de las floras.',
      'org.estandarte': 'Estandarte', 'org.alas': 'Alas', 'org.quilla': 'Quilla', 'org.caliz': 'Cáliz y bractéolas', 'org.pedunculo': 'Pedúnculo',
      'org.t.estandarte': 'tamaño · partes', 'org.t.alas': 'morfología', 'org.t.quilla': 'morfología', 'org.t.caliz': 'partes', 'org.t.pedunculo': 'eje · F-46',
      'org.x.estandarte': 'Esta flor: largo {largo} mm y ancho {ancho} mm con el calibrador (media de la accesión). Su zona clara: el Random Forest la delimita con IoU <span class="num">{pt05}</span>, frente a {pt04} de las reglas.',
      'org.x.alas': 'Ancho del ala con el calibrador: <span class="num">{ala}</span> mm en esta accesión. La variedad de alas agrandadas (ala de más del doble de la mediana) reúne {va85} accesiones.',
      'org.x.quilla': 'Elíptica y falcada, escondida entre las alas. No se mide en la imagen: de frente, las alas la cubren.',
      'org.x.caliz': 'Embudo de cinco lóbulos con dos bractéolas en la base. Las partes verdes: IoU <span class="num">{pt10}</span> con el Random Forest, frente a {pt09} de las reglas.',
      'org.x.pedunculo': 'Del extremo del pedúnculo al centroide sale el eje: el largo calibrado tiene un error mediano de <span class="num">{tm51}</span> mm, el {tm53} % de la flor.',
      'col.rotulo': 'La colección', 'col.titulo': '126 accesiones, de dónde vienen y cómo son',
      'col.sub': 'Cada punto es una accesión, en las coordenadas de su pasaporte o, si no las tiene, en el centro de su país de origen. Haz clic en un punto para ver sus flores, su colecta y sus descriptores.',
      'col.colorear': 'Colorear por', 'col.buscar': 'Buscar accesión (p. ej. CIAT32162)', 'col.vacia': 'Elige un punto del mapa o busca una accesión.', 'col.sin_origen': 'Sin origen conocido', 'col.todas_origen': 'Todas las accesiones tienen origen.',
      'col.c.acc': 'accesiones', 'col.c.pas': 'con coordenadas del pasaporte', 'col.c.cen': 'ubicadas en el centro de su país', 'col.c.sin': 'sin origen conocido', 'col.c.paises': 'países',
      'modo.real': 'color real del pétalo', 'modo.tipo': 'tipo floral', 'modo.rhs': 'grupo RHS', 'modo.conjunto': 'partición', 'ley.real': 'color calibrado del pétalo (mediana)',
      'ley.nota': 'Borde continuo: coordenadas del pasaporte · discontinuo: centro del país', 'col.sin_pais': 'sin país', 'col.origen_desc': 'origen desconocido', 'col.sin_foto': 'sin foto de flor', 'col.foto_no': 'foto no disponible',
      'f.colecta': 'Colecta y pasaporte', 'f.coords': 'Coordenadas', 'f.elev': 'Elevación', 'f.fecha': 'Fecha de colecta', 'f.adq': 'Adquisición', 'f.estado': 'Estado biológico', 'f.nombre': 'Nombre', 'f.donante': 'Donante', 'f.inst': 'Instituto',
      'f.flor': 'Flor', 'f.largo_cal': 'Largo (calibrador)', 'f.ancho_cal': 'Ancho (calibrador)', 'f.largo_img': 'Largo (imagen)', 'f.color': 'Color del pétalo', 'f.rhs': 'Código RHS', 'f.grupo': 'Grupo de color', 'f.particion': 'Partición', 'f.flor_de': 'Flor de {acc}',
      'flu.rotulo': 'Metodología', 'flu.titulo': 'Los flujos de trabajo, paso a paso', 'flu.sub': 'Diagramas interactivos (Archify): haz clic en un paso para ver su explicación, su decisión y sus cifras.',
      'flu.foto': 'De la foto a la medida', 'flu.diseno': 'Cómo evaluamos sin fuga',
      'med.rotulo': 'Demostración · inferencia', 'med.titulo': 'Medir una flor con los cuatro métodos',
      'med.sub': 'Elige una flor de las accesiones de prueba (nunca usadas para entrenar) o sube una foto. Los cuatro métodos corren en vivo en la CPU de este equipo; al terminar, cada paso se puede explorar.',
      'med.prueba': 'Una flor de prueba', 'med.subir': 'o sube una foto', 'med.soltar': 'Arrastra un RAW (.CR3) o un JPG, o haz clic',
      'med.aviso_jpg': 'Con JPG o foto de móvil, el color no está calibrado como con el RAW; sin el cuadro de 2 cm, los milímetros no son fiables; y los modelos aprendieron con el fondo gris del fotobox.',
      'med.analizar': 'Analizar con los cuatro métodos', 'med.term': 'medir_flor · cuatro métodos · CPU', 'med.esperando': '$ esperando una flor…',
      'med.juntas': 'Las cuatro máscaras:', 'med.reglas': 'reglas', 'med.consultando': 'consultando los modelos…',
      'est.listos': 'los cuatro modelos están cargados', 'est.cargando': 'cargando los cuatro modelos (la primera vez tarda unos 30 s)…', 'est.sin': 'los modelos se cargarán al analizar', 'est.error': 'error al cargar los modelos: {e}',
      'ej.tipica': 'prueba, error típico', 'ej.prueba': 'prueba', 'ej.pequena': 'prueba, blanca pequeña', 'ej.sincarta': 'prueba, sin carta',
      'med.fallo': 'el análisis falló: {e}', 'med.listos': 'resultados listos', 'med.total': '{s} s en total',
      'med.error': 'error: {l} y {a} mm', 'med.lxa': 'largo × ancho, calibrados', 'med.cal': 'Calibrador · {acc}', 'med.sincal': 'Sin medida manual', 'med.cal_x': 'la medida manual de esta flor', 'med.sincal_x': 'flor nueva: no hay calibrador con qué comparar', 'med.sinmedida': 'sin medida',
      'tab.reglas': 'Reglas', 'tab.rf': 'Random Forest', 'tab.unet': 'U-Net', 'tab.sam': 'SAM', 'tab.color': 'Color y carta RHS',
      'r.foto': '<b>1 · La foto</b>, girada con el pedúnculo abajo.', 'r.dist': '<b>2 · Distancia a un fondo local</b> (polinomio de color): claro = lejos del fondo.', 'r.umbral': '<b>3 · Umbral k</b>: el método elige donde el área deja de caer.',
      'r.explica': 'Sin entrenamiento. Barre el umbral de 2 a 40 veces la dispersión del fondo, elige k = {k} y retira la sombra pegada al borde ({s} mm²).', 'r.sin': 'Las reglas no dieron máscara en esta foto: {e}',
      'r.eje_k': 'umbral k', 'r.eje_area': 'área (mm²)', 'r.elegido': 'elegido: k = {k}',
      'rf.rasgo': '<b>1 · Un rasgo por píxel</b> (4 de {n}):', 'rf.prob': '<b>2 · Probabilidad de flor</b>: la proporción de los 100 árboles que votan «flor».', 'rf.umbral': '<b>3 · Umbral de probabilidad</b>', 'umbral': 'umbral',
      'rf.explica': 'Aprendizaje automático: aprendió de las máscaras del método clásico; hiperparámetros por validación cruzada anidada y agrupada por accesión (10 de 24 combinaciones; la misma elegida en los 5 pliegues).',
      'rasgo.L': 'luminosidad (L*)', 'rasgo.b': 'eje azul-amarillo (b*)', 'rasgo.L_std4': 'textura: variación local de L*', 'rasgo.dist_fondo': 'distancia al color del fondo',
      'un.etapa': '<b>1 · Etapa del codificador</b>', 'un.etapa_x': '· 1/{f} de la resolución, {c} mapas', 'etapa': 'etapa', 'un.prob': '<b>2 · Probabilidad de flor</b> del decodificador en U.',
      'un.explica': 'Aprendizaje profundo: codificador MobileNetV2 preentrenado en ImageNet y decodificador en U, entrenados en CPU (12,8 h). La resolución baja en cada etapa y los mapas de rasgos aumentan.',
      'sam.ind': '<b>1 · La indicación</b>: un recuadro y un punto, tomados de {de}.', 'sam.cand': '<b>2 · Tres candidatas</b>', 'sam.iou': 'IoU est.', 'sam.eleg': '<b>3 · La elegida</b>: la de mayor IoU estimada ({i}).',
      'sam.explica': 'Modelo fundacional: no se entrena con nuestras flores; segmenta lo que se le indica. Es el que más se acerca a la referencia (IoU mediana 0,989), pero hereda la indicación de las reglas.',
      'co.petalo': '<b>Pétalo</b> · calibrado con {f}', 'co.grupo': '<b>Grupo de color:</b> {g}', 'co.jpg': 'Foto JPG: color no calibrado como con el RAW.', 'co.paleta': '<b>Paleta de esta flor</b> en los cuatro colores comunes de la colección (F-52)', 'co.media': 'Media de la colección',
      'co.th': ['Accesión', 'Rep.', 'Código RHS', 'Grupo de la carta', 'L*', 'a*', 'b*', 'ΔE'],
      'co.explica': 'No es una conversión al código RHS: la tabla de equivalencias entre la carta y CIELAB no está disponible (P-05). Son las cinco flores de la colección con el color calibrado más parecido, con el código que se les anotó a mano. En la nube, cada punto es una flor del violeta azulado; los amarillos, las más parecidas; la línea, la L* de esta flor.',
      'co.eje_x': 'número RHS del estandarte (violeta azulado)', 'co.eje_y': 'L* del pétalo', 'co.linea': 'L* de esta flor',
      'pie.texto': 'Las cifras salen de <code>docs/cifras_clave.csv</code> (F-21) · Banco de germoplasma de la Alianza de Bioversity International y el CIAT · Proyecto final de Sistemas Inteligentes, Pontificia Universidad Javeriana Cali', 'pie.repo': 'Repositorio →'
    },
    en: {
      'titulo.pagina': 'Manual measurement, machine learning and deep learning · Clitoria ternatea',
      'nav.inicio': 'Home', 'nav.coleccion': 'The collection', 'nav.flujos': 'Workflows', 'nav.medir': 'Measure a flower', 'nav.api': 'API', 'nav.repo': 'Repository', 'nav.idioma': 'ES', 'nav.idioma_t': 'Leer en español',
      'hero.ceja': 'Image-based phenotyping · <i>Clitoria ternatea</i> · Alliance Bioversity–CIAT',
      'hero.titulo': 'Manual measurement, machine learning and deep learning models to understand floral morphological variation in the <i>Clitoria ternatea</i> collection of the Alliance of Bioversity International and CIAT',
      'hero.cuerpo': 'Rules, Random Forest, U-Net and SAM agree on the flower mask (IoU from <span data-cifra="SG-13" data-dec="3">…</span> to <span data-cifra="SG-19" data-dec="3">…</span>). After calibration, the image measures flower length with a median error of <span data-cifra="TM-51" data-dec="1">…</span> mm against the caliper and orders the colours of the RHS chart, across 804 photos of 126 accessions.',
      'hero.hallazgo': 'Finding · mask quality does not predict the error against the caliper (ρ = <span data-cifra="TM-65" data-dec="2">…</span>)',
      'hero.medir': 'Measure a flower', 'hero.explorar': 'Explore the collection', 'hero.github': 'Code on GitHub',
      'm.sg19': 'SAM IoU against the reference (SG-19)', 'm.tm51': 'median length error after calibration (TM-51)', 'm.cr02': 'petal L* against the RHS chart (CR-02)', 'm.es01': 'collection structure in 4 groups (ES-01)',
      'flor.cargando': 'Loading the flower…', 'flor.sin_webgl': 'This browser has no WebGL: the flower cannot be drawn.', 'flor.pista': 'Drag to turn it · hover to separate its organs',
      'flor.separar': 'Separate the organs', 'flor.unir': 'Join the organs',
      'flor.nota': 'Outline, size and colour: measured on {foto} ({acc}). Curvature and parts hidden from the front: following the botanical description in the floras.',
      'org.estandarte': 'Standard', 'org.alas': 'Wings', 'org.quilla': 'Keel', 'org.caliz': 'Calyx and bracteoles', 'org.pedunculo': 'Pedicel',
      'org.t.estandarte': 'size · parts', 'org.t.alas': 'morphology', 'org.t.quilla': 'morphology', 'org.t.caliz': 'parts', 'org.t.pedunculo': 'axis · F-46',
      'org.x.estandarte': 'This flower: length {largo} mm and width {ancho} mm with the caliper (accession mean). Its light zone: the Random Forest outlines it with IoU <span class="num">{pt05}</span>, against {pt04} for the rules.',
      'org.x.alas': 'Wing width with the caliper: <span class="num">{ala}</span> mm in this accession. The enlarged-wing variety (wing over twice the median) includes {va85} accessions.',
      'org.x.quilla': 'Elliptic and falcate, hidden between the wings. It is not measured in the image: from the front, the wings cover it.',
      'org.x.caliz': 'A funnel with five lobes and two bracteoles at its base. Green parts: IoU <span class="num">{pt10}</span> with the Random Forest, against {pt09} for the rules.',
      'org.x.pedunculo': 'The axis runs from the pedicel tip to the centroid: calibrated length has a median error of <span class="num">{tm51}</span> mm, {tm53} % of the flower.',
      'col.rotulo': 'The collection', 'col.titulo': '126 accessions: where they come from and what they look like',
      'col.sub': 'Each point is an accession, at its passport coordinates or, if it has none, at the centre of its country of origin. Click a point to see its flowers, its collecting data and its descriptors.',
      'col.colorear': 'Colour by', 'col.buscar': 'Search accession (e.g. CIAT32162)', 'col.vacia': 'Pick a point on the map or search for an accession.', 'col.sin_origen': 'Unknown origin', 'col.todas_origen': 'All accessions have an origin.',
      'col.c.acc': 'accessions', 'col.c.pas': 'with passport coordinates', 'col.c.cen': 'placed at the centre of their country', 'col.c.sin': 'of unknown origin', 'col.c.paises': 'countries',
      'modo.real': 'actual petal colour', 'modo.tipo': 'floral type', 'modo.rhs': 'RHS group', 'modo.conjunto': 'data split', 'ley.real': 'calibrated petal colour (median)',
      'ley.nota': 'Solid outline: passport coordinates · dashed: country centre', 'col.sin_pais': 'no country', 'col.origen_desc': 'unknown origin', 'col.sin_foto': 'no flower photo', 'col.foto_no': 'photo not available',
      'f.colecta': 'Collecting and passport', 'f.coords': 'Coordinates', 'f.elev': 'Elevation', 'f.fecha': 'Collecting date', 'f.adq': 'Acquisition', 'f.estado': 'Biological status', 'f.nombre': 'Name', 'f.donante': 'Donor', 'f.inst': 'Institute',
      'f.flor': 'Flower', 'f.largo_cal': 'Length (caliper)', 'f.ancho_cal': 'Width (caliper)', 'f.largo_img': 'Length (image)', 'f.color': 'Petal colour', 'f.rhs': 'RHS code', 'f.grupo': 'Colour group', 'f.particion': 'Data split', 'f.flor_de': 'Flower of {acc}',
      'flu.rotulo': 'Methodology', 'flu.titulo': 'The workflows, step by step', 'flu.sub': 'Interactive diagrams (Archify): click a step to see its explanation, its decision and its figures.',
      'flu.foto': 'From photo to measurement', 'flu.diseno': 'How we evaluate without leakage',
      'med.rotulo': 'Demonstration · inference', 'med.titulo': 'Measure a flower with the four methods',
      'med.sub': 'Pick a flower from the test accessions (never used for training) or upload a photo. The four methods run live on this computer\'s CPU; when they finish, every step can be explored.',
      'med.prueba': 'A test flower', 'med.subir': 'or upload a photo', 'med.soltar': 'Drop a RAW (.CR3) or a JPG, or click',
      'med.aviso_jpg': 'With a JPG or a phone photo, colour is not calibrated as with the RAW; without the 2 cm square, millimetres are not reliable; and the models learned on the photo box\'s grey background.',
      'med.analizar': 'Analyse with the four methods', 'med.term': 'measure_flower · four methods · CPU', 'med.esperando': '$ waiting for a flower…',
      'med.juntas': 'The four masks:', 'med.reglas': 'rules', 'med.consultando': 'checking the models…',
      'est.listos': 'the four models are loaded', 'est.cargando': 'loading the four models (the first time takes about 30 s)…', 'est.sin': 'the models will load when you analyse', 'est.error': 'error loading the models: {e}',
      'ej.tipica': 'test, typical error', 'ej.prueba': 'test', 'ej.pequena': 'test, small white', 'ej.sincarta': 'test, no chart',
      'med.fallo': 'the analysis failed: {e}', 'med.listos': 'results ready', 'med.total': '{s} s in total',
      'med.error': 'error: {l} and {a} mm', 'med.lxa': 'length × width, calibrated', 'med.cal': 'Caliper · {acc}', 'med.sincal': 'No manual measurement', 'med.cal_x': 'the manual measurement of this flower', 'med.sincal_x': 'new flower: no caliper to compare with', 'med.sinmedida': 'no measurement',
      'tab.reglas': 'Rules', 'tab.rf': 'Random Forest', 'tab.unet': 'U-Net', 'tab.sam': 'SAM', 'tab.color': 'Colour and RHS chart',
      'r.foto': '<b>1 · The photo</b>, turned with the pedicel down.', 'r.dist': '<b>2 · Distance to a local background</b> (colour polynomial): light = far from the background.', 'r.umbral': '<b>3 · Threshold k</b>: the method picks where the area stops falling.',
      'r.explica': 'No training. It sweeps the threshold from 2 to 40 times the background spread, picks k = {k} and removes the shadow attached to the edge ({s} mm²).', 'r.sin': 'The rules gave no mask for this photo: {e}',
      'r.eje_k': 'threshold k', 'r.eje_area': 'area (mm²)', 'r.elegido': 'chosen: k = {k}',
      'rf.rasgo': '<b>1 · A per-pixel feature</b> (4 of {n}):', 'rf.prob': '<b>2 · Flower probability</b>: the share of the 100 trees voting «flower».', 'rf.umbral': '<b>3 · Probability threshold</b>', 'umbral': 'threshold',
      'rf.explica': 'Machine learning: it learned from the classical method\'s masks; hyperparameters by nested cross-validation grouped by accession (10 of 24 combinations; the same one chosen in the 5 folds).',
      'rasgo.L': 'lightness (L*)', 'rasgo.b': 'blue-yellow axis (b*)', 'rasgo.L_std4': 'texture: local variation of L*', 'rasgo.dist_fondo': 'distance to the background colour',
      'un.etapa': '<b>1 · Encoder stage</b>', 'un.etapa_x': '· 1/{f} of the resolution, {c} maps', 'etapa': 'stage', 'un.prob': '<b>2 · Flower probability</b> from the U-shaped decoder.',
      'un.explica': 'Deep learning: MobileNetV2 encoder pretrained on ImageNet and a U-shaped decoder, trained on CPU (12.8 h). Resolution drops at each stage while feature maps increase.',
      'sam.ind': '<b>1 · The prompt</b>: a box and a point, taken from {de}.', 'sam.cand': '<b>2 · Three candidates</b>', 'sam.iou': 'est. IoU', 'sam.eleg': '<b>3 · The chosen one</b>: the highest estimated IoU ({i}).',
      'sam.explica': 'Foundation model: not trained on our flowers; it segments what it is prompted with. It comes closest to the reference (median IoU 0.989), but it inherits the prompt from the rules.',
      'co.petalo': '<b>Petal</b> · calibrated with {f}', 'co.grupo': '<b>Colour group:</b> {g}', 'co.jpg': 'JPG photo: colour not calibrated as with the RAW.', 'co.paleta': '<b>This flower\'s palette</b> in the collection\'s four common colours (F-52)', 'co.media': 'Collection mean',
      'co.th': ['Accession', 'Rep.', 'RHS code', 'Chart group', 'L*', 'a*', 'b*', 'ΔE'],
      'co.explica': 'This is not a conversion to an RHS code: the table of equivalences between the chart and CIELAB is not available (P-05). These are the five flowers in the collection with the most similar calibrated colour, with the code recorded by hand. In the cloud, each point is a violet-blue flower; the yellow ones, the most similar; the line, this flower\'s L*.',
      'co.eje_x': 'RHS number of the standard (violet-blue)', 'co.eje_y': 'petal L*', 'co.linea': 'this flower\'s L*',
      'pie.texto': 'Figures come from <code>docs/cifras_clave.csv</code> (F-21) · Genebank of the Alliance of Bioversity International and CIAT · Final project, Intelligent Systems, Pontificia Universidad Javeriana Cali', 'pie.repo': 'Repository →'
    }
  };
  var V = {   /* valores que llegan de la API en español */
    tipo: { 'de color': 'coloured', 'alas agrandadas': 'enlarged wings', 'blanca grande': 'large white', 'blanca pequeña': 'small white' },
    fuente: { 'pasaporte': 'passport', 'centro del país (aproximada)': 'country centre (approximate)' },
    conjunto: { 'prueba': 'test', 'validación': 'validation', 'validacion': 'validation', 'entrenamiento': 'training' },
    grupo: { 'azul': 'blue', 'blanca/crema': 'white/cream', 'blanca o crema': 'white or cream', 'purpura oscura': 'dark purple', 'púrpura oscura': 'dark purple' },
    rhs: { 'violeta azulado': 'violet-blue', 'blanco': 'white', 'azul': 'blue', 'violeta': 'violet', 'púrpura y rojo púrpura': 'purple and red-purple' },
    estado: { 'silvestre': 'wild', 'silvestre natural': 'natural wild', 'silvestre seminatural': 'semi-natural wild', 'silvestre seminatural, hábitat sembrado': 'semi-natural, sown', 'maleza': 'weedy',
              'cultivar tradicional o variedad local': 'traditional cultivar or landrace', 'material de mejoramiento o investigación': 'breeding or research material', 'línea de mejoramiento': 'breeding line', 'cultivar mejorado': 'improved cultivar', 'otro': 'other' },
    fuente_gris: { 'carta': 'the chart', 'fondo': 'the background' },
    indicacion: { 'las reglas': 'the rules', 'la U-Net (las reglas fallaron)': 'the U-Net (the rules failed)' },
    paleta: { 'violeta': 'violet', 'blanco': 'white', 'verde': 'green', 'violeta claro': 'light violet', 'verde amarillento': 'yellowish green', 'zona clara': 'light zone' }
  };
  var LOG = [   /* la terminal de medir: frases del motor (app/motor.py) y del servidor */
    [/cargando los cuatro modelos \(solo la primera vez\)…/, 'loading the four models (first time only)…'],
    [/^leyendo (\S+) \((RAW|JPG)\): (\d+) x (\d+) px/, 'reading $1 ($2): $3 x $4 px'],
    [/carta de color: detectada/, 'colour chart: detected'], [/carta de color: no detectada/, 'colour chart: not detected'],
    [/\(cuadro de 2 cm\)/, '(2 cm square)'], [/\(sin cuadro: escala del fotobox, no fiable con otra cámara\)/, '(no square: photo box scale, unreliable with another camera)'], [/· escala /, '· scale '],
    [/reglas: fondo local \(polinomio Lab\) y barrido del umbral k = 2…40/, 'rules: local background (Lab polynomial) and threshold sweep k = 2…40'],
    [/reglas: umbral elegido k = (\d+) · sombra retirada (\d+) mm²/, 'rules: chosen threshold k = $1 · shadow removed $2 mm²'],
    [/random forest: 31 rasgos por píxel \(color, textura, bordes, distancia al fondo\)/, 'random forest: 31 features per pixel (colour, texture, edges, distance to background)'],
    [/random forest: 100 árboles votan píxel a píxel/, 'random forest: 100 trees vote pixel by pixel'],
    [/u-net: codificador MobileNetV2 \(5 etapas\) y decodificador en U/, 'u-net: MobileNetV2 encoder (5 stages) and U-shaped decoder'],
    [/u-net: probabilidad de flor en cada píxel/, 'u-net: flower probability at each pixel'],
    [/sam: codificando la imagen \(ViT-B\) e indicación tomada de las reglas/, 'sam: encoding the image (ViT-B) with a prompt taken from the rules'],
    [/sam: 3 candidatas; elegida la (\d+) \(IoU estimada ([\d.]+)\)/, 'sam: 3 candidates; chose number $1 (estimated IoU $2)'],
    [/medidas \(F-46, calibradas F-48\): U-Net largo ([\d.]+) mm · ancho ([\d.]+) mm/, 'measurements (F-46, calibrated F-48): U-Net length $1 mm · width $2 mm'],
    [/color del pétalo:/, 'petal colour:'], [/púrpura oscura/, 'dark purple'], [/blanca o crema/, 'white or cream'], [/· azul$/, '· blue'],
    [/>listo<\/span> en ([\d.]+) s/, '>done</span> in $1 s'], [/>resultados listos</, '>results ready<']
  ];
  function T(k, vars) {
    var s = (D[LANG] && D[LANG][k] !== undefined) ? D[LANG][k] : (D.es[k] !== undefined ? D.es[k] : k);
    if (typeof s === 'string' && vars) s = s.replace(/\{(\w+)\}/g, function (m, n) { return vars[n] !== undefined && vars[n] !== null ? vars[n] : '—'; });
    return s;
  }
  function TV(cat, v) { if (LANG === 'es' || v === null || v === undefined) return v; var m = V[cat] || {}; return m[v] !== undefined ? m[v] : v; }
  function traducirLog(html) { if (LANG === 'es') return html; LOG.forEach(function (r) { html = html.replace(r[0], r[1]); }); return html; }
  function aplicar() {
    document.title = T('titulo.pagina');
    document.querySelectorAll('[data-t]').forEach(function (el) { el.textContent = T(el.dataset.t); });
    document.querySelectorAll('[data-th]').forEach(function (el) { el.innerHTML = T(el.dataset.th); });
    document.querySelectorAll('[data-tp]').forEach(function (el) { el.setAttribute('placeholder', T(el.dataset.tp)); });
    document.querySelectorAll('[data-tt]').forEach(function (el) { el.setAttribute('title', T(el.dataset.tt)); });
  }
  function cambiar() { var nuevo = LANG === 'es' ? 'en' : 'es'; try { localStorage.setItem('idioma', nuevo); } catch (e) { /* nada */ } location.hash = nuevo; location.reload(); }
  window.LANG = LANG; window.T = T; window.TV = TV; window.traducirLog = traducirLog; window.cambiarIdioma = cambiar;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', aplicar); else aplicar();
})();
