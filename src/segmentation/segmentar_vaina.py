"""
Segmentacion de vainas de Clitoria ternatea sobre foto con carta de color.

DECISIONES Y EVIDENCIA

1. No se segmenta por color verde. Un umbral sobre a* excluye las vainas
   maduras que amarillean: 25 de 672 fotos quedaban con mascara parcial o
   nula, y el sesgo correlacionaba con la madurez, es decir con biologia.
   Al medir esas fotos daban largos de 2 a 25 mm frente a los 50 reales.

2. Se recorta la banda entre el ColorChecker y el cuadro de 1 cm. Dentro no
   hay carta ni etiqueta, asi que se puede separar "no es el fondo" sin
   suponer nada sobre el tono del organo. Es lo que permite capturar tanto
   vainas verdes como pardas o purpuras.

3. El umbral se elige por foto: el que situa el contorno sobre el gradiente
   maximo de la imagen. El halo de penumbra que rodea la vaina es una
   transicion suave; el borde del tejido es un salto brusco. Un umbral fijo
   incluia ese halo e inflaba el area entre 10 y 27%.

4. La busqueda se restringe a mascaras con al menos el 60% del area del
   umbral mas permisivo. Sin esa restriccion el gradiente medio repunta con
   umbrales altos, porque el contorno cae DENTRO de la vaina donde la textura
   genera gradiente: un caso eligio k=19 con 11.9 mm2, un -95% de area.

5. Control de saturacion. Una mascara que captura fondo puede tener forma
   alargada y tamano plausible, y burlar los limites de tamano. El fondo gris
   tiene saturacion ~1 y el tejido 38-43: la separacion es total.
"""
import numpy as np
import cv2
from scipy.ndimage import binary_fill_holes

# Umbral bajado de 20 a 12: CIAT19211_V_REP3 es una vaina parda legitima con
# saturacion 19.4 y contorno correcto, mientras que las mascaras que capturan
# fondo dan 1.4. Un umbral en 12 separa ambos casos con holgura.
SAT_MINIMA = 12.0        # por debajo, la mascara no es tejido


def banda_vaina(rgb, bbox_cc, cuadro, margen=0.04):
    """Columnas de la banda libre entre la carta y el cuadro de escala."""
    H, W = rgb.shape[:2]
    x0, x1 = 0, W
    if bbox_cc is not None:
        x, y, w, h = bbox_cc
        x0, x1 = (max(x0, x + w), x1) if x + w / 2 < W / 2 else (x0, min(x1, x))
    if cuadro is not None:
        xq, yq, wq, hq = cv2.boundingRect(cuadro)
        x0, x1 = (max(x0, xq + wq), x1) if xq + wq / 2 < W / 2 else (x0, min(x1, xq))
    m = int(W * margen)
    return max(0, x0 + m), min(W, x1 - m)


def mascara_umbral(rgb, bbox_cc, cuadro, k_umbral=4.0, cierre=25):
    """Mascara por diferencia con el fondo, con un umbral dado en unidades MAD."""
    x0, x1 = banda_vaina(rgb, bbox_cc, cuadro)
    if x1 - x0 < 80:
        return None
    lab = cv2.cvtColor(rgb[:, x0:x1], cv2.COLOR_RGB2LAB).astype(np.float32)
    L, A, B = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    d = np.sqrt((L - np.median(L)) ** 2 + (A - np.median(A)) ** 2
                + (B - np.median(B)) ** 2)
    mad = np.median(np.abs(d - np.median(d))) * 1.4826 + 1e-6
    m = (d > np.median(d) + k_umbral * mad).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN,  np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((cierre, cierre), np.uint8))
    n, lc, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return None
    mejor, mejor_a = None, 0
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        w_, h_ = st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT]
        if a < 600 or min(w_, h_) == 0 or max(w_, h_) / min(w_, h_) < 2.0:
            continue
        if a > mejor_a:
            mejor, mejor_a = i, a
    if mejor is None:
        return None
    full = np.zeros(rgb.shape[:2], np.uint8)
    full[:, x0:x1] = (lc == mejor).astype(np.uint8) * 255
    return binary_fill_holes(full > 0).astype(np.uint8) * 255


def mapa_gradiente(rgb, sigma=1.2):
    """Magnitud del gradiente en Lab: capta cambios de luminancia y de color."""
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    g = np.zeros(lab.shape[:2], np.float32)
    for c in range(3):
        g += (cv2.Sobel(lab[..., c], cv2.CV_32F, 1, 0, 3) ** 2 +
              cv2.Sobel(lab[..., c], cv2.CV_32F, 0, 1, 3) ** 2)
    return cv2.GaussianBlur(np.sqrt(g), (0, 0), sigma)


def gradiente_en_contorno(grad, m):
    ct, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not ct:
        return 0.0
    c = max(ct, key=cv2.contourArea).reshape(-1, 2)
    H, W = grad.shape
    v = [grad[y, x] for x, y in c if 0 <= x < W and 0 <= y < H]
    return float(np.mean(v)) if v else 0.0


def saturacion_mascara(rgb, m):
    """Saturacion mediana dentro de la mascara, en unidades Lab."""
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    A = lab[..., 1][m > 0] - 128
    B = lab[..., 2][m > 0] - 128
    return float(np.median(np.hypot(A, B))) if A.size else 0.0


# Rango ampliado a 30: tres casos tenian su optimo genuino en k=24 y el aviso
# de "borde del rango" saltaba sin motivo. Verificado con rango hasta 40: el
# optimo sigue en 24 con area identica.
def segmentar(rgb, bbox_cc, cuadro, ks=np.arange(2.0, 30.1, 1.0),
              cierre=25, min_frac=0.60, debug=False):
    """-> (mascara, k_elegido, aviso). aviso != '' pide revision visual.

    Se descartan de entrada las mascaras con saturacion de fondo: si la que
    sirve de referencia de area ya es fondo, la restriccion de area compara
    contra un valor equivocado y el optimo se queda en el umbral minimo
    (dos casos de 675 eligieron k=2 con saturacion 1.4).
    """
    grad = mapa_gradiente(rgb)
    curva, descartadas = [], 0
    for k in ks:
        m = mascara_umbral(rgb, bbox_cc, cuadro, float(k), cierre)
        if m is None:
            continue
        if saturacion_mascara(rgb, m) < SAT_MINIMA:
            descartadas += 1
            continue
        curva.append((float(k), gradiente_en_contorno(grad, m),
                      int((m > 0).sum()), m))
    if not curva:
        msg = ("todas las mascaras con saturacion de fondo"
               if descartadas else "sin mascara")
        return (None, np.nan, msg, []) if debug else (None, np.nan, msg)

    a_ref = curva[0][2]
    adm = [c for c in curva if c[2] >= min_frac * a_ref] or curva
    k, g, a, m = max(adm, key=lambda t: t[1])

    aviso = ""
    if k >= ks[-1] - 1e-6:
        aviso = "k en el borde del rango"
    elif a < 0.55 * a_ref:
        aviso = "area muy reducida"
    return (m, k, aviso, curva) if debug else (m, k, aviso)