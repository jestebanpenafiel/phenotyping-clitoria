"""Estilo único de figuras del proyecto (F-26).

Paleta: Palmer penguins (Horst, Hill y Gorman, 2020), un color por órgano.
Normas de formato: "ieee" (artículo de la asignatura) y "frontiers" (artículo de revista).
Sin títulos ni notas dentro de la figura: la explicación va en el pie.
"""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

COLOR_ORGANO = {"vaina": "#FF8C00", "hoja": "#008B8B", "flor": "#A020F0"}  # darkorange, cyan4, purple
GRIS = "#333333"
MM = 1 / 25.4

# Ancho en mm, letra base en pt y estilo de letra de panel de cada norma.
NORMAS = {
    "ieee":      {"una_columna": 88.9, "doble_columna": 181.0, "letra": 9, "panel": "minuscula_abajo"},
    "frontiers": {"una_columna": 85.0, "doble_columna": 180.0, "letra": 9, "panel": "mayuscula_arriba"},
}
NORMA = "ieee"


def aplicar_estilo(norma="ieee"):
    """Fija la norma activa y la tipografía, los tamaños y los ejes de todas las figuras."""
    global NORMA
    NORMA = norma
    t = NORMAS[norma]["letra"]
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": t, "axes.labelsize": t, "xtick.labelsize": t, "ytick.labelsize": t,
        "legend.fontsize": t, "axes.titlesize": t,
        "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 3, "ytick.major.size": 3,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
        "axes.edgecolor": GRIS, "axes.labelcolor": GRIS, "text.color": GRIS,
        "xtick.color": GRIS, "ytick.color": GRIS, "legend.frameon": False,
        "figure.dpi": 150, "savefig.dpi": 300, "pdf.fonttype": 42, "ps.fonttype": 42,
    })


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