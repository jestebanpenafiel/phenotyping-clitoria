"""
Calibracion de color con carta CameraTrax 24ColorCard.

Valores de referencia del fabricante (sRGB 0-255), en orden de lectura:
filas 1-3 son colores, la fila 4 son los neutros de blanco a negro.

La correccion se ajusta en espacio LINEAL, no en sRGB: el JPEG esta
codificado con gamma y un ajuste lineal sobre los valores tal cual
subestima la correccion (en prueba sintetica, dE 3.92 frente a 0.92).
"""
import numpy as np

REFERENCIA = np.array([
    [116,  81,  67], [199, 147, 129], [ 91, 122, 156],
    [ 90, 108,  64], [130, 128, 176], [ 92, 190, 172],
    [224, 124,  47], [ 68,  91, 170], [198,  82,  97],
    [ 94,  58, 106], [159, 189,  63], [230, 162,  39],
    [ 34,  63, 147], [ 67, 149,  74], [180,  49,  57],
    [238, 198,  32], [193,  84, 151], [ 12, 136, 170],
    [243, 238, 243], [200, 202, 202], [161, 162, 161],
    [120, 121, 120], [ 82,  83,  83], [ 49,  48,  51],
], dtype=float)

IDX_NEUTROS = np.arange(18, 24)


def a_lineal(x):
    x = np.asarray(x, float) / 255.0
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def a_srgb(y):
    y = np.clip(np.asarray(y, float), 0, 1)
    return 255 * np.where(y <= 0.0031308, 12.92 * y,
                          1.055 * y ** (1 / 2.4) - 0.055)


def indices_referencia(ia, ib, lum, f_gris):
    """Mapea cada parche detectado a su numero de referencia 0-23.

    'ia' ya es el indice de columna en la rejilla: solo hace falta su
    SENTIDO. En la fila de neutros la columna 0 es el blanco, asi que si la
    luminancia decrece al crecer ia, el sentido ya es correcto. Se evita
    asignar por rango porque un parche ausente desplazaria a todos los demas.
    """
    sel = ib == f_gris
    if sel.sum() < 3:
        return None
    corr = np.corrcoef(ia[sel].astype(float), lum[sel])[0, 1]
    col = ia if corr < 0 else (5 - ia)
    fila = 3 - np.abs(ib - int(f_gris))      # los neutros son la fila 3
    m = fila * 6 + col
    m[(col < 0) | (col > 5) | (fila < 0) | (fila > 3)] = -1
    return m


def _diseno(O, grado):
    if grado == 1:
        return np.hstack([O, np.ones((len(O), 1))])
    return np.hstack([O, O ** 2,
                      O[:, [0]] * O[:, [1]], O[:, [1]] * O[:, [2]],
                      O[:, [0]] * O[:, [2]], np.ones((len(O), 1))])


def ajustar_ccm(obs, ref, grado=1):
    """Matriz de correccion de color en espacio lineal."""
    M, *_ = np.linalg.lstsq(_diseno(a_lineal(obs), grado), a_lineal(ref),
                            rcond=None)
    return M

def ajustar_ccm_robusto(obs, ref, grado=1, k=3.0, iters=3, min_parches=12):
    """Ajuste con rechazo de parches atipicos.

    Un solo parche mal mapeado arrastra toda la matriz por minimos cuadrados:
    en prueba sintetica, el error de los parches CORRECTOS pasaba de 5.93 a
    31.05 por un unico intercambio. El rechazo por MAD lo neutraliza.
    Devuelve (M, residuos, mascara_usados).
    """
    obs, ref = np.asarray(obs, float), np.asarray(ref, float)
    usar = np.ones(len(obs), bool)
    M = None
    for _ in range(iters):
        M, *_ = np.linalg.lstsq(_diseno(a_lineal(obs[usar]), grado),
                                a_lineal(ref[usar]), rcond=None)
        e = np.sqrt(((aplicar_ccm(obs, M, grado) - ref) ** 2).sum(1))
        med = np.median(e)
        mad = np.median(np.abs(e - med)) + 1e-9
        nuevo = e < med + k * 1.4826 * mad
        if nuevo.sum() < min_parches or np.array_equal(nuevo, usar):
            break
        usar = nuevo
    e = np.sqrt(((aplicar_ccm(obs, M, grado) - ref) ** 2).sum(1))
    return M, e, usar


def aplicar_ccm(rgb, M, grado=1):
    forma = np.shape(rgb)
    O = a_lineal(rgb).reshape(-1, 3)
    return a_srgb(_diseno(O, grado) @ M).reshape(forma)


def error_ccm(obs, ref, M, grado=1):
    """Error por parche tras la correccion, en unidades sRGB."""
    pred = aplicar_ccm(obs, M, grado)
    return np.sqrt(((pred - ref) ** 2).sum(axis=1))