"""Estilo único de figuras del proyecto (F-26).

Paletas por órgano:
  tol_muted  Paul Tol (2021), esquema "muted"; apta para daltonismo (propuesta por defecto)
  okabe_ito  Okabe e Ito, difundida por Wong (2011, Nature Methods); apta para daltonismo
  penguins   palmerpenguins (Horst, Hill y Gorman, 2020); versión anterior, se conserva para comparar
Relleno suavizado (mezcla con blanco) y borde fino del mismo tono, algo más oscuro.
Normas de formato: "ieee" (artículo de la asignatura) y "frontiers" (artículo de revista).
Sin títulos ni notas dentro de la figura: la explicación va en el pie.
"""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb

ORGANOS = ("vaina", "hoja", "flor")
PALETAS = {
    "tol_muted": {"vaina": "#DDCC77", "hoja": "#44AA99", "flor": "#AA4499"},
    "okabe_ito": {"vaina": "#E69F00", "hoja": "#009E73", "flor": "#CC79A7"},
    "penguins":  {"vaina": "#FF8C00", "hoja": "#008B8B", "flor": "#A020F0"},
}
GRIS_TEXTO, GRIS_EJE, GRIS_REJILLA = "#333333", "#8C8C8C", "#E8E8E8"
MM = 1 / 25.4

# Ancho en mm, letra base en pt y estilo de letra de panel de cada norma.
NORMAS = {
    "ieee":      {"una_columna": 88.9, "doble_columna": 181.0, "letra": 9, "panel": "minuscula_abajo"},
    "frontiers": {"una_columna": 85.0, "doble_columna": 180.0, "letra": 9, "panel": "mayuscula_arriba"},
}
NORMA, PALETA, SUAVIDAD = "ieee", "tol_muted", 0.30


def aplicar_estilo(norma="ieee", paleta="tol_muted", suavidad=0.30):
    """Fija norma, paleta y suavidad del relleno, y la tipografía y los ejes de todas las figuras."""
    global NORMA, PALETA, SUAVIDAD
    NORMA, PALETA, SUAVIDAD = norma, paleta, suavidad
    t = NORMAS[norma]["letra"]
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": t, "axes.labelsize": t, "xtick.labelsize": t, "ytick.labelsize": t,
        "legend.fontsize": t, "axes.titlesize": t,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.linewidth": 0.6, "axes.edgecolor": GRIS_EJE,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 3, "ytick.major.size": 0,
        "xtick.color": GRIS_EJE, "ytick.color": GRIS_EJE,
        "xtick.labelcolor": GRIS_TEXTO, "ytick.labelcolor": GRIS_TEXTO,
        "axes.labelcolor": GRIS_TEXTO, "text.color": GRIS_TEXTO,
        "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
        "grid.color": GRIS_REJILLA, "grid.linewidth": 0.5,
        "legend.frameon": False,
        "figure.dpi": 150, "savefig.dpi": 300, "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def _mezcla(color, con, f):
    a, b = to_rgb(color), to_rgb(con)
    return tuple((1 - f) * x + f * y for x, y in zip(a, b))


def color_organo(organo):
    """Color base del órgano en la paleta activa."""
    return PALETAS[PALETA][organo]


def estilo_barras(organo):
    """Relleno suavizado y borde fino del mismo tono, para ax.bar(..., **estilo_barras(o))."""
    c = color_organo(organo)
    return {"facecolor": _mezcla(c, "white", SUAVIDAD), "edgecolor": _mezcla(c, "black", 0.15), "linewidth": 0.8}


def estilo_puntos(organo):
    """Para ax.scatter(..., **estilo_puntos(o))."""
    c = color_organo(organo)
    return {"facecolor": _mezcla(c, "white", SUAVIDAD), "edgecolor": _mezcla(c, "black", 0.15),
            "linewidth": 0.5, "s": 14}


def estilo_linea(organo):
    """Para ax.plot(..., **estilo_linea(o))."""
    return {"color": color_organo(organo), "linewidth": 1.2}


def figura(ancho="doble_columna", alto_mm=65, **kw):
    """Crea una figura con el ancho exacto de la norma activa."""
    return plt.subplots(figsize=(NORMAS[NORMA][ancho] * MM, alto_mm * MM), layout="constrained", **kw)


def rotulo(i):
    """Rótulo del panel i para el pie: (a), (b)... en IEEE; (A), (B)... en Frontiers."""
    return f"({'abcdefghij'[i]})" if NORMAS[NORMA]["panel"] == "minuscula_abajo" else f"({'ABCDEFGHIJ'[i]})"


def etiqueta_panel(ax, i):
    """IEEE: (a) centrada bajo el panel. Frontiers: A en negrita arriba a la izquierda."""
    if NORMAS[NORMA]["panel"] == "minuscula_abajo":
        previo = ax.get_xlabel()
        ax.set_xlabel((previo + "\n" if previo else "") + rotulo(i))
    else:
        ax.set_title("ABCDEFGHIJ"[i], loc="left", fontweight="bold")


def guardar(fig, ruta_base):
    """Guarda PNG (presentación), TIFF con compresión LZW y PDF vectorial, a 300 dpi."""
    ruta_base = Path(ruta_base)
    ruta_base.parent.mkdir(parents=True, exist_ok=True)
    salidas = [ruta_base.with_suffix(s) for s in (".png", ".tif", ".pdf")]
    fig.savefig(salidas[0])
    fig.savefig(salidas[1], pil_kwargs={"compression": "tiff_lzw"})
    fig.savefig(salidas[2])
    return salidas