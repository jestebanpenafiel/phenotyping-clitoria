"""
Extraccion de rasgos de flor sobre las 804 fotos identificadas.

    python scripts/procesar_flores.py
    python scripts/procesar_flores.py --limite 20

Reanudable: si se interrumpe, al relanzarlo continua con las pendientes.

DECISIONES Y EVIDENCIA (ver notebook 08)

1. CALIBRACION DE COLOR POR EL FONDO, no por la carta. Solo el 36% de las
   fotos tiene ColorChecker, pero el fondo gris neutro esta en todas. En las
   289 con carta se midio la razon parche/fondo: correlacion 0.956-0.995 y
   CV de 1.5-2.3%. El error introducido es dE mediano de 0.41 (p95 = 1.74),
   despreciable frente al rango de 10.7 unidades de a* entre accesiones.
   Se usa el GRIS MEDIO (parche 20) y no foliage: su error en b* es 0.24
   frente a 0.80, y para flores azules el canal azul es el que importa.
   Razon medida sobre las 289: [1.2138, 1.1773, 1.1571].

2. INTERPOLAR ENTRE FOTOS CON CARTA quedaria descartado: el fondo varia un
   10.8% a lo largo de la sesion (0.086 a 0.191). La iluminacion SI cambio.
   El cociente al fondo funciona porque MIDE ese cambio en cada foto.

3. TRES GRUPOS DE COLOR, asignados por foto sin necesidad de mascara. La
   flor va de azul intenso a blanco crema y ningun umbral unico las cubre.
   El corte es natural: 116 fotos con b* entre -25 y -15, y 24 entre +5 y
   +20, con solo 7 casos en medio. El grupo solo acota el RANGO de umbrales
   explorado; el criterio de eleccion es el mismo en todos.
   Una accesion de germoplasma es una poblacion y puede segregar color, asi
   que el grupo se registra por FOTO.

4. UMBRAL POR ESTABILIDAD DEL AREA, no por gradiente maximo. El gradiente
   crece de forma monotona aunque la mascara ya este dentro de la flor,
   porque el interior del petalo tiene estructura (nervaduras, transicion
   azul-blanco, centro amarillo). Medido: la razon gradiente contorno /
   interior era de 0.45 a 1.76, cuando en vainas era alta y clara.
   Se elige donde el area deja de caer, y entre umbrales con caida similar
   se toma el mas bajo: uno alto recorta el pedunculo, de bajo contraste.

5. LA ETIQUETA SE EXCLUYE POR GEOMETRIA: es un rectangulo claro, uniforme y
   sin saturacion (lleno > 0.85, saturacion < 8, L* > 180).

6. RELLENO COMPLETO DE HUECOS. El filtro de "solo huecos pequenos" venia de
   hojas, donde evitaba rellenar el espacio ENTRE foliolos. Una flor es un
   objeto unico y compacto: cualquier hueco rodeado de petalo es flor.

7. PATRON POR DISPERSION DEL COLOR, no delimitando la mancha. El detector de
   mancha daba dist_clara de 0.027 a 0.353 entre flores: la transicion de la
   mancha al azul es gradual, sin borde definido. L_sd y a_sd correlacionan
   0.81 y 0.83 con la fraccion clara sin necesidad de segmentar.

8. ESCALA INFERIDA en las 12 fotos sin cuadro (CIAT22035: 6 de 8;
   CIAT22049: 6 de 6). Se usa la mediana global de 15.249 px/mm, medida
   sobre 250 fotos: CV del 1.84%, sin deriva entre tramos, cuadro detectado
   de forma consistente (aspecto 0.989, lado 149-160 px). Error en area de
   +7.2% a -3.4% en los extremos. La columna 'escala_inferida' las marca.
"""
import argparse
import csv
import json
import math
import os
import sys
import time
import traceback
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import cv2
from PIL import Image
from scipy.ndimage import binary_fill_holes
from skimage.color import rgb2lab

RAIZ = Path(__file__).resolve().parent.parent
for sub in ["color_calibration", "features", "segmentation"]:
    p = RAIZ / "src" / sub
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

import calibracion as cal
import efourier
import rasgos_vaina as rv

METADATA = RAIZ / "metadata"

