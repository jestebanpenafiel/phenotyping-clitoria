// destino: web/static/fondo.js
/* Fondo animado en WebGL: nubes de violeta y púrpura (ruido fractal con deformación de dominio) que se mueven despacio y se aclaran cerca del cursor.
   Se dibuja a media resolución, se detiene si la pestaña no está visible y queda quieto si el sistema pide reducir el movimiento. */
(function () {
  'use strict';
  var cv = document.createElement('canvas'); cv.id = 'fondo'; cv.setAttribute('aria-hidden', 'true'); document.body.prepend(cv);
  var gl = cv.getContext('webgl', { antialias: false, alpha: false, premultipliedAlpha: false });
  if (!gl) return;
  var reducido = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var VS = 'attribute vec2 p; void main(){ gl_Position = vec4(p, 0.0, 1.0); }';
  var FS = [
    'precision mediump float; uniform vec2 r; uniform float t; uniform vec2 m; uniform float s;',
    'float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }',
    'float ruido(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);',
    '  return mix(mix(h(i), h(i + vec2(1.0, 0.0)), u.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), u.x), u.y); }',
    'float fbm(vec2 p){ float v = 0.0, a = 0.5; mat2 g = mat2(0.8, 0.6, -0.6, 0.8); for (int i = 0; i < 5; i++) { v += a * ruido(p); p = g * p * 2.02 + 3.1; a *= 0.5; } return v; }',
    'void main(){',
    '  vec2 uv = gl_FragCoord.xy / r.y; float tt = t * 0.035;',
    '  vec2 q = vec2(fbm(uv * 1.3 + vec2(0.0, tt)), fbm(uv * 1.3 + vec2(5.2, 1.3) - tt));',
    '  vec2 w = vec2(fbm(uv * 1.5 + 3.2 * q + vec2(1.7, 9.2) + tt * 1.3), fbm(uv * 1.5 + 3.2 * q + vec2(8.3, 2.8) - tt));',
    '  float f = fbm(uv * 1.7 + 3.4 * w);',
    '  vec3 hondo = vec3(0.035, 0.020, 0.075), violeta = vec3(0.20, 0.13, 0.46), orquidea = vec3(0.42, 0.18, 0.55), lila = vec3(0.55, 0.45, 0.95);',
    '  vec3 c = mix(hondo, violeta, smoothstep(0.25, 0.85, f));',
    '  c = mix(c, orquidea, smoothstep(0.35, 1.0, length(q)) * 0.55);',
    '  c = mix(c, lila, pow(smoothstep(0.55, 1.0, f * w.y), 2.0) * 0.35);',
    '  c = mix(c, hondo, smoothstep(0.2, 0.9, w.x) * 0.45);',
    '  vec2 pm = m / r.y; float luz = exp(-dot(uv - pm, uv - pm) * 9.0);',
    '  c += vec3(0.16, 0.10, 0.28) * luz * s;',
    '  vec2 cuv = gl_FragCoord.xy / r - 0.5; c *= 1.0 - dot(cuv, cuv) * 0.9;',
    '  gl_FragColor = vec4(c * 0.92, 1.0);',
    '}'].join('\n');
  function sh(tp, src) { var x = gl.createShader(tp); gl.shaderSource(x, src); gl.compileShader(x); return x; }
  var pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
  gl.useProgram(pr);
  var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]), gl.STATIC_DRAW);
  var ap = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(ap); gl.vertexAttribPointer(ap, 2, gl.FLOAT, false, 0, 0);
  var uR = gl.getUniformLocation(pr, 'r'), uT = gl.getUniformLocation(pr, 't'), uM = gl.getUniformLocation(pr, 'm'), uS = gl.getUniformLocation(pr, 's');
  var esc = 0.5, mx = -9999, my = -9999, sx = -9999, sy = -9999, fuerza = 0, objetivo = 0;
  function medir() { cv.width = Math.max(1, Math.round(innerWidth * esc)); cv.height = Math.max(1, Math.round(innerHeight * esc)); gl.viewport(0, 0, cv.width, cv.height); }
  addEventListener('resize', medir); medir();
  addEventListener('pointermove', function (e) { mx = e.clientX * esc; my = (innerHeight - e.clientY) * esc; objetivo = 1; if (sx < -9000) { sx = mx; sy = my; } });
  document.addEventListener('pointerleave', function () { objetivo = 0; });
  var t0 = performance.now(), ant = t0, raf = 0;
  function cuadro(ahora) {
    var dt = Math.min(0.05, (ahora - ant) / 1000); ant = ahora;
    sx += (mx - sx) * (1 - Math.exp(-dt * 3)); sy += (my - sy) * (1 - Math.exp(-dt * 3)); fuerza += (objetivo - fuerza) * (1 - Math.exp(-dt * 2));
    gl.uniform2f(uR, cv.width, cv.height); gl.uniform1f(uT, reducido ? 10.0 : (ahora - t0) / 1000); gl.uniform2f(uM, sx, sy); gl.uniform1f(uS, fuerza);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
    if (!reducido) raf = requestAnimationFrame(cuadro);
  }
  document.addEventListener('visibilitychange', function () { cancelAnimationFrame(raf); if (!document.hidden) { ant = performance.now(); raf = requestAnimationFrame(cuadro); } });
  raf = requestAnimationFrame(cuadro);
})();
