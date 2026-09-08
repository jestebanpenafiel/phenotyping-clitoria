"""
Extraccion de rasgos morfologicos y de color de vainas de Clitoria.

DECISIONES Y EVIDENCIA

Fuente: RAW (CR3), no JPEG. Con el metodo del cociente la repetibilidad sube
de 0.475/0.759/0.617 a 0.802/0.829/0.703 en L*a*b*. El cociente asume
respuesta lineal, y el RAW lo es; en JPEG habria que linealizar con la curva
sRGB estandar, que no es la que aplico la camara.

Doble decodificacion. 'lin' (lineal, 16 bits, espacio de camara) para medir
color; 'vis' (sRGB con auto-brillo) para segmentar. Sin auto-brillo el RAW da
mediana ~64 frente a ~150 del JPEG y los umbrales de deteccion fallan.

Escala por el cuadro de 1 cm de cada foto. La altura de camara vario un 32%
entre tomas (verificado: el cuadro mide 104-138 px y la carta escala con el,
razon constante al 4.8%, correlacion 0.985). Sin corregir, ese 32% lineal son
un 70% en area, indistinguible de variacion biologica.

Largo por camino geodesico del esqueleto. Ordenar los pixeles por proyeccion
sobre el eje principal zigzaguea entre ramas: una foto dio 12.389 px de
recorrido sobre un esqueleto de 1.044 px, imposible para un camino real.

Ancho medio = area / largo. No se usa minAreaRect: en una vaina arqueada su
ancho incluye la flecha del arco. Verificado con cintas sinteticas de ancho
constante: minRect reporta 40-119 px segun curvatura, area/esqueleto se
mantiene en 39.8-42.9.

Color por cociente al parche 'foliage' de la carta. Repetibilidad 0.806 /
0.808 / 0.609 con 30 accesiones, frente a limite inferior 0.000 en a* para
los otros tres metodos probados (sin calibrar, recta por neutros, cociente a
gris medio). Es una version de un solo punto del metodo de linea empirica.
LIMITACION: el parche foliage optimiza la correccion cerca del verde; es
deliberado para un organo verde, pero la correccion no es igual de buena en
otras zonas del espacio de color.

No se extraen colores dominantes por k-means. Las 672 vainas estan en el
rango verde (a* de -25.6 a -6.6, ninguna por encima de -5), y los 3 clusters
salian con a* de -15, -14 y -12: k-means separaba el sombreado por curvatura
del organo, no zonas de pigmentacion distinta.

No se suaviza el contorno. Probado con sigma=4: la repetibilidad del
perimetro baja de 0.680 a 0.628 y la de circularidad tambien. El perimetro
solo se reduce un 6% al suavizar, no el 55% que sugeria la simulacion; los
contornos reales son mucho menos rugosos de lo supuesto.
"""
import numpy as np
import cv2
import rawpy
from skimage.color import rgb2lab
from skimage.morphology import skeletonize
from scipy.ndimage import binary_fill_holes
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

ANCHO_TRABAJO = 1500
IDX_FOLIAGE = 3           # parche 4 de la carta, el mas cercano al verde
N_ARMONICOS = 20


def leer_raw_par(ruta, ancho=ANCHO_TRABAJO):
    """-> (lineal para MEDIR color, visible para SEGMENTAR)."""
    base = dict(output_bps=16, user_flip=0, use_camera_wb=True)
    with rawpy.imread(str(ruta)) as raw:
        linc = raw.postprocess(gamma=(1, 1), no_auto_bright=True,
                               output_color=rawpy.ColorSpace.raw, **base)
    with rawpy.imread(str(ruta)) as raw:
        vis = raw.postprocess(output_color=rawpy.ColorSpace.sRGB,
                              no_auto_bright=False, **base)
    h, w = linc.shape[:2]
    nw = ancho
    nh = int(round(h * nw / w))
    lin = cv2.resize(linc, (nw, nh), interpolation=cv2.INTER_AREA).astype(np.float64) / 65535.
    vis = cv2.resize(vis, (nw, nh), interpolation=cv2.INTER_AREA)
    return lin, (vis / 257).astype(np.uint8)