IDX_GRIS = 20
RAZON_FONDO = np.array([1.2138, 1.1773, 1.1571])
# El cuadro de calibracion mide 2 x 2 cm (confirmado fisicamente).
# PX_MM_GLOBAL era 15.249 con la escala de 1 cm; en milimetros reales es la
# mitad. Se usa solo en las 12 fotos sin cuadro.
LADO_CUADRO_MM = 20.0
PX_MM_GLOBAL = 7.6245
CIERRES_CARTA = [25, 19, 15, 11, 9, 7]
RANGOS_K = {
    "purpura oscura": np.arange(4.0, 30.1, 1.0),
    "azul":           np.arange(3.0, 26.1, 1.0),
    # Se probo bajar a 0.5 para recuperar CIAT32160, que elegia k=2 y aun
    # perdia petalo. Resultado peor: con 0.5 la mascara captura el fondo
    # entero (834 mm2 y solidez 1.69, imposible). Se mantiene en 2.0 y las
    # dos fotos quedan marcadas para revision.
    "blanca/crema":   np.arange(2.0, 16.1, 0.5),
}
BORDE_CARTA = 0.325      # posicion tipica del borde derecho, CV del 3.9%


def indexar_cr3():
    idx = {}
    for base in [RAIZ, Path(r"D:\OneDrive - CGIAR\FOTOS CLITORIA")]:
        if base.exists():
            for p in base.rglob("*.CR3"):
                idx.setdefault(p.stem, p)
    return idx


def esta_dentro(rect, x, y, w, h, margen=12):
    if rect is None:
        return False
    X, Y, W, H = rect
    return (x > X-margen and y > Y-margen and x+w < X+W+margen and y+h < Y+H+margen)


def bbox_colorchecker(rgb, sat_min=40, lleno_min=0.70,
                      aspecto=(0.40, 0.80), cierres=CIERRES_CARTA):
    """Cierre adaptativo: uno grande une los parches de la carta entre si,
    pero si la flor queda cerca tambien la engancha; uno pequeno fragmenta la
    carta. Se prueban de mayor a menor y se toma el primero valido."""
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    base = ((hsv[..., 1] > 90) | (hsv[..., 2] < 70)).astype(np.uint8)*255
    for cc in cierres:
        m = cv2.morphologyEx(base, cv2.MORPH_CLOSE,
                             np.ones((cc, cc), np.uint8))
        ct, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cands = []
        for c in ct:
            area = cv2.contourArea(c)
            if area < 8000:
                continue
            x, y, w, h = cv2.boundingRect(c)
            s = float(np.median(cv2.cvtColor(rgb[y:y+h, x:x+w],
                                             cv2.COLOR_RGB2HSV)[..., 1]))
            if (s >= sat_min and area/(w*h) >= lleno_min
                    and aspecto[0] <= w/max(1, h) <= aspecto[1]):
                cands.append((area, (x, y, w, h)))
        if cands:
            return max(cands, key=lambda t: t[0])[1]
    return None


def mascara_cuadro(rgb, bbox_cc):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 2] > 195) & (hsv[..., 1] < 42)).astype(np.uint8)*255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    ct, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cands = []
    for c in ct:
        area = cv2.contourArea(c)
        if area < 2000:
            continue
        x, y, w, h = cv2.boundingRect(c)
        if esta_dentro(bbox_cc, x, y, w, h):
            continue
        if min(w, h)/max(w, h) > 0.80 and area/(w*h) > 0.68:
            cands.append((area, c))
    return max(cands, key=lambda t: t[0])[1] if cands else None


def fondo_lineal(lin, vis):
    """RGB lineal del fondo: esquina superior derecha, siempre libre."""
    h, w = lin.shape[:2]
    reg = lin[int(h*0.04):int(h*0.16), int(w*0.80):int(w*0.96)]
    return np.median(reg.reshape(-1, 3), axis=0)


def factor_color(lin, vis):
    """Factor de calibracion estimado desde el fondo neutro."""
    obs = fondo_lineal(lin, vis) * RAZON_FONDO
    return cal.a_lineal(cal.REFERENCIA[IDX_GRIS]) / np.maximum(obs, 1e-9)


