// destino: web/static/medir.js
/* Medir una flor dentro del sitio: lanza el análisis (POST /api/medir), muestra el registro en vivo (Server-Sent Events) y, al terminar,
   una pestaña por método con sus pasos y controles (umbral de las reglas en el servidor; umbrales de probabilidad y candidatas de SAM en el navegador).
   Todos los textos pasan por T(); la terminal, por traducirLog(). */
(function () {
  'use strict';
  var $ = function (s) { return document.querySelector(s); };
  var coma = LANG === 'es';
  var num = function (x, d) { if (x === null || x === undefined || isNaN(x)) return '—'; var s = Number(x).toFixed(d); return (coma ? s.replace('.', ',') : s).replace('-', '−'); };
  var COL = { clasico: '#8A93A0', rf: '#8FBE41', unet: '#2A9F72', sam: '#0B6353' };
  var NOTA = { 'prueba, error típico': 'ej.tipica', 'prueba': 'ej.prueba', 'prueba, blanca pequeña': 'ej.pequena', 'prueba, sin carta': 'ej.sincarta' };
  var elegido = null, archivo = null, trabajo = null, RES = null;

  /* ---------- estado de los modelos y ejemplos ---------- */
  function estado() {
    fetch('/api/medir/estado').then(function (r) { return r.json(); }).then(function (e) {
      var caja = $('#estado-modelos'); caja.classList.toggle('listos', e.modelos === 'listos'); caja.classList.toggle('error', e.modelos === 'error');
      $('#estado-texto').textContent = { 'listos': T('est.listos'), 'cargando': T('est.cargando'), 'sin cargar': T('est.sin'), 'error': T('est.error', { e: e.error || '' }) }[e.modelos] || e.modelos;
      if (!$('#ejemplos').children.length) e.ejemplos.forEach(function (x) {
        var b = document.createElement('button'); b.type = 'button'; b.className = 'ejemplo';
        b.innerHTML = '<img alt="" src="/api/foto/' + x.foto + '?tam=160"><span><b>' + x.accesion + '</b><small>' + x.foto + ' · ' + T(NOTA[x.nota] || x.nota) + '</small></span>';
        b.addEventListener('click', function () { elegido = x.foto; archivo = null; $('#archivo').value = ''; $('#archivo-nombre').textContent = ''; $('#soltar').classList.remove('on'); $('#aviso-jpg').hidden = true;
          document.querySelectorAll('.ejemplo').forEach(function (y) { y.classList.toggle('on', y === b); }); $('#analizar').disabled = false; });
        $('#ejemplos').appendChild(b);
      });
      if (e.modelos === 'cargando' || e.modelos === 'sin cargar') setTimeout(estado, 2500);
    }).catch(function () { setTimeout(estado, 4000); });
  }
  estado();

  /* ---------- subir una foto ---------- */
  function tomar(f) {
    if (!f) return; archivo = f; elegido = null;
    document.querySelectorAll('.ejemplo').forEach(function (y) { y.classList.remove('on'); });
    $('#archivo-nombre').textContent = f.name + ' · ' + Math.round(f.size / 1024) + ' KB'; $('#soltar').classList.add('on');
    $('#aviso-jpg').hidden = /\.cr3$/i.test(f.name); $('#analizar').disabled = false;
  }
  $('#archivo').addEventListener('change', function () { tomar(this.files[0]); });
  var zona = $('#soltar');
  ['dragenter', 'dragover'].forEach(function (ev) { zona.addEventListener(ev, function (e) { e.preventDefault(); zona.classList.add('sobre'); }); });
  ['dragleave', 'drop'].forEach(function (ev) { zona.addEventListener(ev, function (e) { e.preventDefault(); zona.classList.remove('sobre'); }); });
  zona.addEventListener('drop', function (e) { tomar(e.dataTransfer.files[0]); });

  /* ---------- analizar y registro en vivo ---------- */
  function linea(html) {
    var d = document.createElement('div'); d.className = 'linea'; d.innerHTML = '<span class="tp">$</span> ' + traducirLog(html); $('#lineas-term').appendChild(d);
    var t = $('#terminal'); t.scrollTop = t.scrollHeight;
  }
  $('#analizar').addEventListener('click', function () {
    var fd = new FormData(); if (archivo) fd.append('archivo', archivo); else fd.append('ejemplo', elegido);
    $('#analizar').disabled = true; $('#resultado').hidden = true; $('#lineas-term').innerHTML = ''; $('#cursor').classList.remove('fuera');
    linea((LANG === 'en' ? 'measure_flower ' : 'medir_flor ') + (archivo ? archivo.name : elegido + '.CR3') + (LANG === 'en' ? ' --methods rules,random-forest,u-net,sam' : ' --metodos reglas,random-forest,u-net,sam'));
    var t0 = performance.now();
    fetch('/api/medir', { method: 'POST', body: fd }).then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.detail || r.status); return j; }); })
      .then(function (j) {
        trabajo = j.id;
        var es = new EventSource('/api/medir/' + trabajo + '/eventos');
        es.onmessage = function (e) { var d = JSON.parse(e.data); linea(d[0] + (d[1] !== null && d[1] !== undefined ? ' <span class="seg">· ' + num(d[1], 1) + ' s</span>' : '')); };
        es.addEventListener('fin', function (e) {
          es.close(); var d = JSON.parse(e.data); $('#cursor').classList.add('fuera'); $('#analizar').disabled = false;
          if (d.estado !== 'listo') { linea('<span class="err">' + T('med.fallo', { e: d.error || '' }) + '</span>'); return; }
          linea('<span class="ok">' + T('med.listos') + '</span> <span class="seg">· ' + T('med.total', { s: num((performance.now() - t0) / 1000, 1) }) + '</span>');
          fetch('/api/medir/' + trabajo).then(function (r) { return r.json(); }).then(mostrar);
        });
      })
      .catch(function (e) { linea('<span class="err">' + e.message + '</span>'); $('#cursor').classList.add('fuera'); $('#analizar').disabled = false; });
  });

  /* ---------- utilidades de imagen: umbral y máscaras en el navegador ---------- */
  function cargar(src) { return new Promise(function (ok) { var im = new Image(); im.onload = function () { ok(im); }; im.src = src; }); }
  var CACHE_PIX = {};
  function pixeles(src) {
    if (CACHE_PIX[src]) return Promise.resolve(CACHE_PIX[src]);
    return cargar(src).then(function (im) { var c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight; var x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0);
      var d = x.getImageData(0, 0, c.width, c.height).data, g = new Uint8Array(c.width * c.height); for (var i = 0; i < g.length; i++) g[i] = d[i * 4]; return (CACHE_PIX[src] = { g: g, w: c.width, h: c.height }); });
  }
  function superponer(canvas, baseSrc, mascaraSrc, umbral, color) {
    return Promise.all([cargar(baseSrc), pixeles(mascaraSrc)]).then(function (r) {
      var im = r[0], m = r[1], w = m.w, h = m.h, ctx = canvas.getContext('2d'); canvas.width = w; canvas.height = h; ctx.drawImage(im, 0, 0, w, h);
      var img = ctx.getImageData(0, 0, w, h), d = img.data, th = umbral * 255, dentro = new Uint8Array(w * h), i, x, y;
      for (i = 0; i < w * h; i++) dentro[i] = m.g[i] > th ? 1 : 0;
      var cr = parseInt(color.slice(1, 3), 16), cg = parseInt(color.slice(3, 5), 16), cb = parseInt(color.slice(5, 7), 16);
      for (y = 1; y < h - 1; y++) for (x = 1; x < w - 1; x++) {
        i = y * w + x; if (!dentro[i]) continue;
        var borde = !dentro[i - 1] || !dentro[i + 1] || !dentro[i - w] || !dentro[i + w], cerca = borde || !dentro[i - 2] || !dentro[i + 2] || !dentro[i - 2 * w] || !dentro[i + 2 * w];
        var k = i * 4;
        if (borde) { d[k] = 255; d[k + 1] = 255; d[k + 2] = 255; } else if (cerca) { d[k] = cr; d[k + 1] = cg; d[k + 2] = cb; } else { d[k] = d[k] * 0.82 + cr * 0.18; d[k + 1] = d[k + 1] * 0.82 + cg * 0.18; d[k + 2] = d[k + 2] * 0.82 + cb * 0.18; }
      }
      ctx.putImageData(img, 0, 0);
    });
  }
  function figura(contenido, pie) { return '<div class="paso"><figure>' + contenido + '</figure><div class="pie-paso">' + pie + '</div></div>'; }
  function deslizador(id, etq, min, max, paso, valor) { return '<div class="control"><span>' + etq + '</span><input type="range" id="' + id + '" min="' + min + '" max="' + max + '" step="' + paso + '" value="' + valor + '"><output id="' + id + '-v"></output></div>'; }

  /* ---------- resultados ---------- */
  var NOMBRE = { clasico: 'tab.reglas', rf: 'tab.rf', unet: 'tab.unet', sam: 'tab.sam' };
  function mostrar(R) {
    RES = R; $('#resultado').hidden = false; $('#juntas').src = R.juntas;
    var ref = R.referencia, h = '';
    ['clasico', 'rf', 'unet', 'sam'].forEach(function (k) {
      var M = R.metodos[k], nom = T(NOMBRE[k]);
      if (M.error || M.largo === null || M.largo === undefined) { h += '<div class="medida"><div class="met"><i style="--c:' + COL[k] + '"></i>' + nom + '</div><div class="e">' + (M.error || M.error_medida || T('med.sinmedida')) + '</div></div>'; return; }
      h += '<div class="medida"><div class="met"><i style="--c:' + COL[k] + '"></i>' + nom + '</div><div class="v">' + num(M.largo, 1) + ' <small>× ' + num(M.ancho, 1) + ' mm</small></div>' +
        '<div class="e">' + (ref ? T('med.error', { l: num(M.error_largo, 1), a: num(M.error_ancho, 1) }) : T('med.lxa')) + '</div></div>';
    });
    h += '<div class="medida cal"><div class="met"><i style="--c:#F4C81E"></i>' + (ref ? T('med.cal', { acc: ref.accesion }) : T('med.sincal')) + '</div>' +
      (ref ? '<div class="v">' + num(ref.cal_largo, 1) + ' <small>× ' + num(ref.cal_ancho, 1) + ' mm</small></div><div class="e">' + T('med.cal_x') + '</div>' : '<div class="e">' + T('med.sincal_x') + '</div>') + '</div>';
    $('#medidas').innerHTML = h;
    var P = [['clasico', 'tab.reglas'], ['rf', 'tab.rf'], ['unet', 'tab.unet'], ['sam', 'tab.sam'], ['color', 'tab.color']];
    $('#pestanas-medir').innerHTML = '';
    P.forEach(function (p, i) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'chip' + (i ? '' : ' on'); b.textContent = T(p[1]);
      b.addEventListener('click', function () { document.querySelectorAll('#pestanas-medir .chip').forEach(function (c) { c.classList.toggle('on', c === b); }); PANEL[p[0]](); });
      $('#pestanas-medir').appendChild(b);
    });
    PANEL.clasico();
    document.getElementById('resultado').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  var PANEL = {
    clasico: function () {
      var M = RES.metodos.clasico;
      if (!M.distancia) { $('#panel-medir').innerHTML = '<div class="explica">' + T('r.sin', { e: M.error || '' }) + '</div>'; return; }
      $('#panel-medir').innerHTML = '<div class="pasos">' +
        figura('<img src="' + RES.base + '" alt="">', T('r.foto')) +
        figura('<img src="' + M.distancia + '" alt="">', T('r.dist')) +
        figura('<img id="reglas-img" src="' + M.contorno + '" alt="">', T('r.umbral') + deslizador('k', 'k', 2, 40, 1, Math.round(M.k))) +
        '</div><svg class="curva" id="curva" width="100%" height="190"></svg><div class="explica">' + T('r.explica', { k: Math.round(M.k), s: num(M.sombra_mm2, 0) }) + '</div>';
      var temp = null, svgc = curva(M.curva, M.k);
      var actualizar = function () {
        var k = +$('#k').value; $('#k-v').textContent = k; svgc(k);
        clearTimeout(temp); temp = setTimeout(function () {
          fetch('/api/medir/' + trabajo + '/reglas/' + k).then(function (r) { return r.blob(); }).then(function (b) { $('#reglas-img').src = URL.createObjectURL(b); });
        }, 140);
      };
      $('#k').addEventListener('input', actualizar); $('#k-v').textContent = Math.round(M.k); svgc(M.k);
    },
    rf: function () {
      var M = RES.metodos.rf, claves = Object.keys(M.rasgos);
      $('#panel-medir').innerHTML = '<div class="pasos">' +
        figura('<img id="rasgo-img" src="' + M.rasgos[claves[0]] + '" alt="">', T('rf.rasgo', { n: M.n_rasgos }) + ' <select id="rasgo" class="chip">' + claves.map(function (c) { return '<option value="' + c + '">' + T('rasgo.' + c) + '</option>'; }).join('') + '</select>') +
        figura('<img src="' + M.prob + '" alt="">', T('rf.prob')) +
        figura('<canvas id="rf-c"></canvas>', T('rf.umbral') + deslizador('urf', T('umbral'), 0.05, 0.95, 0.05, 0.5)) +
        '</div><div class="explica">' + T('rf.explica') + '</div>';
      $('#rasgo').addEventListener('change', function () { $('#rasgo-img').src = M.rasgos[this.value]; });
      var f = function () { var u = +$('#urf').value; $('#urf-v').textContent = num(u, 2); superponer($('#rf-c'), RES.base, M.prob, u, COL.rf); };
      $('#urf').addEventListener('input', f); f();
    },
    unet: function () {
      var M = RES.metodos.unet;
      $('#panel-medir').innerHTML = '<div class="pasos">' +
        figura('<img id="etapa-img" src="' + M.etapas[2] + '" alt="">', T('un.etapa') + ' <span id="etapa-txt"></span>' + deslizador('etapa', T('etapa'), 1, M.etapas.length, 1, 3)) +
        figura('<img src="' + M.prob + '" alt="">', T('un.prob')) +
        figura('<canvas id="unet-c"></canvas>', T('rf.umbral') + deslizador('uun', T('umbral'), 0.05, 0.95, 0.05, 0.5)) +
        '</div><div class="explica">' + T('un.explica') + '</div>';
      var e = function () { var i = +$('#etapa').value; $('#etapa-v').textContent = i; $('#etapa-img').src = M.etapas[i - 1]; $('#etapa-txt').textContent = T('un.etapa_x', { f: Math.pow(2, i), c: M.canales[i - 1] }); };
      var u = function () { var x = +$('#uun').value; $('#uun-v').textContent = num(x, 2); superponer($('#unet-c'), RES.base, M.prob, x, COL.unet); };
      $('#etapa').addEventListener('input', e); $('#uun').addEventListener('input', u); e(); u();
    },
    sam: function () {
      var M = RES.metodos.sam, botones = M.candidatas.map(function (c, i) { return '<button type="button" class="chip' + (i === M.elegida ? ' on' : '') + '" data-i="' + i + '">' + (i + 1) + ' · ' + T('sam.iou') + ' ' + num(M.puntuaciones[i], 3) + '</button>'; }).join('');
      $('#panel-medir').innerHTML = '<div class="pasos">' +
        figura('<img src="' + M.indicacion + '" alt="">', T('sam.ind', { de: TV('indicacion', M.indicacion_de) })) +
        figura('<canvas id="sam-c"></canvas>', T('sam.cand') + '<div class="grupo-chips" id="cands" style="margin-top:6px">' + botones + '</div>') +
        figura('<img src="' + M.contorno + '" alt="">', T('sam.eleg', { i: M.elegida + 1 })) +
        '</div><div class="explica">' + T('sam.explica') + '</div>';
      var ver = function (i) { document.querySelectorAll('#cands .chip').forEach(function (b) { b.classList.toggle('on', +b.dataset.i === i); }); superponer($('#sam-c'), RES.base, M.candidatas[i], 0.5, '#F4C81E'); };
      document.querySelectorAll('#cands .chip').forEach(function (b) { b.addEventListener('click', function () { ver(+b.dataset.i); }); }); ver(M.elegida);
    },
    color: function () {
      var C = RES.color, th = T('co.th');
      var pal = function (campo) { return '<div class="barra-pal">' + C.paleta.map(function (p) { return '<span title="' + TV('paleta', p.nombre) + ' · ' + Math.round(p[campo] * 100) + ' %" style="width:' + (p[campo] * 100).toFixed(1) + '%;background:' + p.hex + '"></span>'; }).join('') + '</div>'; };
      $('#panel-medir').innerHTML = '<div class="pasos" style="grid-template-columns:260px minmax(0,1fr)">' +
        '<div class="paso"><figure style="background:' + C.hex + ';height:150px"></figure><div class="pie-paso">' + T('co.petalo', { f: TV('fuente_gris', C.fuente_gris) }) + '<br>L* ' + num(C.L, 0) + ' · a* ' + num(C.a, 0) + ' · b* ' + num(C.b, 0) + '<br>' + T('co.grupo', { g: TV('grupo', C.grupo) }) + (RES.tipo !== 'RAW' ? '<br><span style="color:#F5C27A">' + T('co.jpg') + '</span>' : '') + '</div></div>' +
        '<div><div class="pie-paso">' + T('co.paleta') + '</div>' + pal('flor') + '<div class="pie-paso" style="margin-top:8px">' + T('co.media') + '</div>' + pal('coleccion') +
        '<svg id="nube" width="100%" height="230" class="curva"></svg></div></div>' +
        '<table class="tabla-vec"><thead><tr>' + th.map(function (x) { return '<th>' + x + '</th>'; }).join('') + '</tr></thead><tbody>' +
        C.vecinos.map(function (v) { return '<tr><td>' + v.accesion + '</td><td>' + v.rep + '</td><td><b>' + v.codigo_estandarte + '</b></td><td>' + TV('rhs', v.grupo_carta) + '</td><td>' + num(v.petalo_L_primera, 0) + '</td><td>' + num(v.petalo_a_primera, 0) + '</td><td>' + num(v.petalo_b_primera, 0) + '</td><td>' + num(v.dE, 1) + '</td></tr>'; }).join('') +
        '</tbody></table><div class="explica">' + T('co.explica') + '</div>';
      nube(C);
    }
  };

  /* ---------- gráficos con D3 ---------- */
  function curva(datos, kElegido) {
    var svg = d3.select('#curva'), W = document.getElementById('curva').getBoundingClientRect().width, H = 190, m = { l: 54, r: 16, t: 14, b: 32 };
    var x = d3.scaleLinear().domain(d3.extent(datos, function (d) { return d[0]; })).range([m.l, W - m.r]), y = d3.scaleLinear().domain([0, d3.max(datos, function (d) { return d[1]; }) * 1.05]).range([H - m.b, m.t]);
    svg.append('g').attr('transform', 'translate(0,' + (H - m.b) + ')').call(d3.axisBottom(x).ticks(8)).attr('color', '#8A93A0');
    svg.append('g').attr('transform', 'translate(' + m.l + ',0)').call(d3.axisLeft(y).ticks(4)).attr('color', '#8A93A0');
    svg.append('text').attr('x', W - m.r).attr('y', H - 4).attr('text-anchor', 'end').attr('fill', '#8A93A0').attr('font-size', 11).text(T('r.eje_k'));
    svg.append('text').attr('x', m.l + 4).attr('y', m.t + 4).attr('fill', '#8A93A0').attr('font-size', 11).text(T('r.eje_area'));
    svg.append('path').datum(datos).attr('fill', 'none').attr('stroke', '#AEB6C0').attr('stroke-width', 1.6).attr('d', d3.line().x(function (d) { return x(d[0]); }).y(function (d) { return y(d[1]); }));
    svg.append('line').attr('x1', x(kElegido)).attr('x2', x(kElegido)).attr('y1', m.t).attr('y2', H - m.b).attr('stroke', '#F4C81E').attr('stroke-dasharray', '4 3');
    svg.append('text').attr('x', x(kElegido) + 5).attr('y', m.t + 12).attr('fill', '#F4C81E').attr('font-size', 11).text(T('r.elegido', { k: Math.round(kElegido) }));
    var actual = svg.append('line').attr('y1', m.t).attr('y2', H - m.b).attr('stroke', '#E4E9EE').attr('stroke-width', 1.4);
    return function (k) { actual.attr('x1', x(k)).attr('x2', x(k)); };
  }
  function nube(C) {
    var svg = d3.select('#nube'), W = document.getElementById('nube').getBoundingClientRect().width, H = 230, m = { l: 44, r: 14, t: 12, b: 34 };
    var datos = C.nube.filter(function (d) { return d.n !== null && d.L !== null; });
    if (!datos.length) return;
    var x = d3.scaleLinear().domain(d3.extent(datos, function (d) { return d.n; })).nice().range([m.l, W - m.r]), y = d3.scaleLinear().domain(d3.extent(datos.map(function (d) { return d.L; }).concat([C.L]))).nice().range([H - m.b, m.t]);
    svg.append('g').attr('transform', 'translate(0,' + (H - m.b) + ')').call(d3.axisBottom(x).ticks(7).tickFormat(d3.format('d'))).attr('color', '#8A93A0');
    svg.append('g').attr('transform', 'translate(' + m.l + ',0)').call(d3.axisLeft(y).ticks(5)).attr('color', '#8A93A0');
    svg.append('text').attr('x', W - m.r).attr('y', H - 4).attr('text-anchor', 'end').attr('fill', '#8A93A0').attr('font-size', 11).text(T('co.eje_x'));
    svg.append('text').attr('x', m.l + 4).attr('y', m.t + 4).attr('fill', '#8A93A0').attr('font-size', 11).text(T('co.eje_y'));
    var jit = function (i) { return ((i * 9301 + 49297) % 233280) / 233280 - 0.5; };
    svg.append('g').selectAll('circle').data(datos).join('circle').attr('cx', function (d, i) { return x(d.n) + jit(i) * 10; }).attr('cy', function (d) { return y(d.L); }).attr('r', 3.2).attr('fill', '#2A9F72').attr('opacity', .55)
      .append('title').text(function (d) { return d.c + ' · ' + d.a; });
    var vec = C.vecinos.filter(function (v) { return v.numero !== null; });
    svg.append('g').selectAll('circle').data(vec).join('circle').attr('cx', function (d) { return x(d.numero); }).attr('cy', function (d) { return y(d.petalo_L_primera); }).attr('r', 6).attr('fill', '#F4C81E').attr('stroke', '#fff');
    svg.append('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(C.L)).attr('y2', y(C.L)).attr('stroke', '#F4C81E').attr('stroke-dasharray', '5 4');
    svg.append('text').attr('x', W - m.r - 4).attr('y', y(C.L) - 5).attr('text-anchor', 'end').attr('fill', '#F4C81E').attr('font-size', 11).text(T('co.linea'));
  }
})();