def largo_geodesico_px(mask):
    """Camino mas largo dentro del esqueleto. Inmune a ramas: recorre de un
    extremo al otro. -> (largo_px, n_pixeles, punta_a, punta_b)."""
    m = binary_fill_holes(mask > 0)
    esq = skeletonize(m)
    ys, xs = np.nonzero(esq)
    if len(xs) < 5:
        return np.nan, 0, None, None
    idx = -np.ones(esq.shape, int)
    idx[ys, xs] = np.arange(len(xs))
    fi, fj, w = [], [], []
    H, W = esq.shape
    for dy, dx in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        y2, x2 = ys + dy, xs + dx
        ok = (y2 >= 0) & (y2 < H) & (x2 >= 0) & (x2 < W)
        j = np.where(ok, idx[np.clip(y2, 0, H - 1), np.clip(x2, 0, W - 1)], -1)
        sel = ok & (j >= 0)
        fi += list(np.arange(len(xs))[sel])
        fj += list(j[sel])
        w += [float(np.hypot(dy, dx))] * int(sel.sum())
    n = len(xs)
    G = coo_matrix((w + w, (fi + fj, fj + fi)), shape=(n, n)).tocsr()
    d0 = dijkstra(G, indices=0); d0[np.isinf(d0)] = -1
    a = int(np.argmax(d0))
    da = dijkstra(G, indices=a); da[np.isinf(da)] = -1
    b = int(np.argmax(da))
    pts = np.c_[xs, ys].astype(float)
    return float(da[b]), n, pts[a], pts[b]


def rasgos_forma(mv, px_mm):
    largo_px, n_esq, pa, pb = largo_geodesico_px(mv)
    if not np.isfinite(largo_px) or largo_px <= 0:
        return {}
    m = binary_fill_holes(mv > 0)
    conts, _ = cv2.findContours((m * 255).astype(np.uint8),
                                cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(conts, key=cv2.contourArea)
    A, P = cv2.contourArea(c), cv2.arcLength(c, True)
    area_px = m.sum()
    dist = cv2.distanceTransform((m * 255).astype(np.uint8), cv2.DIST_L2, 5)
    ys, xs = np.nonzero(skeletonize(m))
    p = np.c_[xs, ys].astype(float)
    v = pb - pa
    nv = np.linalg.norm(v)
    w_ = p - pa
    flecha = (np.abs(v[0] * w_[:, 1] - v[1] * w_[:, 0]) / nv).max() if nv else np.nan
    d = {
        "area_mm2":       A / px_mm ** 2,
        "perimetro_mm":   P / px_mm,
        "circularidad":   4 * np.pi * A / P ** 2,
        "solidez":        A / cv2.contourArea(cv2.convexHull(c)),
        "largo_eje_mm":   largo_px / px_mm,
        "cuerda_mm":      nv / px_mm,
        "ancho_medio_mm": (area_px / largo_px) / px_mm,
        "ancho_max_mm":   2 * dist.max() / px_mm,
        "sinuosidad":     largo_px / nv if nv else np.nan,
        "flecha_mm":      flecha / px_mm,
        "curvatura_rel":  flecha / largo_px,
        "n_px_esqueleto": n_esq,
    }
    return d, c


def indices_color(rgb_cal):
    """rgb_cal: (N,3) en sRGB 0-255. Lab en punto flotante: convertir a uint8
    antes cuantiza a* y b* a pasos de 1 unidad, del orden de la dispersion
    que se quiere medir."""
    px = np.asarray(rgb_cal, float)
    R, G, B = px[:, 0], px[:, 1], px[:, 2]
    S = R + G + B + 1e-9
    lab = rgb2lab((np.clip(px, 0, 255) / 255.).reshape(-1, 1, 3)).reshape(-1, 3)
    L, a_, b_ = lab[:, 0], lab[:, 1], lab[:, 2]
    return {
                # Nombres distinguibles sin depender de mayusculas: 'B_med' (azul) y
        # 'b_med' (Lab b*) chocan en Excel, R y PowerShell.
        "R_rgb": np.median(R), "G_rgb": np.median(G), "B_rgb": np.median(B),
        "L_med": np.median(L), "a_med": np.median(a_), "b_med": np.median(b_),
        "L_sd": L.std(), "a_sd": a_.std(), "b_sd": b_.std(),
        "croma": np.median(np.hypot(a_, b_)),
        "tono_hab": np.degrees(np.arctan2(np.median(b_), np.median(a_))) % 360,
        "verde_norm": np.median(G / S),
        "exg": np.median(2 * G - R - B),
        "gli": np.median((2 * G - R - B) / (2 * G + R + B + 1e-9)),
        "n_px": len(px),
    }