"""
Lectura de etiquetas de accesion en fotografias de Clitoria.

La etiqueta contiene: accesion (CIAT+numero), parcela (P1N-lote-posicion),
organo, fecha e iniciales. Solo la accesion es identificador; la parcela
se usa como control cruzado.

NOTA: el campo de organo impreso dice HOJAS en todas las fotos del lote,
incluidas vainas y flores. No sirve para validar la clasificacion.
"""
import re

RE_ACC     = re.compile(r'CIAT\s*([0-9OILS]+)')
RE_ACC_FUZ = re.compile(r'C[I1L|]?\s*A\s*T\s*([0-9OILS]+)')
RE_PAR     = re.compile(
    r'P[\s\-–—_]*([0-9OIL|])\s*N[\s\-–—_]*([0-9]+)[\s\-–—_]*([0-9]+)', re.I)

CONF_DIGITO = {"O": "0", "o": "0", "I": "1", "i": "1",
               "l": "1", "L": "1", "|": "1"}

ANGULOS = (180, 0, 90, 270)
UMBRAL_OK = 0.80


def a_digitos(s):
    return "".join(CONF_DIGITO.get(c, c) for c in s)


def parse_accesion(texto):
    """-> (accesion, normalizada, alerta)

    Captura el token completo tras CIAT: un regex de solo digitos se detiene
    ante una letra sustituida y trunca el numero silenciosamente
    (CIAT217O0 -> CIAT217, plausible y por tanto indetectable despues).
    """
        # NO borrar espacios: el regex ya lleva \s* para "CIAT 21697", y quitarlos
    # pega fragmentos vecinos del OCR ("CIAT32155" + "14" -> CIAT3215514).
    t = texto.upper()
    dudoso = False
    m = RE_ACC.search(t)
    if not m:
        m = RE_ACC_FUZ.search(t)
        dudoso = bool(m)
    if not m:
        return None, False, "sin_patron"
    bruto = m.group(1)
    limpio = a_digitos(bruto)
    if not limpio.isdigit():
        return None, False, f"token_no_numerico:{bruto}"
    alertas = []
    if not (3 <= len(limpio) <= 5):
        alertas.append(f"longitud_atipica:{len(limpio)}")
    if dudoso:
        alertas.append("prefijo_dudoso")
    return f"CIAT{limpio}", limpio != bruto, ";".join(alertas)


def parse_parcela(fragmentos):
    """Recibe la LISTA de fragmentos del OCR, no el texto unido.

    Unirlos con '|' introduce falsos positivos: la barra esta en la clase de
    digitos confundibles y forma parcelas inexistentes cuando el OCR
    fragmenta la etiqueta. Lote y posicion deben ser digitos reales.
    """
    m = RE_PAR.search(" ".join(fragmentos))
    if not m:
        return ""
    d1 = CONF_DIGITO.get(m.group(1), m.group(1))
    if not d1.isdigit():
        return ""
    return f"P{int(d1)}N-{int(m.group(2))}-{int(m.group(3))}"


def clasificar(acc, normalizada, alerta, confianza):
    if not acc:
        return "NO_LEIDO"
    if normalizada or alerta:
        return "REVISAR"
    return "OK" if confianza >= UMBRAL_OK else "BAJA_CONFIANZA"


def leer_etiqueta(ruta, reader, tam=(2000, 1333), angulos=ANGULOS):
    """Prueba rotaciones hasta encontrar la accesion.

    No modifica ni reescribe la imagen: la rotacion acertada se devuelve
    como dato para aplicarla en memoria mas adelante.
    """
    import numpy as np
    from PIL import Image

    img = Image.open(ruta)
    img.draft('RGB', tam)
    img = img.convert("RGB").resize(tam)
    frag_ref = []
    for ang in angulos:
        res = reader.readtext(np.array(img.rotate(ang, expand=True)))
        frags = [t for _, t, _ in res]
        if ang == angulos[0]:
            frag_ref = frags
        acc, norm, alerta = parse_accesion(" ".join(frags))
        if acc:
            conf = max((c for _, t, c in res if "CIAT" in t.upper()), default=0.0)
            return dict(accesion=acc, parcela=parse_parcela(frags),
                        confianza=round(conf, 3), rotacion=ang,
                        normalizada=norm, alerta=alerta,
                        texto=" | ".join(frags),
                        estado=clasificar(acc, norm, alerta, conf))
    return dict(accesion="", parcela="", confianza=0.0, rotacion="",
                normalizada=False, alerta="", texto=" | ".join(frag_ref),
                estado="NO_LEIDO")