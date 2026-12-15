"""Utilidades de arreglo compartidas entre canciones (colocar melodías, acordes, mezclar)."""
import numpy as np

import sintesis as s


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12)


def melodia(instr, tempo, inicio_beat, total_seg, notas, transporte=0):
    """Coloca una lista de (nota|None, duración en negras) con instr(nota, dur_s, semilla). Devuelve mono."""
    negra = 60 / tempo
    out = np.zeros(s.n_muestras(total_seg))
    b = inicio_beat
    for k, (nota, dur) in enumerate(notas):
        if nota is not None:
            s.colocar(out, instr(nota + transporte, dur * negra, k), b * negra)
        b += dur
    return out


def acordes(acordes_lista, tempo, total_seg, compases_por_acorde=1, desde=0, hasta=None, semilla=0,
            beats_por_compas=4, **kw):
    """Pad de acordes en ciclo. kw van a sintesis.pad_degradado."""
    negra = 60 / tempo
    compas = beats_por_compas * negra
    out = np.zeros((s.n_muestras(total_seg), 2))
    hasta = hasta if hasta is not None else 10 ** 6
    c, k = desde, 0
    while c * compas < total_seg and c < hasta:
        dur = compases_por_acorde * compas
        s.colocar(out, s.pad_degradado(acordes_lista[k % len(acordes_lista)], dur + 0.6, semilla=semilla + k, **kw),
                  c * compas)
        c += compases_por_acorde
        k += 1
    return out


def mezclar(pistas):
    """pistas: {nombre: (audio, nivel_objetivo_dB_RMS)} -> (mezcla, pistas niveladas)."""
    niveladas = {}
    for k, (p, objetivo) in pistas.items():
        p = s.pasa_altos(s.a_estereo(p), 22)
        niveladas[k] = p * 10 ** ((objetivo - rms_db(p)) / 20)
    largo = max(len(p) for p in niveladas.values())
    out = np.zeros((largo, 2))
    for p in niveladas.values():
        out[: len(p)] += p
    return out, niveladas
