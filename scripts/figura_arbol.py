"""
Arbol circular (NJ de referencia) con anillos y corona de imagenes.
El circulo ocupa un cuadrado a la izquierda; la lista de anillos, la leyenda
y las barras de escala van en un panel a la derecha (parametro panel).

Tipos de anillo (diccionarios):
  {"tipo": "color",     "nombre": str, "f": accesion -> color}
  {"tipo": "doble",     "nombre": str, "f": accesion -> (color_dentro, color_fuera)}
  {"tipo": "multi",     "nombre": str, "f": accesion -> [(color, peso), ...]}
  {"tipo": "gradiente", "nombre": str, "serie": pd.Series, "cmap": str,
   "unidad": str, "rango": (min, max) o None}
  {"tipo": "barras",    "nombre": str, "serie": pd.Series, "color": str,
   "etiquetas": bool, "formato": "{:.1f}", "textos": {accesion: str}}
  {"tipo": "barras_multi", "nombre": str, "f": accesion -> [(valor, color), ...],
   "maximo": float, "texto": accesion -> str}
                        varias barras finas por casilla (p. ej., una por ano)
Corona: dict accesion -> (ruta_png, ancho_mm, alto_mm), imagenes RGBA con el
eje largo vertical.
"""
import io
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from matplotlib.colors import Normalize, ListedColormap
from matplotlib.cm import ScalarMappable

TIPOS = ("color", "doble", "multi", "gradiente", "barras", "barras_multi")


def xy(r, th):
    t = np.radians(th)
    return r*np.cos(t), r*np.sin(t)


def _rot(th):
    derecha = (th % 360) < 90 or (th % 360) > 270
    return (th if derecha else th - 180), ("left" if derecha else "right")


def geometria(tree, hueco=0.06, r_hoja=1.0, modo="cladograma"):
    terms = tree.get_terminals()
    n = len(terms)
    ANG, ALT, RAD = {}, {}, {}
    for i, t in enumerate(terms):
        ANG[id(t)] = 90 + 360*(1 - hueco)*i/(n - 1)
    prof = tree.depths()
    for c in tree.find_clades(order="postorder"):
        if c.is_terminal():
            ALT[id(c)] = 0
        else:
            a_ = [ANG[id(h)] for h in c.clades]
            ANG[id(c)] = (min(a_) + max(a_))/2
            ALT[id(c)] = 1 + max(ALT[id(h)] for h in c.clades)
    d_max = max(max(prof[t], 0) for t in terms)
    for c in tree.find_clades():
        RAD[id(c)] = (r_hoja*(1 - ALT[id(c)]/ALT[id(tree.root)]) if modo == "cladograma"
                      else r_hoja*max(prof[c], 0)/d_max)
    return {"ANG": ANG, "RAD": RAD, "hojas": [t.name for t in terms],
            "ang": {t.name: ANG[id(t)] for t in terms},
            "d": 360*(1 - hueco)/(n - 1), "hueco": hueco, "r_hoja": r_hoja}


def _gradiente(an):
    s = an["serie"].astype(float)
    lo, hi = an.get("rango") or (np.nanmin(s.values), np.nanmax(s.values))
    base = plt.get_cmap(an.get("cmap", "Purples"))
    cmap = ListedColormap(base(np.linspace(0.08, 1, 256)))
    norm = Normalize(lo, hi)
    f = lambda a: (cmap(norm(s[a])) if a in s.index and np.isfinite(s[a]) else "#EEEEEE")
    return f, (cmap, norm, an.get("unidad", ""))


def _alto(an):
    if an["tipo"] == "barras_multi":
        return 0.32
    if an["tipo"] != "barras":
        return 0.075
    return 0.30 if an.get("etiquetas") else 0.17


