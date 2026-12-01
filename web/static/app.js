// destino: web/static/app.js
/* Sitio del proyecto: cifras de la portada, la flor 3D, el mapa de la colección (D3, sin teselas en línea) y los flujos de Archify.
   Todos los textos pasan por T() y TV() (textos.js). */
(function () {
  'use strict';
  var $ = function (s) { return document.querySelector(s); };
  var coma = LANG === 'es';
  var num = function (x, d) { if (x === null || x === undefined || isNaN(x)) return '—'; var s = Number(x).toFixed(d); return (coma ? s.replace('.', ',') : s).replace('-', '−'); };
  var pct = function (x) { return x === null || x === undefined ? '—' : Math.round(x * 100) + ' %'; };
  var reducido = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function api(u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error(u + ' → ' + r.status); return r.json(); }); }
  function esc(s) { return String(s === null || s === undefined ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  /* ---------- navegación: sección activa y foco del piso ---------- */
  var enlaces = Array.prototype.slice.call(document.querySelectorAll('.nav nav a[href^="#"]'));
  var obs = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) enlaces.forEach(function (a) { a.classList.toggle('activo', a.getAttribute('href') === '#' + e.target.id); }); }); }, { rootMargin: '-45% 0px -50% 0px' });
  ['inicio', 'coleccion', 'flujos', 'medir'].forEach(function (id) { var s = document.getElementById(id); if (s) obs.observe(s); });
  var hero = $('#inicio');
  hero.addEventListener('pointermove', function (e) { var r = hero.getBoundingClientRect(); hero.style.setProperty('--mx', (e.clientX - r.left) + 'px'); hero.style.setProperty('--my', (e.clientY - r.top) + 'px'); });
  hero.addEventListener('pointerleave', function () { hero.style.setProperty('--mx', '-999px'); });

  /* ---------- portada: cifras y flor ---------- */
  Promise.all([api('/api/resumen'), api('/api/flor3d/IMG_0469')]).then(function (r) {
    var R = r[0], F = r[1], C = function (id) { return R.cifras[id] ? R.cifras[id].valor : null; };
    document.querySelectorAll('[data-cifra]').forEach(function (el) { el.textContent = num(C(el.dataset.cifra), +el.dataset.dec); });
    var M = [[C('SG-19'), 3, '', '', 'm.sg19'], [C('TM-51'), 1, '', ' mm', 'm.tm51'], [C('CR-02'), 2, 'ρ ', '', 'm.cr02'], [C('ES-01'), 2, 'ARI ', '', 'm.es01']];
    M.forEach(function (m, i) {
      var el = document.createElement('div'); el.className = 'metrica sube'; el.style.animationDelay = (0.3 + 0.08 * i) + 's';
      el.innerHTML = '<div class="valor"><span class="pre">' + m[2] + '</span><span class="n">' + num(0, m[1]) + '</span><span class="suf">' + m[3] + '</span></div><div class="etq">' + T(m[4]) + '</div>';
      $('#metricas').appendChild(el);
      var n = el.querySelector('.n'), t0 = performance.now() + 450 + i * 90;
      (function paso(ahora) { var k = reducido || m[0] === null ? 1 : Math.min(1, Math.max(0, (ahora - t0) / 1400)); n.textContent = num((m[0] || 0) * (1 - Math.pow(1 - k, 3)), m[1]); if (k < 1) requestAnimationFrame(paso); })(performance.now());
    });
    var Md = F.medidas || {}, acc = F.accesion || '';
    $('#nota-flor').textContent = T('flor.nota', { foto: F.foto, acc: acc });
    var org = function (o, lado, vars) { return { organo: o, lado: lado, tag: T('org.t.' + o), titulo: T('org.' + o), texto: T('org.x.' + o, vars) }; };
    window.iniciarFlor(F, [
      org('estandarte', 1, { largo: num(Md.largo_cal, 1), ancho: num(Md.ancho_cal, 1), pt05: num(C('PT-05'), 2), pt04: num(C('PT-04'), 2) }),
      org('alas', -1, { ala: num(Md.ala_ancho_cal, 1), va85: num(C('VA-85'), 0) }),
      org('quilla', 1, {}),
      org('caliz', -1, { pt10: num(C('PT-10'), 2), pt09: num(C('PT-09'), 2) }),
      org('pedunculo', 1, { tm51: num(C('TM-51'), 1), tm53: num(C('TM-53'), 1) })
    ]);
  }).catch(function (e) { $('#cargando').textContent = e.message; console.error(e); });

  /* ---------- la colección: mapa ---------- */
  var COLOR_TIPO = { 'de color': '#2A9F72', 'alas agrandadas': '#F4C81E', 'blanca grande': '#E4E9EE', 'blanca pequeña': '#C7CC38' };
  var CONJ = { 'prueba': '#F4C81E', 'validación': '#8FBE41', 'validacion': '#8FBE41', 'entrenamiento': '#2A9F72' };
  var PALETA = ['#F4C81E', '#8FBE41', '#2A9F72', '#E4E9EE', '#C7CC38', '#52B06B', '#14876B', '#0B6353', '#AEB6C0'];
  var MODOS = {
    real: { color: function (a) { return a.color ? a.color.hex : '#5A6472'; }, leyenda: function () { return [[T('ley.real'), 'linear-gradient(135deg,#3F3A93,#6F64C4,#EDEBE4)']]; } },
    tipo: { color: function (a) { return COLOR_TIPO[a.tipo] || '#5A6472'; }, leyenda: function () { return Object.keys(COLOR_TIPO).map(function (k) { return [TV('tipo', k), COLOR_TIPO[k]]; }); } },
    rhs: { color: null, leyenda: null },
    conjunto: { color: function (a) { return CONJ[(a.conjunto || '').toLowerCase()] || '#5A6472'; }, leyenda: function () { return [[TV('conjunto', 'prueba'), '#F4C81E'], [TV('conjunto', 'validación'), '#8FBE41'], [TV('conjunto', 'entrenamiento'), '#2A9F72']]; } }
  };
  var modo = 'real', ACC = [], sel = null;

  api('/api/coleccion').then(function (r) {
    ACC = r.accesiones;
    var grupos = Array.from(new Set(ACC.map(function (a) { return a.rhs_grupo; }).filter(Boolean))).sort();
    var CR = {}; grupos.forEach(function (g, i) { CR[g] = PALETA[i % PALETA.length]; });
    MODOS.rhs.color = function (a) { return CR[a.rhs_grupo] || '#5A6472'; };
    MODOS.rhs.leyenda = function () { return grupos.map(function (g) { return [TV('rhs', g), CR[g]]; }); };
    var con = ACC.filter(function (a) { return a.lat !== null && a.lon !== null; }), sin = ACC.filter(function (a) { return a.lat === null || a.lon === null; });
    var nPas = con.filter(function (a) { return a.coord_fuente === 'pasaporte'; }).length, paisesN = new Set(ACC.map(function (a) { return a.pais; }).filter(Boolean)).size;
    $('#cifras-mapa').innerHTML = [[ACC.length, 'col.c.acc'], [nPas, 'col.c.pas'], [con.length - nPas, 'col.c.cen'], [sin.length, 'col.c.sin'], [paisesN, 'col.c.paises']]
      .map(function (c) { return '<div><b>' + c[0] + '</b><span>' + T(c[1]) + '</span></div>'; }).join('');
    Object.keys(MODOS).forEach(function (k) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'chip' + (k === modo ? ' on' : ''); b.textContent = T('modo.' + k);
      b.addEventListener('click', function () { modo = k; document.querySelectorAll('#modos .chip').forEach(function (c) { c.classList.toggle('on', c === b); }); pintar(); });
      $('#modos').appendChild(b);
    });
    sin.forEach(function (a) { var b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = a.accesion; b.addEventListener('click', function () { mostrar(a); }); $('#sin-origen').appendChild(b); });
    if (!sin.length) $('#sin-origen').innerHTML = '<span class="etq-chip">' + T('col.todas_origen') + '</span>';
    dibujarMapa(con);
  }).catch(function (e) { $('#ficha').innerHTML = '<div class="ficha-vacia">' + esc(e.message) + '</div>'; console.error(e); });

  var svg, gMapa, puntos, zoom, proj, kZoom = 1;
  function dibujarMapa(con) {
    svg = d3.select('#mapa'); var caja = document.getElementById('mapa').getBoundingClientRect(), W = caja.width, H = caja.height;
    proj = d3.geoNaturalEarth1().fitExtent([[12, 12], [W - 12, H - 12]], { type: 'Sphere' });
    var ruta = d3.geoPath(proj);
    gMapa = svg.append('g');
    gMapa.append('path').attr('class', 'esfera').attr('d', ruta({ type: 'Sphere' }));
    gMapa.append('path').attr('class', 'reticula').attr('d', ruta(d3.geoGraticule10()));
    var conPais = new Set(ACC.map(function (a) { return (a.pais || '').toLowerCase(); }));
    gMapa.append('g').selectAll('path').data(window.PAISES.features).join('path')
      .attr('class', function (f) { var p = f.properties; return 'pais' + ([p.NAME_ES, p.NAME, p.NAME_EN].some(function (n) { return n && conPais.has(n.toLowerCase()); }) ? ' con' : ''); })
      .attr('d', ruta);
    puntos = gMapa.append('g').selectAll('circle').data(con).join('circle')
      .attr('class', function (a) { return 'acc' + (a.coord_fuente === 'pasaporte' ? '' : ' aprox'); })
      .attr('cx', function (a) { return proj([a.lon, a.lat])[0]; }).attr('cy', function (a) { return proj([a.lon, a.lat])[1]; }).attr('r', 5.5)
      .on('mouseenter', function (e, a) { var t = $('#tooltip'); t.innerHTML = '<b>' + esc(a.accesion) + '</b> · ' + esc(a.pais || T('col.sin_pais')) + (a.tipo ? ' · ' + esc(TV('tipo', a.tipo)) : ''); t.style.opacity = 1; })
      .on('mousemove', function (e) { var r = document.querySelector('.mapa-caja').getBoundingClientRect(), t = $('#tooltip'); t.style.left = (e.clientX - r.left + 14) + 'px'; t.style.top = (e.clientY - r.top + 10) + 'px'; })
      .on('mouseleave', function () { $('#tooltip').style.opacity = 0; })
      .on('click', function (e, a) { mostrar(a); });
    zoom = d3.zoom().scaleExtent([1, 14]).on('zoom', function (e) { kZoom = e.transform.k; gMapa.attr('transform', e.transform); puntos.attr('r', function (a) { return (a === sel ? 8.5 : 5.5) / Math.sqrt(kZoom); }).attr('stroke-width', 1 / Math.sqrt(kZoom)); });
    svg.call(zoom);
    $('#zmas').onclick = function () { svg.transition().duration(350).call(zoom.scaleBy, 1.6); };
    $('#zmenos').onclick = function () { svg.transition().duration(350).call(zoom.scaleBy, 1 / 1.6); };
    $('#zcero').onclick = function () { svg.transition().duration(500).call(zoom.transform, d3.zoomIdentity); };
    pintar();
    $('#buscar').addEventListener('keydown', function (e) {
      if (e.key !== 'Enter') return;
      var q = this.value.replace(/[\s\-_.]/g, '').toUpperCase(), a = ACC.find(function (x) { return x.accesion.replace(/[\s\-_.]/g, '').toUpperCase().indexOf(q) >= 0; });
      if (a) mostrar(a, true);
    });
  }
  function pintar() {
    if (!puntos) return;
    var m = MODOS[modo]; puntos.attr('fill', m.color);
    $('#leyenda').innerHTML = m.leyenda().map(function (l) { return '<div><i style="background:' + l[1] + '"></i>' + esc(l[0]) + '</div>'; }).join('') + '<div class="nota">' + T('ley.nota') + '</div>';
  }
  function fecha(v) {
    if (v === null || v === undefined || v === '') return null;
    var s = String(v).replace(/\.0+$/, '').replace(/-+$/, '');
    if (/^\d{8}$/.test(s)) return s.slice(0, 4) + '-' + s.slice(4, 6) + '-' + s.slice(6);
    if (/^\d{6}$/.test(s)) return s.slice(0, 4) + '-' + s.slice(4, 6);
    return s;
  }
  function mostrar(a, centrar) {
    sel = a;
    if (puntos) puntos.classed('sel', function (x) { return x === a; }).attr('r', function (x) { return (x === a ? 8.5 : 5.5) / Math.sqrt(kZoom); });
    if (centrar && a.lat !== null && proj) { var p = proj([a.lon, a.lat]), caja = document.getElementById('mapa').getBoundingClientRect(); svg.transition().duration(700).call(zoom.transform, d3.zoomIdentity.translate(caja.width / 2, caja.height / 2).scale(4).translate(-p[0], -p[1])); }
    var col = a.tipo ? (COLOR_TIPO[a.tipo] || '#8A93A0') : '#8A93A0';
    var fila = function (k, v) { return v === null || v === undefined || v === '' ? '' : '<dt>' + T(k) + '</dt><dd>' + v + '</dd>'; };
    var coords = a.lat !== null ? num(a.lat, 3) + ', ' + num(a.lon, 3) + ' <span style="color:var(--suave)">(' + esc(TV('fuente', a.coord_fuente)) + ')</span>' : null;
    var color = a.color ? '<span class="muestra-color" style="background:' + a.color.hex + '"></span>L* ' + num(a.color.L, 0) + ' · a* ' + num(a.color.a, 0) + ' · b* ' + num(a.color.b, 0) : null;
    var fotos = a.fotos || [];
    var h = '<h3>' + esc(a.accesion) + '</h3><div class="lugar">' + esc(a.pais || T('col.origen_desc')) + (a.sitio ? ' · ' + esc(a.sitio) : '') + '</div>' +
      (a.tipo ? '<span class="etiqueta" style="color:' + col + ';border-color:' + col + '">' + esc(TV('tipo', a.tipo)) + '</span>' : '') +
      '<div class="foto-grande" id="foto-grande">' + (fotos.length ? '<img alt="' + esc(T('f.flor_de', { acc: a.accesion })) + '" src="/api/foto/' + fotos[0] + '">' : '<span class="sinfoto">' + T('col.sin_foto') + '</span>') + '</div>' +
      (fotos.length > 1 ? '<div class="miniaturas">' + fotos.map(function (f, i) { return '<button type="button" class="' + (i ? '' : 'on') + '" data-f="' + f + '"><img alt="" src="/api/foto/' + f + '?tam=160"></button>'; }).join('') + '</div>' : '') +
      '<div class="bloque"><h4>' + T('f.colecta') + '</h4><dl>' + fila('f.coords', coords) + fila('f.elev', a.elevacion !== null && a.elevacion !== undefined ? Math.round(a.elevacion) + ' m' : null) +
      fila('f.fecha', esc(fecha(a.fecha_colecta) || '')) + fila('f.adq', esc(fecha(a.fecha_adquisicion) || '')) + fila('f.estado', esc(TV('estado', a.estado) || '')) +
      fila('f.nombre', esc(a.nombre || '')) + fila('f.donante', esc(a.donante || '')) + fila('f.inst', esc(a.instituto || '')) + '</dl></div>' +
      '<div class="bloque"><h4>' + T('f.flor') + '</h4><dl>' + fila('f.largo_cal', a.largo_manual !== null ? num(a.largo_manual, 1) + ' mm' : null) + fila('f.ancho_cal', a.ancho_manual !== null ? num(a.ancho_manual, 1) + ' mm' : null) +
      fila('f.largo_img', a.largo_imagen !== null ? num(a.largo_imagen, 1) + ' mm' : null) + fila('f.color', color) + fila('f.rhs', esc(a.rhs_codigo || '') + (a.rhs_grupo ? ' <span style="color:var(--suave)">(' + esc(TV('rhs', a.rhs_grupo)) + ')</span>' : '')) +
      fila('f.grupo', esc(TV('grupo', a.grupo_color) || '')) + fila('f.particion', esc(TV('conjunto', a.conjunto) || '')) + '</dl></div>';
    $('#ficha').innerHTML = h;
    document.querySelectorAll('.miniaturas button').forEach(function (b) {
      b.addEventListener('click', function () { document.querySelectorAll('.miniaturas button').forEach(function (x) { x.classList.toggle('on', x === b); }); $('#foto-grande').innerHTML = '<img alt="" src="/api/foto/' + b.dataset.f + '">'; });
    });
    var img = document.querySelector('#foto-grande img'); if (img) img.onerror = function () { $('#foto-grande').innerHTML = '<span class="sinfoto">' + T('col.foto_no') + '</span>'; };
  }

  /* ---------- flujos de Archify, en el idioma de la página ---------- */
  var suf = LANG === 'en' ? '_en' : '';
  var FLUJOS = [['flu.foto', '/flujos/foto_medida' + suf + '.html'], ['flu.diseno', '/flujos/diseno_sin_fuga' + suf + '.html']];
  FLUJOS.forEach(function (f, i) {
    var b = document.createElement('button'); b.type = 'button'; b.className = 'chip' + (i ? '' : ' on'); b.textContent = T(f[0]);
    b.addEventListener('click', function () { document.querySelectorAll('#pestanas .chip').forEach(function (c) { c.classList.toggle('on', c === b); }); $('#flujo').src = f[1]; });
    $('#pestanas').appendChild(b);
  });
  $('#flujo').src = FLUJOS[0][1];
})();
