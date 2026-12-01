# destino: app/estilo.py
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
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');
html, body, [class*="css"], .stMarkdown, .stMetric { font-family: 'IBM Plex Sans', 'Segoe UI', sans-serif; }
.block-container { padding-top: 1.6rem; max-width: 1480px; }
.franja { display:flex; height:6px; margin:-0.5rem 0 1.2rem 0; border-radius:3px; overflow:hidden; } .franja span { flex:1; }
.rotulo { color:#2A9F72; letter-spacing:4px; text-transform:uppercase; font-size:14px; font-weight:600; }
.titulo { color:#FFFFFF; font-size:40px; font-weight:700; line-height:1.15; margin:0.2rem 0; letter-spacing:-0.02em; }
.subtitulo { color:#F4C81E; font-size:20px; margin-bottom:1rem; }
.terminal { background:#161C23; border-left:6px solid #2A9F72; border-radius:8px; padding:14px 18px; font-family:'IBM Plex Mono', Consolas, monospace;
            font-size:14.5px; color:#E4E9EE; min-height:110px; line-height:1.65; }
.terminal .tt { color:#8A93A0; font-size:12px; letter-spacing:3px; text-transform:uppercase; margin-bottom:6px; }
.terminal .tp { color:#F4C81E; } .terminal .ok { color:#8FBE41; } .terminal .seg { color:#8A93A0; } .terminal .err { color:#F5A24A; }
.cursor { animation: parpadeo 1s step-start infinite; color:#8FBE41; } @keyframes parpadeo { 50% { opacity:0; } }
.muestra { width:100%; height:110px; border-radius:8px; border:2px solid #FFFFFF; }
.seccion { color:#8A93A0; font-family:'IBM Plex Mono', Consolas, monospace; font-size:12px; letter-spacing:.22em; text-transform:uppercase; margin:2.2rem 0 .8rem; }
.tarjetas { display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:16px; }
.tarjeta-nav { position:relative; display:block; padding:20px 22px 18px; border-radius:16px; text-decoration:none !important; color:#E4E9EE !important;
               background:linear-gradient(160deg, rgba(42,159,114,.10), rgba(23,29,37,.6)); border:1px solid rgba(255,255,255,.08);
               box-shadow:0 18px 40px -26px rgba(0,0,0,.8); transition:transform .35s cubic-bezier(.22,1,.36,1), border-color .3s, box-shadow .3s; }
.tarjeta-nav:hover { transform:translateY(-4px); border-color:rgba(244,200,30,.55); box-shadow:0 24px 44px -24px rgba(244,200,30,.25); }
.tarjeta-nav .num { font-family:'IBM Plex Mono', Consolas, monospace; font-size:12px; color:#8FBE41; letter-spacing:.14em; }
.tarjeta-nav .tit { display:block; margin-top:8px; font-size:20px; font-weight:600; letter-spacing:-.01em; color:#FFFFFF; }
.tarjeta-nav .txt { display:block; margin-top:6px; font-size:14px; line-height:1.5; color:#B8C0CA; }
.tarjeta-nav .ir { position:absolute; right:20px; top:18px; color:#F4C81E; font-size:20px; transition:transform .3s; }
.tarjeta-nav:hover .ir { transform:translateX(4px); }
.tarjeta-nav.pronto { opacity:.55; pointer-events:none; }
.objetivo { padding:16px 18px; border-radius:14px; background:rgba(35,44,55,.55); border:1px solid rgba(255,255,255,.06); height:100%; }
.objetivo b { display:block; color:#FFFFFF; font-size:16px; margin-bottom:4px; } .objetivo span { color:#B8C0CA; font-size:14px; line-height:1.5; }
</style>"""


def preparar(pagina, rotulo=None, titulo=None, subtitulo=None):
    """Configura la página; con rótulo, dibuja además la franja de colores y la cabecera (rótulo, título con el mensaje y subtítulo)."""
    st.set_page_config(page_title=f"Clitoria · {pagina}", page_icon="🌸", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    if rotulo is not None:
        st.markdown('<div class="franja">' + "".join(f'<span style="background:{c}"></span>' for c in FRANJA) + "</div>", unsafe_allow_html=True)
        st.markdown(f'<div class="rotulo">{rotulo}</div><div class="titulo">{titulo}</div><div class="subtitulo">{subtitulo}</div>', unsafe_allow_html=True)


def seccion(texto):
    st.markdown(f'<div class="seccion">{texto}</div>', unsafe_allow_html=True)


def tarjetas_nav(items):
    """Tarjetas de navegación: [(número, título, texto, ruta de la página o None si aún no existe)]."""
    html = '<div class="tarjetas">'
    for num_, tit, txt, ruta in items:
        clase = "tarjeta-nav" if ruta else "tarjeta-nav pronto"
        href = f'href="{ruta}" target="_self"' if ruta else ""
        html += f'<a class="{clase}" {href}><span class="num">{num_}</span><span class="ir">→</span><span class="tit">{tit}</span><span class="txt">{txt}</span></a>'
    st.markdown(html + "</div>", unsafe_allow_html=True)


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
