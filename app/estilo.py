"""Sistema visual común de la aplicación (paleta y tipografía de las diapositivas del proyecto) y utilidades de imagen."""
import cv2
import numpy as np
import streamlit as st
from matplotlib.colors import LinearSegmentedColormap

FRANJA = ["#F4C81E", "#C7CC38", "#8FBE41", "#52B06B", "#2A9F72", "#14876B", "#0B6353"]
COL = {"clasico": "#8A93A0", "rf": "#8FBE41", "unet": "#2A9F72", "sam": "#0B6353"}
AMARILLO, VERDE = "#F4C81E", "#8FBE41"
RAMPA = LinearSegmentedColormap.from_list("rampa", ["#2B3542", "#0B6353", "#2A9F72", "#8FBE41", "#C7CC38", "#F4C81E"])
CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600;700&family=IBM+Plex+Mono&display=swap');
html, body, [class*="css"], .stMarkdown, .stMetric { font-family: 'IBM Plex Sans', 'Segoe UI', sans-serif; }
.franja { display:flex; height:6px; margin:-0.5rem 0 1.2rem 0; } .franja span { flex:1; }
.rotulo { color:#2A9F72; letter-spacing:4px; text-transform:uppercase; font-size:14px; font-weight:600; }
.titulo { color:#FFFFFF; font-size:40px; font-weight:700; line-height:1.15; margin:0.2rem 0; }
.subtitulo { color:#F4C81E; font-size:20px; margin-bottom:1rem; }
.terminal { background:#161C23; border-left:6px solid #2A9F72; border-radius:8px; padding:14px 18px; font-family:'IBM Plex Mono', Consolas, monospace;
            font-size:14.5px; color:#E4E9EE; min-height:110px; line-height:1.65; }
.terminal .tt { color:#8A93A0; font-size:12px; letter-spacing:3px; text-transform:uppercase; margin-bottom:6px; }
.terminal .tp { color:#F4C81E; } .terminal .ok { color:#8FBE41; } .terminal .seg { color:#8A93A0; } .terminal .err { color:#F5A24A; }
.cursor { animation: parpadeo 1s step-start infinite; color:#8FBE41; } @keyframes parpadeo { 50% { opacity:0; } }
.muestra { width:100%; height:110px; border-radius:8px; border:2px solid #FFFFFF; }
.destacado { background:#E8F3DA; border-left:10px solid #8FBE41; color:#22331A; font-weight:600; padding:12px 16px; border-radius:4px; }
</style>"""


def preparar(pagina, rotulo, titulo, subtitulo):
    """Configura la página y dibuja la franja de colores y la cabecera (rótulo, título con el mensaje y subtítulo)."""
    st.set_page_config(page_title=f"Clitoria · {pagina}", page_icon="🌸", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown('<div class="franja">' + "".join(f'<span style="background:{c}"></span>' for c in FRANJA) + "</div>", unsafe_allow_html=True)
    st.markdown(f'<div class="rotulo">{rotulo}</div><div class="titulo">{titulo}</div><div class="subtitulo">{subtitulo}</div>', unsafe_allow_html=True)


def num(x, d=1):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def a_color(m, vmin=None, vmax=None):
    m = np.asarray(m, np.float32)
    vmin = np.nanpercentile(m, 1) if vmin is None else vmin
    vmax = np.nanpercentile(m, 99) if vmax is None else vmax
    return (RAMPA(np.clip((m - vmin) / (vmax - vmin + 1e-9), 0, 1))[..., :3] * 255).astype(np.uint8)


def contorno(img, mask, color, grosor=3):
    out = np.ascontiguousarray(np.asarray(img).copy())
    cs, _ = cv2.findContours((np.asarray(mask) > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    cv2.drawContours(out, cs, -1, (255, 255, 255), grosor + 3)
    cv2.drawContours(out, cs, -1, c, grosor)
    return out


def terminal(lineas, activo=False, titulo="medir_flor · cuatro métodos · CPU"):
    filas = "".join(f'<div><span class="tp">$</span> {l}</div>' for l in lineas)
    return f'<div class="terminal"><div class="tt">{titulo}</div>{filas}{"<span class=cursor>▌</span>" if activo else ""}</div>'


def plotly_oscuro(fig, alto=300):
    fig.update_layout(height=alto, margin=dict(l=10, r=10, t=30, b=10), template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="IBM Plex Sans, Segoe UI, sans-serif"))
    return fig