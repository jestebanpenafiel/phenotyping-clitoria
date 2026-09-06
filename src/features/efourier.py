"""Descriptores elipticos de Fourier (Kuhl & Giardina 1982).

Describen un contorno cerrado con coeficientes invariantes a tamano,
rotacion, traslacion y punto de inicio: la forma queda independiente de
como se coloco el organo sobre el fondo al fotografiarlo.
"""
import numpy as np


def efd(contorno, n=20, normalizar=True):
    """contorno: array (N,2) del contorno cerrado. -> (n,4) coeficientes."""
    c = np.asarray(contorno, dtype=float)
    d = np.diff(c, axis=0, append=c[:1])
    dt = np.sqrt((d ** 2).sum(axis=1))
    dt[dt == 0] = 1e-9
    t = np.concatenate([[0], np.cumsum(dt)])
    T = t[-1]
    phi = 2 * np.pi * t / T
    coef = np.zeros((n, 4))
    for k in range(1, n + 1):
        cs = (np.cos(k * phi[1:]) - np.cos(k * phi[:-1])) / dt
        sn = (np.sin(k * phi[1:]) - np.sin(k * phi[:-1])) / dt
        f = T / (2 * k ** 2 * np.pi ** 2)
        coef[k - 1] = [f * (d[:, 0] * cs).sum(), f * (d[:, 0] * sn).sum(),
                       f * (d[:, 1] * cs).sum(), f * (d[:, 1] * sn).sum()]
    return normalizar_efd(coef) if normalizar else coef


def normalizar_efd(coef):
    """Normalizacion por la primera elipse: invariante a tamano y rotacion."""
    a1, b1, c1, d1 = coef[0]
    theta = 0.5 * np.arctan2(2 * (a1 * b1 + c1 * d1),
                             a1 ** 2 + c1 ** 2 - b1 ** 2 - d1 ** 2)
    ct, st = np.cos(theta), np.sin(theta)
    A = a1 * ct + b1 * st
    C = c1 * ct + d1 * st
    psi = np.arctan2(C, A)
    E = np.hypot(A, C)
    cp, sp = np.cos(psi), np.sin(psi)
    out = np.zeros_like(coef)
    for k in range(len(coef)):
        a, b, cc_, d = coef[k]
        m = (np.array([[cp, sp], [-sp, cp]])
             @ np.array([[a, b], [cc_, d]])
             @ np.array([[np.cos((k + 1) * theta), -np.sin((k + 1) * theta)],
                         [np.sin((k + 1) * theta),  np.cos((k + 1) * theta)]]))
        out[k] = (m / E).ravel()
    return out