def figura_arbol(tree, geo, anillos, salida, *, paleta, en_linaje, corona=None,
                 orient="radial", filas=2, escala="comun", radial_max=0.6,
                 dpi=300, fig_in=16, panel=0.45, pais=None, color_pais=None,
                 leyenda=(), texto_sup="", texto_inf=""):
    for an in anillos:
        if an["tipo"] not in TIPOS:
            raise ValueError(f"Tipo de anillo desconocido: {an['tipo']}")
    ANG, RAD, hojas = geo["ANG"], geo["RAD"], geo["hojas"]
    ang, d, hueco, R = geo["ang"], geo["d"], geo["hueco"], geo["r_hoja"]
    th_lab = 90 - 360*hueco/2
    r0 = R + (0.075 if pais is not None else 0.04)
    altos = [_alto(an) for an in anillos]
    r_fin = r0 + sum(altos)

    if corona:
        imgs = [a for a in hojas if a in corona]
        ext = lambda a: ((max(corona[a][1], corona[a][2]),) * 2 if orient == "vertical"
                         else (corona[a][1], corona[a][2]))
        r_base = r_fin + 0.3
        for _ in range(4):
            disp = (2 if filas == 2 else 1)*r_base*np.radians(d)*0.9
            if escala == "comun":
                k_ = min(disp/max(ext(a)[0] for a in imgs),
                         radial_max/max(ext(a)[1] for a in imgs))
                K = {a: k_ for a in imgs}
            else:
                K = {a: min(disp/ext(a)[0], radial_max/ext(a)[1]) for a in imgs}
            r_ext = max(ext(a)[1]*K[a] for a in imgs)
            r_base = r_fin + 0.05 + 0.5*r_ext
        dr = 0.55*r_ext if filas == 2 else 0
        lim = r_base + dr + 0.5*r_ext + 0.05
    else:
        lim = r_fin + 0.12
    pt_u = fig_in*72/(2*lim)

    W = fig_in*(1 + panel)
    fig = plt.figure(figsize=(W, fig_in))
    frac = fig_in/W
    ax = fig.add_axes([0, 0, frac, 1])
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)

    for c in tree.get_nonterminals():
        rc = RAD[id(c)]
        a_ = [ANG[id(h)] for h in c.clades]
        ax.plot(*xy(rc, np.linspace(min(a_), max(a_), 40)),
                color=paleta["linaje"] if id(c) in en_linaje else paleta["rama"], lw=0.6)
        for h in c.clades:
            col = paleta["linaje"] if id(h) in en_linaje else paleta["rama"]
            ax.plot(*zip(xy(rc, ANG[id(h)]), xy(RAD[id(h)], ANG[id(h)])),
                    color=col, lw=1.1 if col == paleta["linaje"] else 0.6)
        if c.confidence is not None and c.confidence >= 90 and len(c.get_terminals()) >= 4:
            ax.plot(*xy(rc, ANG[id(c)]), "o", ms=3.2, color=paleta["texto"], zorder=4)

    if pais is not None:
        for a in hojas:
            c = pais.get(a)
            if c is None or pd.isna(c):
                continue
            rot, _ = _rot(ang[a])
            ax.text(*xy(R + 0.037, ang[a]), c, fontsize=5.5, rotation=rot,
                    rotation_mode="anchor", ha="center", va="center",
                    color=color_pais(c) if color_pais else paleta["texto"])

    escalas, r = [], r0
    for k_, (an, h_) in enumerate(zip(anillos, altos), 1):
        tipo = an["tipo"]
        if tipo in ("color", "gradiente"):
            f = an["f"] if tipo == "color" else None
            if tipo == "gradiente":
                f, (cmap, norm, uni) = _gradiente(an)
                escalas.append((k_, an["nombre"], cmap, norm, uni))
            for a in hojas:
                ax.add_patch(Wedge((0, 0), r + 0.065, ang[a] - d/2, ang[a] + d/2,
                                   width=0.065, color=f(a), ec="#F2F2F2", lw=0.25))
        elif tipo == "doble":
            for a in hojas:
                c1, c2 = an["f"](a)
                ax.add_patch(Wedge((0, 0), r + 0.038, ang[a] - d/2, ang[a] + d/2,
                                   width=0.038, color=c1, ec="#F2F2F2", lw=0.25))
                ax.add_patch(Wedge((0, 0), r + 0.065, ang[a] - d/2, ang[a] + d/2,
                                   width=0.027, color=c2, ec="#F2F2F2", lw=0.25))
        elif tipo == "multi":
            for a in hojas:
                partes = an["f"](a) or []
                if not partes:
                    ax.add_patch(Wedge((0, 0), r + 0.065, ang[a] - d/2, ang[a] + d/2,
                                       width=0.065, color="#FFFFFF", ec="#F2F2F2", lw=0.25))
                    continue
                total = sum(p for _, p in partes)
                t0 = ang[a] - d/2
                for col, p in partes:
                    t1 = t0 + d*p/total
                    ax.add_patch(Wedge((0, 0), r + 0.065, t0, t1, width=0.065,
                                       color=col, ec="white", lw=0.3))
                    t0 = t1
        elif tipo == "barras":
            s = an["serie"].astype(float)
            mx = np.nanmax(s.values)
            fmt = an.get("formato", "{:.1f}")
            textos = an.get("textos", {})
            for a in hojas:
                if a in s.index and np.isfinite(s[a]) and s[a] > 0:
                    w_ = 0.15*s[a]/mx
                    ax.add_patch(Wedge((0, 0), r + w_, ang[a] - d/2, ang[a] + d/2,
                                       width=w_, color=an.get("color", "#6D28D9"), lw=0))
                    if an.get("etiquetas"):
                        rot, ha = _rot(ang[a])
                        ax.text(*xy(r + w_ + 0.012, ang[a]),
                                textos.get(a, fmt.format(s[a])), fontsize=8,
                                rotation=rot, rotation_mode="anchor", ha=ha,
                                va="center", color=paleta["texto"])
        elif tipo == "barras_multi":
            mx = an["maximo"]
            for a in hojas:
                partes = an["f"](a) or []
                if not partes:
                    continue
                ancho = 0.92*d/len(partes)
                t0 = ang[a] - 0.46*d
                w_max = 0
                for valor, col in partes:
                    w_ = 0.18*valor/mx
                    w_max = max(w_max, w_)
                    ax.add_patch(Wedge((0, 0), r + w_, t0, t0 + ancho, width=w_,
                                       color=col, ec="#4B5563", lw=0.4))
                    t0 += ancho
                rot, ha = _rot(ang[a])
                ax.text(*xy(r + w_max + 0.012, ang[a]), an["texto"](a), fontsize=8,
                        rotation=rot, rotation_mode="anchor", ha=ha, va="center",
                        color=paleta["texto"])
        etq_r = r + (0.075 if tipo in ("barras", "barras_multi") else 0.033)
        ax.text(*xy(etq_r, th_lab), str(k_), fontsize=11, color=paleta["texto"],
                ha="center", va="center", fontweight="bold")
        r += h_

    if corona:
        for i, a in enumerate(hojas):
            if a not in corona:
                continue
            ruta, w_mm, h_mm = corona[a]
            th = ang[a]
            px = (max(2, round(w_mm*K[a]*pt_u*dpi/72)), max(2, round(h_mm*K[a]*pt_u*dpi/72)))
            im = Image.open(ruta).convert("RGBA").resize(px, Image.LANCZOS)
            giro = {"radial": th - 90, "invertida": th + 90, "vertical": 0}[orient]
            if giro:
                im = im.rotate(giro, resample=Image.BICUBIC, expand=True)
            ax.add_artist(AnnotationBbox(OffsetImage(np.array(im), zoom=72/dpi),
                                         xy(r_base + (i % 2)*dr, th), frameon=False))

    x0 = frac + 0.012
    ancho_panel = 1 - x0 - 0.02
    lista = "Rings, inside out:\n" + "\n".join(
        f"  {k_}  {an['nombre']}" for k_, an in enumerate(anillos, 1))
    if texto_sup:
        lista += "\n\n" + texto_sup
    fig.text(x0, 0.97, lista, fontsize=13, color=paleta["texto"], va="top",
             ha="left", family="monospace")
    n_lin = lista.count("\n") + 2
    if leyenda:
        fig.legend(handles=list(leyenda), loc="upper left", frameon=False, fontsize=12,
                   bbox_to_anchor=(x0, 0.97 - n_lin*0.017))
    for j, (k_, nombre, cmap, norm, uni) in enumerate(escalas):
        cax = fig.add_axes([x0 + 0.01, 0.10 + 0.075*j, ancho_panel*0.85, 0.014])
        cb = fig.colorbar(ScalarMappable(norm, cmap), cax=cax, orientation="horizontal")
        cb.outline.set_visible(False)
        cb.ax.tick_params(labelsize=10, colors=paleta["texto"])
        cax.set_title(f"{k_}  {nombre}" + (f" ({uni})" if uni else ""), fontsize=12,
                      color=paleta["texto"], loc="left", pad=4)
    if texto_inf:
        fig.text(x0, 0.025, texto_inf, fontsize=11, color=paleta["texto"],
                 ha="left", va="bottom")
    fig.savefig(salida.with_suffix(".png"), dpi=dpi)
    if dpi >= 300:
        fig.savefig(salida.with_suffix(".pdf"), dpi=dpi)
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=45)
    plt.close(fig)
    return buf.getvalue()