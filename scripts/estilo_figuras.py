"""Estilo único de figuras del proyecto (F-26).

Paleta tomada de las figuras de referencia del proyecto (tonos de la identidad CGIAR, saturación media):
vaina naranja, hoja verde, flor azul; grises pizarra para texto, ejes y rejilla.
Normas:
  presentacion  letra de panel en negrita + descriptor gris ("A  Accesiones por órgano"), Segoe UI 10 pt
  ieee          (a), (b) centradas bajo cada panel, sin descriptores, Arial 9 pt, 88.9 o 181 mm
  apa           A, B arriba a la izquierda, sin descriptores, Arial 9 pt; número, título y nota van fuera
  frontiers     A, B arriba a la izquierda, sin descriptores, Arial 9 pt, 85 o 180 mm
Fuera de 'presentacion', toda la explicación va en el pie de figura.
"""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb

ORGANOS = ("vaina", "hoja", "flor")
NOMBRE_ORGANO = {"vaina": "pod", "hoja": "leaf", "flor": "flower"}  # figure labels are in English
COLOR_ORGANO = {"vaina": "#F28A55", "hoja": "#3DA57A", "flor": "#4A7EBB"}
# Colores para otras categorías (países, grupos...), en este orden.
CATEGORICA = ["#3DA57A", "#4A7EBB", "#F28A55", "#C9D23A", "#DE7EAE",
              "#72AED2", "#A3C65A", "#128A66", "#96DED2", "#F6A272"]
SIN_DATO, FONDO_PUNTOS = "#D3D9DF", "#B4BECA"
TEXTO, TEXTO_SUAVE, EJE, REJILLA = "#36425A", "#6B7785", "#8A96A2", "#E6EAEE"
MM = 1 / 25.4

NORMAS = {
    "presentacion": {"una_columna": 120.0, "doble_columna": 240.0, "letra": 10, "fuente": "Segoe UI",
                     "panel": "letra_y_descriptor"},
    "ieee":         {"una_columna": 88.9, "doble_columna": 181.0, "letra": 9, "fuente": "Arial",
                     "panel": "minuscula_abajo"},
    "apa":          {"una_columna": 85.0, "doble_columna": 165.0, "letra": 9, "fuente": "Arial",
                     "panel": "mayuscula_arriba"},
    "frontiers":    {"una_columna": 85.0, "doble_columna": 180.0, "letra": 9, "fuente": "Arial",
                     "panel": "mayuscula_arriba"},
}
NORMA = "presentacion"


def aplicar_estilo(norma="presentacion"):
    """Fija la norma activa y la tipografía, los colores y los ejes de todas las figuras."""
    global NORMA
    NORMA = norma
    n, t = NORMAS[norma], NORMAS[norma]["letra"]
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": [n["fuente"], "Arial", "DejaVu Sans"],
        "font.size": t, "axes.labelsize": t, "xtick.labelsize": t - 0.5, "ytick.labelsize": t - 0.5,
        "legend.fontsize": t, "axes.titlesize": t + 1,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.linewidth": 0.8, "axes.edgecolor": EJE,
        "xtick.major.width": 0.8, "ytick.major.width": 0.8, "xtick.major.size": 3, "ytick.major.size": 3,
        "xtick.color": EJE, "ytick.color": EJE, "xtick.labelcolor": TEXTO, "ytick.labelcolor": TEXTO,
        "axes.labelcolor": TEXTO, "text.color": TEXTO, "axes.titlecolor": TEXTO,
        "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
        "grid.color": REJILLA, "grid.linewidth": 0.6,
        "legend.frameon": False, "legend.handletextpad": 0.4,
        "figure.dpi": 150, "savefig.dpi": 300, "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def _mezcla(color, con, f):
    a, b = to_rgb(color), to_rgb(con)
    return tuple((1 - f) * x + f * y for x, y in zip(a, b))


def claro(color, f=0.6):
    return _mezcla(color, "white", f)


def oscuro(color, f=0.25):
    return _mezcla(color, "black", f)


def _color(clave):
    """Acepta un órgano ('vaina', 'hoja', 'flor') o un color directo."""
    return COLOR_ORGANO.get(clave, clave)


def estilo_barras(clave):
    """Para ax.bar(..., **estilo_barras(o)): relleno de color y borde fino algo más oscuro."""
    c = _color(clave)
    return {"facecolor": claro(c, 0.12), "edgecolor": oscuro(c, 0.2), "linewidth": 0.7}


def estilo_puntos(clave):
    """Para ax.scatter(..., **estilo_puntos(o))."""
    c = _color(clave)
    return {"facecolor": c, "edgecolor": oscuro(c, 0.25), "linewidth": 0.6, "s": 24, "alpha": 0.9}


def estilo_fondo():
    """Puntos de contexto en gris pizarra semitransparente."""
    return {"color": FONDO_PUNTOS, "s": 6, "alpha": 0.45, "linewidth": 0}


def estilo_relleno(clave):
    """Rellenos claros para densidades o bandas."""
    return {"color": claro(_color(clave), 0.6), "linewidth": 0}


def estilo_linea(clave):
    return {"color": _color(clave), "linewidth": 1.4}


def figura(ancho="doble_columna", alto_mm=65, **kw):
    """Crea una figura con el ancho de la norma activa."""
    return plt.subplots(figsize=(NORMAS[NORMA][ancho] * MM, alto_mm * MM), layout="constrained", **kw)


def rotulo(i):
    """Rótulo del panel i para el pie: (a), (b)... en IEEE; (A), (B)... en las demás normas."""
    return f"({'abcdefghij'[i]})" if NORMAS[NORMA]["panel"] == "minuscula_abajo" else f"({'ABCDEFGHIJ'[i]})"


def etiqueta_panel(ax, i, descriptor=""):
    """IEEE: (a) bajo el panel. APA y Frontiers: A arriba a la izquierda.
    Presentación: A en negrita oscura y, a continuación, el descriptor en gris."""
    estilo = NORMAS[NORMA]["panel"]
    if estilo == "minuscula_abajo":
        previo = ax.get_xlabel()
        ax.set_xlabel((previo + "\n" if previo else "") + rotulo(i))
        return
    letra = ax.set_title("ABCDEFGHIJ"[i], loc="left", fontweight="bold", color=TEXTO)
    if estilo == "letra_y_descriptor" and descriptor:
        ax.annotate(descriptor, xy=(1, 0), xycoords=letra, xytext=(5, 0), textcoords="offset points",
                    va="bottom", ha="left", color=TEXTO_SUAVE, fontsize=mpl.rcParams["axes.titlesize"])


def guardar(fig, ruta_base):
    """Guarda PNG (presentación), TIFF con compresión LZW y PDF vectorial, a 300 dpi."""
    ruta_base = Path(ruta_base)
    ruta_base.parent.mkdir(parents=True, exist_ok=True)
    salidas = [ruta_base.parent / f"{ruta_base.name}{s}" for s in (".png", ".tif", ".pdf")]  # with_suffix rompe nombres con punto, como 0.1_...
    fig.savefig(salidas[0])
    fig.savefig(salidas[1], pil_kwargs={"compression": "tiff_lzw"})
    fig.savefig(salidas[2])
    return salidas