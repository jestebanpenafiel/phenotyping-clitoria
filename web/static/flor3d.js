// destino: web/static/flor3d.js
/* La flor de la portada como modelo botánico (WebGL, sin librerías), con cinco órganos separados: el estandarte en concha en U alrededor del centro,
   dos alas delante, la quilla entre ellas, el cáliz en embudo de cinco lóbulos con dos bractéolas, y el pedúnculo. La silueta, el tamaño y el color
   son medidos (máscara, escala y foto de IMG_0469); la curvatura y las piezas que no se ven de frente siguen la descripción de las floras.
   Datos: /api/flor3d/<foto>. Unidades: milímetros. */
window.iniciarFlor = function (F, TARJETAS) {
  'use strict';
  var lienzo = document.getElementById('lienzo'), escena = document.getElementById('escena'), svg = document.getElementById('lineas');
  var gl = lienzo.getContext('webgl', { antialias: true, alpha: true, premultipliedAlpha: false });
  var aviso = document.getElementById('cargando');
  if (!gl) { aviso.textContent = window.T ? T('flor.sin_webgl') : 'WebGL'; return; }
  var reducido = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function cargar(src) { return new Promise(function (ok, mal) { var im = new Image(); im.onload = function () { ok(im); }; im.onerror = mal; im.src = src; }); }
  function suave(a, b, x) { var t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }
  function hex(h) { var n = parseInt(String(h).slice(1), 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; }
  Promise.all([cargar(F.textura), cargar(F.textura_estandarte), cargar(F.mascaras)]).then(function (im) { construir(im[0], im[1], im[2]); })
    .catch(function (e) { aviso.textContent = String(e); });

  function construir(texFoto, texEst, imMasc) {
    var w = F.ancho, h = F.alto, mm = F.mm_por_px, G = F.geometria;
    var cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    var cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(imMasc, 0, 0);
    var D = cx.getImageData(0, 0, w, h).data;
    var R = function (x, y) { return D[(y * w + x) * 4]; }, Gc = function (x, y) { return D[(y * w + x) * 4 + 1]; }, B = function (x, y) { return D[(y * w + x) * 4 + 2]; };
    var X = function (px) { return (px - G.x_centro) * mm; }, Y = function (py) { return (G.y_base - py) * mm; };
    var Wmm = G.ancho_estandarte_px * mm, Hmm = Math.max(G.alto_estandarte_px * mm, 1);

    /* extensión de cada fila del estandarte (para normalizar la posición lateral) */
    var filaEst = [];
    for (var y = 0; y < h; y++) { var xl = -1, xr = -1; for (var x = 0; x < w; x++) if (R(x, y) > 127) { if (xl < 0) xl = x; xr = x; } filaEst.push(xl < 0 ? null : [xl, xr]); }
    function zEst(px, py) {
      var f = filaEst[Math.max(0, Math.min(h - 1, py))], xn = 0;
      if (f) { var c = (f[0] + f[1]) / 2, hw = Math.max((f[1] - f[0]) / 2, 1); xn = Math.max(-1, Math.min(1, (px - c) / hw)); }
      var v = Math.max(0, Math.min(1.15, (G.y_base - py) / G.alto_estandarte_px));
      return 0.20 * Wmm * xn * xn * (0.30 + 0.70 * suave(0, 0.6, v))      /* concha en U: los lados avanzan alrededor del centro */
           + 0.08 * Hmm * v * v                                        /* el ápice se curva hacia delante */
           - 0.03 * Wmm * suave(0.86, 1.0, Math.abs(xn)) * v;           /* el margen se vuelve un poco hacia atrás */
    }
    function extFila(sel, py, px) {   /* extensión de la fila dentro de una región, alrededor de px */
      var a = px, b = px; while (a > 0 && sel(a - 1, py)) a--; while (b < w - 1 && sel(b + 1, py)) b++; return [a, b];
    }

    /* lámina: malla sobre la foto con la altura de cada órgano; un triángulo entra si alguno de sus vértices está en la región */
    function lamina(sel, zf, paso) {
      var nx = Math.floor((w - 1) / paso) + 1, ny = Math.floor((h - 1) / paso) + 1, idx = new Int32Array(nx * ny).fill(-1), pos = [], uv = [], ind = [], dentro = new Uint8Array(nx * ny);
      var i, j;
      for (j = 0; j < ny; j++) for (i = 0; i < nx; i++) dentro[j * nx + i] = sel(i * paso, j * paso) ? 1 : 0;
      function vert(i, j) {
        var k = j * nx + i; if (idx[k] >= 0) return idx[k];
        var px = Math.min(w - 1, i * paso), py = Math.min(h - 1, j * paso); idx[k] = pos.length / 3;
        pos.push(X(px), Y(py), zf(px, py)); uv.push((px + 0.5) / w, (py + 0.5) / h); return idx[k];
      }
      for (j = 0; j < ny - 1; j++) for (i = 0; i < nx - 1; i++) {
        var a = j * nx + i, b = a + 1, c = a + nx, d = c + 1;
        if (dentro[a] || dentro[b] || dentro[c] || dentro[d]) { var va = vert(i, j), vb = vert(i + 1, j), vc = vert(i, j + 1), vd = vert(i + 1, j + 1); ind.push(va, vc, vb, vb, vc, vd); }
      }
      return { pos: pos, uv: uv, ind: ind };
    }
    /* superficie de revolución desde la silueta verde (cáliz o pedúnculo), con lóbulos opcionales en la boca */
    var zEje = 2.0;
    function revolucion(y0, y1, lobulos) {
      var pos = [], uv = [], ind = [], seg = 24, filas = 0;
      for (var py = y0; py <= y1; py += 2) {
        var xl = -1, xr = -1; for (var x = 0; x < w; x++) if (B(x, py) > 127) { if (xl < 0) xl = x; xr = x; }
        if (xl < 0) continue;
        var cpx = (xl + xr) / 2, rpx = Math.max((xr - xl) / 2, 1), t = (py - y0) / Math.max(y1 - y0, 1);
        for (var s = 0; s <= seg; s++) {
          var th = s / seg * 2 * Math.PI, k = lobulos ? 1 + 0.14 * Math.cos(5 * th) * (1 - suave(0, 0.3, t)) : 1, r = rpx * k;
          pos.push(X(cpx) + r * mm * Math.cos(th), Y(py), zEje + r * mm * Math.sin(th)); uv.push((cpx + rpx * Math.cos(th) + 0.5) / w, (py + 0.5) / h);
        }
        filas++;
      }
      for (var f = 0; f < filas - 1; f++) for (var s2 = 0; s2 < seg; s2++) { var a = f * (seg + 1) + s2, b = a + 1, c = a + seg + 1, d = c + 1; ind.push(a, c, b, b, c, d); }
      return { pos: pos, uv: uv, ind: ind };
    }
    function bracteola(cxm, cym, lado) {   /* disco ovado de 6,5 × 5 mm, inclinado hacia fuera */
      var pos = [], uv = [], ind = [], n = 20, a = 3.25, b = 2.5, inc = 0.7 * lado;
      pos.push(cxm, cym, zEje); uv.push(0, 0);
      for (var i = 0; i <= n; i++) { var t = i / n * 2 * Math.PI, lx = a * Math.cos(t) * 0.75 + lado * 2.2, ly = b * Math.sin(t) + 1.0;
        pos.push(cxm + lx * Math.cos(inc), cym + ly, zEje + 1.5 + lx * Math.sin(inc) * 0.6); uv.push(0, 0); }
      for (var j = 1; j <= n; j++) ind.push(0, j, j + 1);
      return { pos: pos, uv: uv, ind: ind };
    }

    var paso = 2; while ((w / paso) * (h / paso) > 60000) paso++;
    var esAlaI = function (x, y) { return Gc(x, y) > 40 && Gc(x, y) < 128; }, esAlaD = function (x, y) { return Gc(x, y) >= 128 && Gc(x, y) < 213; }, esQuilla = function (x, y) { return Gc(x, y) >= 213; };
    function zAla(sel, alto, comba) { return function (px, py) { var e = extFila(sel, py, px), c = (e[0] + e[1]) / 2, hw = Math.max((e[1] - e[0]) / 2, 1), xn = Math.max(-1, Math.min(1, (px - c) / hw)), v = (G.y_base - py) / G.alto_estandarte_px, sube = 0.25 + 0.75 * suave(0, 0.35, v); return zEst(px, py) + (alto + comba * (1 - xn * xn)) * sube; }; }
    var verdeFilas = []; for (var yy = 0; yy < h; yy++) { for (var xx = 0; xx < w; xx++) if (B(xx, yy) > 127) { verdeFilas.push(yy); break; } }
    var yV0 = verdeFilas.length ? verdeFilas[0] : h - 1, yV1 = verdeFilas.length ? verdeFilas[verdeFilas.length - 1] : h - 1;
    var yCorte = Math.min(yV1, yV0 + Math.min(18 / mm, 0.62 * (yV1 - yV0)));
    var calizBase = Y(yCorte), calizEjeX = 0;
    (function () { var xl = -1, xr = -1; for (var x = 0; x < w; x++) if (B(x, Math.round(yCorte)) > 127) { if (xl < 0) xl = x; xr = x; } if (xl >= 0) calizEjeX = X((xl + xr) / 2); })();

    var C = F.colores;
    var ORG = [
      { id: 'estandarte', g: lamina(function (x, y) { return R(x, y) > 127; }, zEst, paso), tex: 'foto', tex2: 'est', off: [0, 5, -14] },
      { id: 'alas', g: lamina(esAlaI, zAla(esAlaI, 4.5, 2.4), paso), tex: 'foto', off: [-11, 3, 14] },
      { id: 'alas', g: lamina(esAlaD, zAla(esAlaD, 4.5, 2.4), paso), tex: 'foto', off: [11, 3, 14] },
      { id: 'quilla', g: lamina(esQuilla, zAla(esQuilla, 3.0, 1.2), paso), tex: 'foto', off: [0, -3, 24] },
      { id: 'caliz', g: revolucion(yV0, Math.round(yCorte), true), tex: 'foto', off: [0, -9, 5] },
      { id: 'caliz', g: bracteola(calizEjeX - 2.2, calizBase, -1), color: C.verde, off: [0, -9, 5] },
      { id: 'caliz', g: bracteola(calizEjeX + 2.2, calizBase, 1), color: C.verde, off: [0, -9, 5] },
      { id: 'pedunculo', g: revolucion(Math.round(yCorte), yV1, false), tex: 'foto', off: [0, -18, 0] }
    ].filter(function (o) { return o.g.ind.length > 0; });

    /* centro y normales */
    var mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
    ORG.forEach(function (o) { for (var i = 0; i < o.g.pos.length; i += 3) for (var c = 0; c < 3; c++) { mn[c] = Math.min(mn[c], o.g.pos[i + c]); mx[c] = Math.max(mx[c], o.g.pos[i + c]); } });
    var centro = [(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2], altoTot = mx[1] - mn[1];
    function normales(p, ind) {
      var n = new Float32Array(p.length);
      for (var i = 0; i < ind.length; i += 3) {
        var a = ind[i] * 3, b = ind[i + 1] * 3, c = ind[i + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2];
        var nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
        [a, b, c].forEach(function (q) { n[q] += nx; n[q + 1] += ny; n[q + 2] += nz; });
      }
      for (var j = 0; j < n.length; j += 3) { var l = Math.hypot(n[j], n[j + 1], n[j + 2]) || 1; n[j] /= l; n[j + 1] /= l; n[j + 2] /= l; if (n[j + 2] < 0 && false) { n[j] = -n[j]; } }
      return n;
    }

    /* ---- WebGL ---- */
    var VS = 'attribute vec3 a_pos; attribute vec3 a_nrm; attribute vec2 a_uv; uniform mat4 u_vp; uniform mat4 u_model; uniform vec3 u_off; uniform vec3 u_cen; uniform float u_esc;' +
      'varying vec3 v_n; varying vec3 v_w; varying vec2 v_uv;' +
      'void main(){ vec4 w = u_model * vec4((a_pos - u_cen + u_off) * u_esc, 1.0); v_w = w.xyz; v_n = (u_model * vec4(a_nrm, 0.0)).xyz; v_uv = a_uv; gl_Position = u_vp * w; }';
    var FS = 'precision highp float; uniform sampler2D u_tex; uniform sampler2D u_tex2; uniform float u_mezcla; uniform float u_contex; uniform vec3 u_color; uniform vec3 u_ojo; uniform float u_alfa; uniform float u_brillo;' +
      'varying vec3 v_n; varying vec3 v_w; varying vec2 v_uv;' +
      'void main(){ vec4 t = u_contex > 0.5 ? mix(texture2D(u_tex, v_uv), texture2D(u_tex2, v_uv), u_mezcla) : vec4(u_color, 1.0); if (t.a < 0.5) discard;' +
      ' vec3 n = normalize(v_n); float dorso = 1.0; if (!gl_FrontFacing) { n = -n; dorso = 0.62; }' +
      ' vec3 vv = normalize(u_ojo - v_w); vec3 L1 = normalize(vec3(-0.35, 0.55, 0.75)); vec3 L2 = normalize(vec3(0.7, -0.15, 0.5));' +
      ' vec3 c = pow(t.rgb, vec3(2.2)); float d1 = max(dot(n, L1), 0.0); float d2 = max(dot(n, L2), 0.0); float tras = max(dot(-n, L1), 0.0);' +
      ' float es = pow(max(dot(n, normalize(L1 + vv)), 0.0), 24.0); float borde = pow(1.0 - max(dot(n, vv), 0.0), 3.0);' +
      ' vec3 col = c * (0.52 + 0.50 * d1 + 0.12 * d2 + 0.20 * tras) * dorso + vec3(1.0) * es * 0.035 + vec3(0.55, 0.80, 0.50) * borde * 0.06 + vec3(0.30, 0.24, 0.0) * u_brillo;' +
      ' col = col / (1.0 + col * 0.12); gl_FragColor = vec4(pow(col, vec3(1.0 / 2.2)) * u_alfa, u_alfa); }';
    function compilar(tipo, src) { var s = gl.createShader(tipo); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(s)); return s; }
    var prog = gl.createProgram(); gl.attachShader(prog, compilar(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, compilar(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { aviso.textContent = 'WebGL: ' + gl.getProgramInfoLog(prog); return; }
    gl.useProgram(prog);
    var loc = {}; ['u_vp', 'u_model', 'u_off', 'u_cen', 'u_esc', 'u_ojo', 'u_alfa', 'u_brillo', 'u_tex', 'u_tex2', 'u_mezcla', 'u_contex', 'u_color'].forEach(function (nm) { loc[nm] = gl.getUniformLocation(prog, nm); });
    var aPos = gl.getAttribLocation(prog, 'a_pos'), aNrm = gl.getAttribLocation(prog, 'a_nrm'), aUv = gl.getAttribLocation(prog, 'a_uv');
    function textura(im) { var t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; }
    var TEX = { foto: textura(texFoto), est: textura(texEst) };
    ORG.forEach(function (o) {
      var p = o.g.pos, n = normales(p, o.g.ind), N = p.length / 3, buf = new Float32Array(N * 8);
      for (var k = 0; k < N; k++) buf.set([p[k * 3], p[k * 3 + 1], p[k * 3 + 2], n[k * 3], n[k * 3 + 1], n[k * 3 + 2], o.g.uv[k * 2], o.g.uv[k * 2 + 1]], k * 8);
      o.vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, o.vb); gl.bufferData(gl.ARRAY_BUFFER, buf, gl.STATIC_DRAW);
      o.ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, o.ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(o.g.ind), gl.STATIC_DRAW); o.n = o.g.ind.length;
      var s = [0, 0, 0]; for (var q = 0; q < p.length; q += 3) { s[0] += p[q]; s[1] += p[q + 1]; s[2] += p[q + 2]; } o.cen = [s[0] / N, s[1] / N, s[2] / N];
    });
    gl.enable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 0);
    aviso.style.display = 'none';

    /* ---- matrices ---- */
    function persp(fov, asp, ce, le) { var f = 1 / Math.tan(fov / 2), m = new Float32Array(16); m[0] = f / asp; m[5] = f; m[10] = (le + ce) / (ce - le); m[11] = -1; m[14] = 2 * le * ce / (ce - le); return m; }
    function mirar(o, a) {
      var z = [o[0] - a[0], o[1] - a[1], o[2] - a[2]], lz = Math.hypot(z[0], z[1], z[2]); z = [z[0] / lz, z[1] / lz, z[2] / lz];
      var x = [z[2], 0, -z[0]], lx = Math.hypot(x[0], x[1], x[2]); x = [x[0] / lx, x[1] / lx, x[2] / lx];
      var y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]], m = new Float32Array(16);
      m[0] = x[0]; m[4] = x[1]; m[8] = x[2]; m[1] = y[0]; m[5] = y[1]; m[9] = y[2]; m[2] = z[0]; m[6] = z[1]; m[10] = z[2];
      m[12] = -(x[0] * o[0] + x[1] * o[1] + x[2] * o[2]); m[13] = -(y[0] * o[0] + y[1] * o[1] + y[2] * o[2]); m[14] = -(z[0] * o[0] + z[1] * o[1] + z[2] * o[2]); m[15] = 1; return m;
    }
    function mult(a, b) { var o = new Float32Array(16); for (var c = 0; c < 4; c++) for (var r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; }
    function rotY(a) { var c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]); }
    function rotX(a) { var c = Math.cos(a), s = Math.sin(a); return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]); }
    function proy(m, p) { return [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]]; }

    /* ---- tarjetas: una por órgano, ancladas al centro de sus piezas ---- */
    var NS = 'http://www.w3.org/2000/svg';
    var TJ = TARJETAS.map(function (d) {
      var piezas = ORG.filter(function (o) { return o.id === d.organo; }); if (!piezas.length) return null;
      var el = document.createElement('div'); el.className = 'parte'; el.innerHTML = '<div class="tag">' + d.tag + '</div><b>' + d.titulo + '</b><div>' + d.texto + '</div>'; escena.appendChild(el);
      var ln = document.createElementNS(NS, 'line'); ln.setAttribute('stroke', 'rgba(244,200,30,.75)'); ln.setAttribute('stroke-width', '1');
      var ha = document.createElementNS(NS, 'circle'); ha.setAttribute('r', '9'); ha.setAttribute('fill', 'rgba(244,200,30,.18)');
      var no = document.createElementNS(NS, 'circle'); no.setAttribute('r', '3.5'); no.setAttribute('fill', '#F4C81E');
      svg.appendChild(ln); svg.appendChild(ha); svg.appendChild(no);
      var p = piezas[0]; return { d: d, el: el, ln: ln, ha: ha, no: no, pieza: p };
    }).filter(Boolean);

    /* ---- interacción ---- */
    var W = 1, H = 1;
    function medir() { var r = escena.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2); W = Math.max(1, r.width); H = Math.max(1, r.height); lienzo.width = Math.round(W * dpr); lienzo.height = Math.round(H * dpr); }
    new ResizeObserver(medir).observe(escena); medir();
    var giroX = 0, giroY = 0, arr = null, sep = 0, obj = 0, fijo = false, cur = [0, 0], curS = [0, 0], tmp = null, sobre = null;
    var boton = document.getElementById('boton');
    function rotulo() { boton.textContent = window.T ? T(fijo ? 'flor.unir' : 'flor.separar') : (fijo ? '−' : '+'); }
    lienzo.addEventListener('pointerdown', function (e) { arr = { id: e.pointerId, x: e.clientX, y: e.clientY, mov: 0 }; lienzo.setPointerCapture(e.pointerId); lienzo.classList.add('arrastre'); });
    lienzo.addEventListener('pointermove', function (e) {
      var r = lienzo.getBoundingClientRect(); cur = [((e.clientX - r.left) / r.width) * 2 - 1, ((e.clientY - r.top) / r.height) * 2 - 1];
      if (arr && arr.id === e.pointerId) { giroY += (e.clientX - arr.x) * 0.008; giroX = Math.max(-1.0, Math.min(1.0, giroX + (e.clientY - arr.y) * 0.006)); arr.mov += Math.abs(e.clientX - arr.x) + Math.abs(e.clientY - arr.y); arr.x = e.clientX; arr.y = e.clientY; }
    });
    lienzo.addEventListener('pointerup', function () { if (arr && arr.mov < 6) { fijo = !fijo; obj = fijo ? 1 : 0; rotulo(); } arr = null; lienzo.classList.remove('arrastre'); });
    lienzo.addEventListener('pointercancel', function () { arr = null; lienzo.classList.remove('arrastre'); });
    lienzo.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'mouse') return; clearTimeout(tmp); tmp = setTimeout(function () { if (!arr) obj = 1; }, 450); });
    lienzo.addEventListener('pointerleave', function () { clearTimeout(tmp); cur = [0, 0]; if (!fijo) obj = 0; });
    boton.addEventListener('click', function () { fijo = !fijo; obj = fijo ? 1 : 0; rotulo(); }); rotulo();
    TJ.forEach(function (tj) { tj.el.addEventListener('pointerenter', function () { sobre = tj.d.organo; }); tj.el.addEventListener('pointerleave', function () { sobre = null; }); });

    /* ---- bucle ---- */
    var nace = performance.now(), antes = nace, tiempo = 0;
    function cuadro(ahora) {
      requestAnimationFrame(cuadro);
      var dt = Math.min(0.05, (ahora - antes) / 1000); antes = ahora; if (!reducido) tiempo += dt;
      curS[0] += (cur[0] - curS[0]) * (1 - Math.exp(-dt * 4)); curS[1] += (cur[1] - curS[1]) * (1 - Math.exp(-dt * 4));
      if (!arr) { giroY *= Math.exp(-dt * 1.0); giroX *= Math.exp(-dt * 1.0); }
      sep += (obj - sep) * (1 - Math.exp(-dt * (reducido ? 60 : 4.0)));
      var intro = reducido ? 1 : suave(0, 1.6, (ahora - nace) / 1000), k = suave(0, 1, sep), esc = 0.9 + 0.1 * intro;
      var asp = W / H, fov = 30 * Math.PI / 180, dist = (altoTot * 1.22 + sep * 22) / (2 * Math.tan(fov / 2)) * Math.max(1, 0.75 / asp), ojo = [0, altoTot * 0.04, dist];
      var vp = mult(persp(fov, asp, dist * 0.2, dist * 4), mirar(ojo, [0, 0, 0]));
      var yaw = giroY + curS[0] * 0.35 + (reducido ? 0 : 0.42 * Math.sin(tiempo * 0.33) * (1 - 0.5 * sep)) + 0.35 * sep;
      var pitch = giroX + curS[1] * 0.12 + (reducido ? 0 : 0.06 * Math.sin(tiempo * 0.5)) + 0.12 * sep;
      var model = mult(rotX(pitch), rotY(yaw));
      gl.viewport(0, 0, lienzo.width, lienzo.height); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.uniformMatrix4fv(loc.u_vp, false, vp); gl.uniformMatrix4fv(loc.u_model, false, model); gl.uniform3f(loc.u_ojo, ojo[0], ojo[1], ojo[2]);
      gl.uniform3f(loc.u_cen, centro[0], centro[1], centro[2]); gl.uniform1f(loc.u_esc, esc); gl.uniform1f(loc.u_alfa, intro); gl.uniform1i(loc.u_tex, 0); gl.uniform1i(loc.u_tex2, 1);
      ORG.forEach(function (o) {
        gl.uniform3f(loc.u_off, o.off[0] * k, o.off[1] * k, o.off[2] * k); gl.uniform1f(loc.u_brillo, sobre === o.id ? 0.35 * sep : 0);
        if (o.color) { gl.uniform1f(loc.u_contex, 0); var c = hex(o.color); gl.uniform3f(loc.u_color, c[0] * 0.85, c[1] * 0.85, c[2] * 0.85); }
        else { gl.uniform1f(loc.u_contex, 1); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, TEX[o.tex]); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, TEX[o.tex2 || o.tex]); gl.uniform1f(loc.u_mezcla, o.tex2 ? suave(0.05, 0.6, sep) : 0); }
        gl.bindBuffer(gl.ARRAY_BUFFER, o.vb); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, o.ib);
        gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 32, 0);
        gl.enableVertexAttribArray(aNrm); gl.vertexAttribPointer(aNrm, 3, gl.FLOAT, false, 32, 12);
        gl.enableVertexAttribArray(aUv); gl.vertexAttribPointer(aUv, 2, gl.FLOAT, false, 32, 24);
        gl.drawElements(gl.TRIANGLES, o.n, gl.UNSIGNED_SHORT, 0);
      });
      var mvp = mult(vp, model), vis = suave(0.55, 0.95, sep);
      TJ.forEach(function (tj, i) {
        var o = tj.pieza, p = [(o.cen[0] - centro[0] + o.off[0] * k) * esc, (o.cen[1] - centro[1] + o.off[1] * k) * esc, (o.cen[2] - centro[2] + o.off[2] * k) * esc];
        var q = proy(mvp, p), sx = (q[0] / q[2] * 0.5 + 0.5) * W, sy = (0.5 - q[1] / q[2] * 0.5) * H;
        var an = tj.el.offsetWidth || 225, al = tj.el.offsetHeight || 90;
        var cx = tj.d.lado > 0 ? Math.min(W - an - 4, sx + 90) : Math.max(4, sx - 90 - an), cy = Math.max(4, Math.min(H - al - 44, sy - al / 2));
        tj.el.style.transform = 'translate(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px)'; tj.el.classList.toggle('on', vis > 0.5);
        var ex = tj.d.lado > 0 ? cx : cx + an, ey = cy + al / 2;
        tj.ln.setAttribute('x1', sx.toFixed(1)); tj.ln.setAttribute('y1', sy.toFixed(1)); tj.ln.setAttribute('x2', ex.toFixed(1)); tj.ln.setAttribute('y2', ey.toFixed(1));
        [tj.no, tj.ha].forEach(function (c) { c.setAttribute('cx', sx.toFixed(1)); c.setAttribute('cy', sy.toFixed(1)); });
        tj.ln.setAttribute('opacity', vis.toFixed(3)); tj.no.setAttribute('opacity', vis.toFixed(3)); tj.ha.setAttribute('opacity', (vis * (0.6 + 0.4 * Math.sin(tiempo * 3 + i))).toFixed(3));
      });
    }
    requestAnimationFrame(cuadro);
  }
};