def banda_flor(rgb, bbox_cc, cuadro, margen=0.02):
    """Lado derecho anclado al cuadro de escala (presente en el 99%). Lado
    izquierdo al borde de la carta cuando existe; cuando no, a su posicion
    tipica. Sin esto, las fotos sin carta median fondo y etiqueta: una daba
    626 mm2 con a*=0 y b*=0, valores de gris neutro."""
    H, W = rgb.shape[:2]
    if bbox_cc is not None:
        x, y, w, h = bbox_cc
        x0 = x + w if x + w/2 < W/2 else 0
    else:
        x0 = int(W * BORDE_CARTA)
    if cuadro is not None:
        xq, yq, wq, hq = cv2.boundingRect(cuadro)
        x1 = xq if xq + wq/2 > W/2 else W
    else:
        x1 = W
    mg = int(W*margen)
    x0, x1 = max(0, x0 + mg), min(W, x1 - mg)
    return (x0, x1) if x1 - x0 > 80 else (int(W*0.40), int(W*0.78))


def color_central(lin, vis, bb, cuadro, frac=0.45):
    """Color del nucleo de la banda, SIN segmentar. Rompe el circulo de que
    clasificar necesita el color y medir el color necesita la mascara."""
    x0, x1 = banda_flor(vis, bb, cuadro)
    H_, W_ = vis.shape[:2]
    cx = (x0+x1)//2
    sx, sy = int((x1-x0)*frac/2), int(H_*frac/2)
    sub_v = vis[max(0, H_//2-sy):H_//2+sy, cx-sx:cx+sx]
    sub_l = lin[max(0, H_//2-sy):H_//2+sy, cx-sx:cx+sx]
    if sub_v.size == 0:
        return None
    lab = cv2.cvtColor(sub_v, cv2.COLOR_RGB2LAB).astype(float)
    sat = np.hypot(lab[..., 1]-128, lab[..., 2]-128)
    Lv = lab[..., 0]
    obj = (sat > np.percentile(sat, 75)) | (np.abs(Lv-np.median(Lv)) >
                                            2.5*np.std(Lv))
    if obj.sum() < 200:
        obj = sat > np.percentile(sat, 85)
    if obj.sum() < 100:
        return None
    px = np.clip(cal.a_srgb(sub_l[obj] * factor_color(lin, vis)), 0, 255)
    lb = rgb2lab((px/255).reshape(-1, 1, 3)).reshape(-1, 3)
    return {"L": float(np.median(lb[:, 0])), "a": float(np.median(lb[:, 1])),
            "b": float(np.median(lb[:, 2])),
            "croma": float(np.median(np.hypot(lb[:, 1], lb[:, 2])))}


def grupo_de(c):
    if c is None:
        return "purpura oscura"
    if c["croma"] < 12:
        return "blanca/crema"
    if c["L"] < 40:
        return "purpura oscura"
    return "azul"

    

def es_etiqueta(rgb, mask_comp):
    """Rectangulo claro, uniforme y sin saturacion."""
    ct = cv2.findContours(mask_comp, cv2.RETR_EXTERNAL,
                          cv2.CHAIN_APPROX_SIMPLE)[0]
    if not ct:
        return False
    c = max(ct, key=cv2.contourArea)
    area = cv2.contourArea(c)
    if area < 500:
        return False
    x, y, w, h = cv2.boundingRect(c)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(float)
    sat = float(np.median(np.hypot(lab[..., 1][mask_comp > 0]-128,
                                   lab[..., 2][mask_comp > 0]-128)))
    L = float(np.median(lab[..., 0][mask_comp > 0]))
    return area/max(1, w*h) > 0.85 and sat < 8 and L > 180


def mascara_flor(rgb, bbox_cc, cuadro, k_umbral=4.0, cierre=15,
                 area_min_px=3000):
    """Distancia al color del fondo en Lab. No supone nada sobre el color de
    la flor: un petalo azul difiere en a*/b*, uno blanco en L*."""
    x0, x1 = banda_flor(rgb, bbox_cc, cuadro)
    if x1 - x0 < 80:
        return None
    lab = cv2.cvtColor(rgb[:, x0:x1], cv2.COLOR_RGB2LAB).astype(np.float32)
    L, A, B = lab[..., 0], lab[..., 1]-128, lab[..., 2]-128
    d = np.sqrt((L-np.median(L))**2 + (A-np.median(A))**2 +
                (B-np.median(B))**2)
    mad = np.median(np.abs(d-np.median(d)))*1.4826 + 1e-6
    m = (d > np.median(d) + k_umbral*mad).astype(np.uint8)*255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN,  np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((cierre, cierre), np.uint8))
    n, lc, st, cen = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return None
    sub_rgb = rgb[:, x0:x1]
    cands = []
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        if a < max(area_min_px*0.1, 400):
            continue
        pieza = (lc == i).astype(np.uint8)*255
        if es_etiqueta(sub_rgb, pieza):
            continue
        cands.append((a, i))
    if not cands:
        return None
    a_may, i_may = max(cands)
    if a_may < area_min_px:
        return None
    cx, cy = cen[i_may]
    lado = np.sqrt(a_may)
    out = np.zeros(m.shape, np.uint8)
    for a, i in cands:
        if i == i_may or np.hypot(cen[i][0]-cx, cen[i][1]-cy) < 1.2*lado:
            out[lc == i] = 255
    full = np.zeros(rgb.shape[:2], np.uint8)
    full[:, x0:x1] = out
    return binary_fill_holes(full > 0).astype(np.uint8)*255


def solidez_de(m):
    ct = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    if not ct:
        return 0.0
    h = cv2.convexHull(max(ct, key=cv2.contourArea))
    ah = cv2.contourArea(h)
    return float((m > 0).sum()/ah) if ah > 0 else 0.0


KS_FONDO = np.arange(2.0, 40.1, 1.0)
W_SOMBRA = 0.5


def limpiar_mascara(m, rgb, x0, x1, area_min_px=3000):
    """El mayor componente y los cercanos (petalos sueltos), sin etiqueta ni
    cuadro, con relleno completo: una flor es un objeto unico y compacto.
    Los componentes SECUNDARIOS que tocan el borde de la banda se descartan:
    la flor nunca llega hasta ahi, la etiqueta si (IMG_9910)."""
    n, lc, st, cen = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return None
    cands = []
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        if a < 400:
            continue
        pieza = (lc == i).astype(np.uint8)*255
        if es_etiqueta(rgb, pieza):
            continue
        xi, wi = st[i, cv2.CC_STAT_LEFT], st[i, cv2.CC_STAT_WIDTH]
        toca = xi <= x0 + 2 or xi + wi >= x1 - 2
        cands.append((a, i, toca))
    if not cands:
        return None
    a_may, i_may, _ = max(cands, key=lambda t: t[0])
    if a_may < area_min_px:
        return None
    cx, cy = cen[i_may]
    lado = np.sqrt(a_may)
    out = np.zeros_like(m)
    for a, i, toca in cands:
        if i == i_may:
            out[lc == i] = 255
        elif not toca and np.hypot(cen[i][0]-cx, cen[i][1]-cy) < 1.2*lado:
            out[lc == i] = 255
    return binary_fill_holes(out > 0).astype(np.uint8)*255


def mascara_referencia(rgb, bbox_cc, cuadro):
    """Mascara aproximada que solo sirve para localizar la flor y excluirla
    del ajuste del fondo. No necesita ser precisa: el ajuste es robusto y
    rechaza los pixeles de petalo que queden fuera de ella."""
    for k in (6.0, 4.0, 3.0, 2.0):
        m = mascara_flor(rgb, bbox_cc, cuadro, k)
        if m is not None:
            return m
    return None


def distancia_fondo_local(rgb, bbox_cc, cuadro, m_ref, w_sombra=W_SOMBRA):
    """Distancia Lab de cada pixel a una superficie de FONDO LOCAL, con el
    oscurecimiento sin cambio de color ponderado a la baja.

    1) Fondo local. El metodo anterior media el contraste respecto a la
    mediana de toda la banda, suponiendo fondo uniforme. El fotobox tiene
    vineteado: un petalo blanco junto a una zona clara del fondo tenia
    contraste casi nulo. En CIAT32160 se perdia medio petalo (259 mm2,
    solidez 0.75); con fondo local se recupera entero (361 mm2, 0.90).
    Se ajusta un polinomio de segundo grado por canal Lab a pixeles lejanos a
    la flor, con rechazo iterativo de residuos > 3 MAD.

    2) Sombra. Una sombra sobre fondo gris neutro baja la luminancia pero NO
    cambia el color. Con peso completo entraba como halo (IMG_0648: 396 mm2
    frente a 307 reales). El oscurecimiento pesa w_sombra; el aclarado y el
    cambio cromatico conservan peso completo:
        purpura -> mas oscuro y cromatico: se detecta por el color
        blanco  -> mas claro: peso completo
        verde   -> cromatico: se detecta por el color
        sombra  -> mas oscuro y neutro: queda cerca del ruido del fondo
    Probados 1.0, 0.5 y 0.25 en 18 fotos: 0.25 estrechaba el pedunculo
    marron de CIAT19221 (88 -> 80 mm2) y recortaba petalo en CIAT32197
    (72 -> 65, solidez 0.81). Se usa 0.5."""
    x0, x1 = banda_flor(rgb, bbox_cc, cuadro)
    lab = cv2.cvtColor(rgb[:, x0:x1], cv2.COLOR_RGB2LAB).astype(np.float32)
    H, W = lab.shape[:2]
    mr = (m_ref[:, x0:x1] if m_ref is not None
          else np.zeros((H, W), np.uint8))
    r = max(31, int(0.8*np.sqrt(max(1, (mr > 0).sum())))) | 1
    lejos = cv2.dilate(mr, np.ones((r, r), np.uint8)) == 0
    ys, xs = np.nonzero(lejos)
    if len(xs) < 2000:
        return None
    sel = np.random.default_rng(0).choice(len(xs), min(25000, len(xs)),
                                          replace=False)
    ys, xs = ys[sel], xs[sel]

    def diseno(x, y):
        x = x/W - 0.5
        y = y/H - 0.5
        return np.stack([np.ones_like(x), x, y, x*x, x*y, y*y], 1)

    Xd = diseno(xs.astype(float), ys.astype(float))
    yy, xx = np.mgrid[0:H, 0:W]
    Xa = diseno(xx.ravel().astype(float), yy.ravel().astype(float))
    fondo = np.zeros_like(lab)
    for c in range(3):
        v = lab[..., c][ys, xs]
        w = np.ones(len(v), bool)
        for _ in range(3):
            coef, *_ = np.linalg.lstsq(Xd[w], v[w], rcond=None)
            res = v - Xd @ coef
            s_ = np.median(np.abs(res[w]))*1.4826 + 1e-6
            w = np.abs(res) < 3*s_
        fondo[..., c] = (Xa @ coef).reshape(H, W)
    dL = lab[..., 0] - fondo[..., 0]
    dab = np.hypot(lab[..., 1] - fondo[..., 1], lab[..., 2] - fondo[..., 2])
    dL_ef = np.where(dL < 0, w_sombra*dL, dL)
    d = np.sqrt(dL_ef**2 + dab**2)
    dfo = d[ys, xs]
    med = float(np.median(dfo))
    mad = float(np.median(np.abs(dfo - med))*1.4826 + 1e-6)
    return x0, x1, d, med, mad


def segmentar_flor(rgb, bbox_cc, cuadro, grupo=None, cierre=15,
                   sol_min=0.80, tol=1.5, ks=KS_FONDO):
    """Umbral sobre la distancia al fondo local, elegido donde el area deja
    de caer; entre los que empatan, el mas bajo (uno alto recorta el
    pedunculo, de bajo contraste).

    Mismo metodo y mismo rango de umbrales para los tres grupos de color. El
    grupo se registra como rasgo pero no interviene en la segmentacion, asi
    que las medidas son comparables por construccion. 'grupo' se conserva en
    la firma solo por compatibilidad.

    Frente a GrabCut: ambos recuperaban el petalo perdido, pero GrabCut
    cortaba el pedunculo en 3 de 10 fotos, y el pedunculo es parte del
    organo."""
    m_ref = mascara_referencia(rgb, bbox_cc, cuadro)
    r = distancia_fondo_local(rgb, bbox_cc, cuadro, m_ref)
    if r is None:
        return None, float("nan"), "sin fondo"
    x0, x1, d, med, mad = r
    curva = []
    for k in ks:
        m = (d > med + k*mad).astype(np.uint8)*255
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE,
                             np.ones((cierre, cierre), np.uint8))
        full = np.zeros(rgb.shape[:2], np.uint8)
        full[:, x0:x1] = m
        mm = limpiar_mascara(full, rgb, x0, x1)
        if mm is None:
            continue
        s = solidez_de(mm)
        # Solidez claramente > 1 indica componentes dispersos (un caso llego a
        # 1.69). Valores de 1.00-1.01 son artefacto numerico: el conteo de
        # pixeles incluye los del borde y el casco los corta por la mitad.
        if s > 1.05:
            continue
        curva.append({"k": float(k), "area": int((mm > 0).sum()),
                      "sol": s, "m": mm})
    if len(curva) < 4:
        return None, float("nan"), "curva corta"
    A = np.array([c["area"] for c in curva], float)
    K = np.array([c["k"] for c in curva])
    dA = np.full(len(A), np.inf)
    for i in range(1, len(A)-1):
        dA[i] = abs(A[i+1]-A[i-1])/max(1e-9, K[i+1]-K[i-1])/max(1.0, A[i])
    val = [i for i in range(1, len(A)-1)
           if curva[i]["sol"] >= sol_min and A[i] >= 0.45*A[0]]
    if not val:
        val = list(range(1, len(A)-1))
    d_min = min(dA[i] for i in val)
    empatan = [i for i in val if dA[i] <= d_min*tol + 1e-9]
    mejor = curva[min(empatan, key=lambda i: K[i])]
    aviso = ""
    if mejor["k"] >= ks[-1] - 1e-6:
        aviso = "K_BORDE"
    elif mejor["area"] < 0.50*A[0]:
        aviso = "AREA_REDUCIDA"
    elif mejor["sol"] < sol_min:
        aviso = f"SOLIDEZ:{mejor['sol']:.2f}"
    return mejor["m"], mejor["k"], aviso



def refinar_grabcut_union(rgb, m_ini, x0, x1, iters=5):
    """Refinamiento para flores BLANCAS: GrabCut desde la mascara actual,
    UNIDO a ella.

    Los petalos blancos tienen margenes finos y translucidos que dejan ver el
    gris del fondo, con contraste casi nulo: el umbral los pierde. GrabCut
    modela el color de flor y fondo y corta por grafo con coherencia espacial,
    asi que los recupera. Por si solo cortaba el pedunculo (3 de 10 fotos);
    con la UNION nunca se pierde lo que ya estaba, solo se anade.
    Medido en 26 flores blancas: CIAT32195 IMG_0660 92 -> 134 mm2 e IMG_0661
    91 -> 122; las otras 24 cambiaron entre +0.5% y +5.8%."""
    ys, xs = np.nonzero(m_ini)
    if len(xs) < 500:
        return None
    lado = np.sqrt(len(xs))
    H, W = m_ini.shape
    mg = int(0.7*lado)
    y0, y1 = max(0, ys.min()-mg), min(H, ys.max()+mg)
    xa, xb = max(x0, xs.min()-mg), min(x1, xs.max()+mg)
    crop = cv2.cvtColor(np.ascontiguousarray(rgb[y0:y1, xa:xb]),
                        cv2.COLOR_RGB2BGR)
    mc = m_ini[y0:y1, xa:xb]
    r_in = max(5, int(0.10*lado)) | 1
    r_out = max(21, int(0.9*lado)) | 1
    gc = np.full(mc.shape, cv2.GC_BGD, np.uint8)
    gc[cv2.dilate(mc, np.ones((r_out, r_out), np.uint8)) > 0] = cv2.GC_PR_BGD
    gc[mc > 0] = cv2.GC_PR_FGD
    gc[cv2.erode(mc, np.ones((r_in, r_in), np.uint8)) > 0] = cv2.GC_FGD
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(crop, gc, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        return None
    res = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD),
                   255, 0).astype(np.uint8)
    full = np.zeros_like(m_ini)
    full[y0:y1, xa:xb] = res
    return limpiar_mascara(cv2.bitwise_or(full, m_ini), rgb, x0, x1)




def dispersion_color(lin, m, fac):
    """Heterogeneidad cromatica: sustituye al detector de mancha, que era
    inestable. L_sd y a_sd correlacionan 0.81 y 0.83 con la fraccion clara."""
    me = cv2.erode(m, np.ones((7, 7), np.uint8))
    usar = me if (me > 0).sum() > 500 else m
    px = np.clip(cal.a_srgb(lin[usar > 0] * fac), 0, 255)
    lab = rgb2lab((px/255).reshape(-1, 1, 3)).reshape(-1, 3)
    L, A, B = lab[:, 0], lab[:, 1], lab[:, 2]
    cro = np.hypot(A, B)
    return {
        "L_iqr": float(np.percentile(L, 75)-np.percentile(L, 25)),
        "croma_sd": float(cro.std()),
        "croma_iqr": float(np.percentile(cro, 75)-np.percentile(cro, 25)),
        "L_p90_p10": float(np.percentile(L, 90)-np.percentile(L, 10)),
        "croma_p90_p10": float(np.percentile(cro, 90)-np.percentile(cro, 10)),
    }

def procesar(ruta_cr3, ruta_mascara=None):
    lin, vis = rv.leer_raw_par(ruta_cr3)
    bb = bbox_colorchecker(vis)
    cuadro = mascara_cuadro(vis, bb)
    if cuadro is not None:
        (_, _), (wq, hq), _ = cv2.minAreaRect(cuadro)
        px_mm = ((wq + hq) / 2) / LADO_CUADRO_MM
        inferida = 0
    else:
        px_mm = PX_MM_GLOBAL
        inferida = 1

    c_cen = color_central(lin, vis, bb, cuadro)
    grupo = grupo_de(c_cen)
    m, k, aviso = segmentar_flor(vis, bb, cuadro, grupo)
    if m is None:
        return None, aviso or "sin mascara"
    # Flores blancas: se recupera el margen translucido con GrabCut en union
    refinado = 0
    if grupo == "blanca/crema":
        x0, x1 = banda_flor(vis, bb, cuadro)
        mu = refinar_grabcut_union(vis, m, x0, x1)
        if mu is not None:
            m = mu
            refinado = 1
    cts = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    if not cts:
        return None, "sin contorno"
    c = max(cts, key=cv2.contourArea)
    A = float((m > 0).sum())
    P = float(cv2.arcLength(c, True))
    (_, _), (w_, h_), _ = cv2.minAreaRect(c)

    d = {"px_por_mm": px_mm, "escala_inferida": inferida,
         "grupo_color": grupo, "k_umbral": k,
         "tiene_carta": int(bb is not None),
         "refinado_grabcut": refinado,
         "n_componentes": len(cts),
         "area_mm2": A/px_mm**2, "perimetro_mm": P/px_mm,
         "largo_mm": max(w_, h_)/px_mm, "ancho_mm": min(w_, h_)/px_mm,
         "razon_LA": max(w_, h_)/max(1e-6, min(w_, h_)),
         "area_hull_mm2": cv2.contourArea(cv2.convexHull(c))/px_mm**2,
         "solidez": A/max(1e-6, cv2.contourArea(cv2.convexHull(c))),
         "circularidad": 4*np.pi*A/max(1e-6, P**2)}
    try:
        coef = efourier.efd(c.reshape(-1, 2).astype(float), n=10)
        for i in range(10):
            for j, nom in enumerate("abcd"):
                d[f"efd_{nom}{i+1}"] = coef[i, j]
    except Exception:
        pass

    fac = factor_color(lin, vis)
    me = cv2.erode(m, np.ones((7, 7), np.uint8))
    usar = me if (me > 0).sum() > 500 else m
    d.update(rv.indices_color(cal.a_srgb(lin[usar > 0] * fac)))
    d.update(dispersion_color(lin, m, fac))

    avisos = [aviso] if aviso else []
    if inferida:
        avisos.append("ESCALA_INFERIDA")
    # Limites del aviso en mm2 reales (antes 100 y 600 con la escala de 1 cm).
    # CIAT32172, de 2200 mm2 reales, es una flor grande real.
    if d["area_mm2"] < 400 or d["area_mm2"] > 2400:
        avisos.append(f"AREA:{d['area_mm2']:.0f}")
    d["aviso"] = "; ".join(avisos)

    if ruta_mascara:
        Image.fromarray(m).save(ruta_mascara)
    return d, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, default=0)
    args = ap.parse_args()

    salida = RAIZ / "results" / "tables" / "rasgos_flores.csv"
    salida.parent.mkdir(parents=True, exist_ok=True)
    mascaras = RAIZ / "data" / "interim" / "mascaras_flores"
    mascaras.mkdir(parents=True, exist_ok=True)

    with open(METADATA / "image_metadata.csv", encoding="utf-8") as fh:
        conjunto = [r for r in csv.DictReader(fh)
                    if r["organo"] == "flor" and r["accesion"]]

    hechas = set()
    if salida.exists():
        with open(salida, encoding="utf-8") as fh:
            hechas = {r["archivo_original"] for r in csv.DictReader(fh)}
    pend = [r for r in conjunto if r["archivo_original"] not in hechas]
    if args.limite:
        pend = pend[:args.limite]
    print(f"Total {len(conjunto)} | hechas {len(hechas)} | pendientes {len(pend)}")
    if not pend:
        print("Nada que hacer.")
        return

    cr3 = indexar_cr3()
    print(f"CR3 indexados: {len(cr3)}\n")

    t0 = time.time()
    campos, w = None, None
    with open(salida, "a", newline="", encoding="utf-8") as fh:
        for i, r in enumerate(pend, 1):
            fila = {k: r.get(k, "") for k in
                    ["archivo_original", "accesion", "organo",
                     "surco", "celda", "carpeta_origen"]}
            fila.update(estado="OK", nota="")
            p = cr3.get(r["archivo_original"].replace(".JPG", ""))
            if p is None:
                fila.update(estado="ERROR", nota="sin CR3")
                d = {}
            else:
                nom_m = r["archivo_original"].replace(".JPG", ".png")
                try:
                    d, err = procesar(p, mascaras / nom_m)
                except Exception as e:
                    tb = traceback.format_exc().strip().splitlines()
                    ln = [x for x in tb if "procesar_flores.py" in x]
                    donde = ln[-1].split(",")[1].strip() if ln else "?"
                    d, err = None, f"{type(e).__name__} en {donde}: {e}"[:150]
                if d is None:
                    fila.update(estado="ERROR", nota=err)
                    d = {}
                elif d.get("aviso"):
                    fila.update(estado="REVISAR", nota=d["aviso"])
            fila.update(d)
            if w is None:
                campos = list(fila.keys())
                w = csv.DictWriter(fh, fieldnames=campos)
                if not hechas:
                    w.writeheader()
            w.writerow({k: fila.get(k, "") for k in campos})
            fh.flush()
            os.fsync(fh.fileno())
            if i % 25 == 0 or i == len(pend):
                s = time.time() - t0
                print(f"  {i}/{len(pend)}   {s/i:.1f} s/foto   "
                      f"faltan ~{s/i*(len(pend)-i)/60:.0f} min")

    with open(salida, encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    print(f"\nGuardado: {salida}   ({len(filas)} filas)")
    print("\nESTADO")
    for e, n in Counter(f["estado"] for f in filas).most_common():
        print(f"  {e:10} {n:>4}")
    print("\nERRORES")
    for a, n in Counter(f["nota"] for f in filas
                        if f["estado"] == "ERROR").most_common():
        print(f"  {n:>4}  {a}")
    print("\nAVISOS (agrupados)")
    tipos = Counter()
    for f in filas:
        if f["estado"] != "REVISAR":
            continue
        for t in ["K_BORDE", "AREA_REDUCIDA", "SOLIDEZ", "ESCALA_INFERIDA",
                  "AREA:"]:
            if t in f["nota"]:
                tipos[t.rstrip(":")] += 1
    for t, n in tipos.most_common():
        print(f"  {n:>4}  {t}")
    print("\nGRUPOS DE COLOR")
    for g, n in Counter(f["grupo_color"] for f in filas
                        if f.get("grupo_color")).most_common():
        print(f"  {n:>4}  {g}")


if __name__ == "__main__":
    main()