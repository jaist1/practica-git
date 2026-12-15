"""Bocetos de tres arreglos para el motivo D («Andén vacío») — canción 2.

AUTORÍA: motivo, armonía, estructura e instrumentación propuestos por el asistente
(Claude) el 2026-12-15, a petición del autor. BOCETOS (~45 s) para elegir.
Estética Frutiger Aero: limpio y brillante, SIN degradación de cinta (a diferencia de la piloto).
Todo sintetizado en motor/sintesis.py; ningún archivo de audio externo.
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "motor"))
import sintesis as s  # noqa: E402
from arreglo import melodia, acordes, mezclar, rms_db  # noqa: E402

MOTIVO_D = [(71, 2), (76, 1), (69, 3), (None, 2), (71, .5), (66, 4.5), (None, 2)]


def vidrio(n, d, k):
    """Campana FM de 'vidrio': ratio armónico 4, índice moderado, decaimiento medio."""
    return s.campana_fm(n, max(d, 3.0), ratio=4.0, indice=2.0, t60=2.8)


def voz_suave(n, d, k):
    return s.lead_pulso(n, d, ancho=0.5, vibrato=0.004, brillo=1300, semilla=k)


def piano_limpio(n, d, k):
    return s.piano_sintetizado(n, d, 0.55, k, t60=7)


def traqueteo(tempo, total_seg, patron, ciclo_beats, desde_beat=0, semilla=0):
    """Golpes de rueda: `patron` = posiciones (en negras) dentro de un ciclo de `ciclo_beats`."""
    negra = 60 / tempo
    r = s.rng(semilla)
    out = np.zeros(s.n_muestras(total_seg))
    b = desde_beat
    k = 0
    while b * negra < total_seg:
        for p in patron:
            t = (b + p) * negra + r.normal(0, 0.006)
            s.colocar(out, s.golpe_rail(r.uniform(0.6, 1.0), semilla=k), max(t, 0))
            k += 1
        b += ciclo_beats
    return s.pasa_bajos(out, 3500)


def pad_brillante(lista, tempo, T, cpa, semilla, **kw):
    """Pad limpio + capa de 'brillo' una octava arriba (entrada lenta)."""
    base = acordes(lista, tempo, T, cpa, semilla=semilla, brillo=4500, detune_cents=7, wow=0.0008, **kw)
    alto = acordes([[n + 12 for n in a] for a in lista], tempo, T, cpa, semilla=semilla + 50, brillo=6500,
                   detune_cents=5, wow=0.0005, ataque=3.0, release=3.0)
    return s.chorus(base + 0.35 * alto, 0.002, 0.25)


# =============================================================== ARREGLO 1
def arreglo_1():
    """«Expreso de cristal» — 60 BPM. Brillante: añade terceras (Mimaj9 ↔ Domaj9#11),
    traqueteo regular, motivo en vidrio FM + voz suave, burbujas y viento."""
    tempo, compases = 60, 12
    T = compases * 4 + 6
    emaj9, cmaj9 = [52, 56, 59, 63, 66], [48, 55, 59, 62, 66]
    pad = pad_brillante([emaj9, cmaj9], tempo, T, 2, semilla=1)
    bajo = np.zeros(s.n_muestras(T))
    for c in range(0, compases, 2):
        s.colocar(bajo, s.subgrave(40 if (c // 2) % 2 == 0 else 36, 8 - 0.2, ataque=0.5), c * 4)
    mel = melodia(vidrio, tempo, 16, T, MOTIVO_D, 12) + melodia(vidrio, tempo, 32, T, MOTIVO_D, 12)
    voz = melodia(voz_suave, tempo, 32, T, MOTIVO_D)
    tren = traqueteo(tempo, T, [0, 0.25, 2, 2.25], 4, semilla=3)
    sala = s.ir_sintetica(t60=5.0, oscuridad=0.3, semilla=4)
    pistas = {
        "pad": (s.reverb(pad, sala, 0.35), -25),
        "bajo": (bajo, -29),
        "vidrio": (s.reverb(s.ecos_irregulares(s.panear(mel, -0.2)), sala, 0.45), -24),
        "voz": (s.reverb(s.panear(voz, 0.2), sala, 0.4), -30),
        "tren": (s.reverb(s.panear(tren, 0.1), sala, 0.3), -31),
        "rumor": (s.rumor_tren(T, 5), -36),
        "burbujas": (s.reverb(s.burbujas(T, 0.8, 6), sala, 0.5), -40),
        "viento": (s.fundido(s.viento(T, 7), ent=3), -35),
    }
    mix, pistas = mezclar(pistas)
    return s.fundido(mix, sal=5), pistas


# =============================================================== ARREGLO 2
def arreglo_2():
    """«Vagón entre nubes» — 54 BPM. Ambiguo: acordes sin tercera hechos con las
    notas del motivo, sin percusión, piano limpio, viento protagonista y una
    'nube' que lo filtra todo y lo vuelve a abrir."""
    tempo, compases = 54, 10
    negra = 60 / tempo
    T = compases * 4 * negra + 6
    esus2, asus2, bsus4 = [52, 54, 59, 64], [57, 59, 64, 69], [59, 64, 66, 71]
    pad = s.chorus(acordes([esus2, asus2, bsus4, esus2], tempo, T, 2, semilla=11, brillo=3500,
                           detune_cents=6, wow=0.001, ataque=2.5, release=3.5), 0.002, 0.2)
    dron = s.subgrave(40, T - 4, ataque=3, release=3)
    piano = melodia(piano_limpio, tempo, 8, T, MOTIVO_D)
    fragmento = melodia(vidrio, tempo, 32, T, MOTIVO_D[:2], 12)
    sala = s.ir_sintetica(t60=7.0, predelay=0.05, oscuridad=0.5, semilla=12)
    pistas = {
        "pad": (s.reverb(pad, sala, 0.4), -25),
        "dron": (dron, -31),
        "piano": (s.reverb(s.panear(piano, -0.1), sala, 0.4), -22),
        "vidrio": (s.reverb(s.ecos_irregulares(s.panear(fragmento, 0.3)), sala, 0.6), -33),
        "rumor": (s.pasa_bajos(s.rumor_tren(T, 13), 120), -38),
        "viento": (s.fundido(s.viento(T, 14, vel=0.05), ent=2), -29),
    }
    mix, pistas = mezclar(pistas)
    # la nube: compases 6–8 todo se oscurece y vuelve
    n = len(mix)
    t = np.arange(n) / s.SR
    c = 4 * negra
    fc = np.interp(t, [0, 6 * c, 7 * c, 8 * c, 8.5 * c, T + 10], [16000, 16000, 450, 450, 16000, 16000])
    mix = s.pasa_bajos_variable(mix, fc)
    return s.fundido(mix, sal=5), pistas


# =============================================================== ARREGLO 3
def arreglo_3():
    """«Ventanilla en cinco» — 66 BPM. Extraño: el traqueteo va en ciclos de 5 tiempos
    contra el motivo en 4 (nunca coinciden igual), acordes que se deslizan medio tono
    (Mimaj7 ↔ Famaj7) y un eco fantasma del motivo a distancia de tritono, casi inaudible."""
    tempo, compases = 66, 12
    negra = 60 / tempo
    T = compases * 4 * negra + 6
    emaj7, fmaj7 = [52, 56, 59, 63], [53, 57, 60, 64]
    pad = pad_brillante([emaj7, fmaj7], tempo, T, 2, semilla=21)
    bajo = np.zeros(s.n_muestras(T))
    for c in range(0, compases, 2):
        s.colocar(bajo, s.subgrave(40 if (c // 2) % 2 == 0 else 41, 8 * negra - 0.2, ataque=0.4), c * 4 * negra)
    mel = melodia(vidrio, tempo, 16, T, MOTIVO_D, 12) + melodia(vidrio, tempo, 32, T, MOTIVO_D, 12)
    voz = melodia(voz_suave, tempo, 16, T, MOTIVO_D)
    fantasma = melodia(vidrio, tempo, 17, T, MOTIVO_D, 18) + melodia(vidrio, tempo, 33, T, MOTIVO_D, 18)
    tren = traqueteo(tempo, T, [0, 0.25, 2.5, 2.75], 5, semilla=23)
    sala = s.ir_sintetica(t60=5.5, oscuridad=0.35, semilla=24)
    pistas = {
        "pad": (s.reverb(pad, sala, 0.35), -25),
        "bajo": (bajo, -29),
        "vidrio": (s.reverb(s.panear(mel, -0.2), sala, 0.45), -25),
        "voz": (s.reverb(s.panear(voz, 0.15), sala, 0.4), -28),
        "fantasma": (s.reverb(s.panear(fantasma, 0.7), sala, 0.8), -41),
        "tren": (s.reverb(s.panear(tren, -0.1), sala, 0.3), -30),
        "burbujas": (s.reverb(s.burbujas(T, 1.4, 25), sala, 0.5), -38),
        "viento": (s.fundido(s.viento(T, 26), ent=3), -37),
    }
    mix, pistas = mezclar(pistas)
    return s.fundido(mix, sal=5), pistas


if __name__ == "__main__":
    for nombre, fn in (("1_expreso_de_cristal", arreglo_1), ("2_vagon_entre_nubes", arreglo_2),
                       ("3_ventanilla_en_cinco", arreglo_3)):
        mix, pistas = fn()
        mix = s.pasa_altos(s.saturar(mix / (np.max(np.abs(mix)) + 1e-9), 1.1), 22)
        assert np.all(np.isfinite(mix)), nombre
        print(nombre, f"{len(mix) / s.SR:.1f}s", " | ".join(f"{k} {rms_db(p):.0f}" for k, p in pistas.items()))
        s.guardar_wav24(os.path.join(AQUI, f"boceto_{nombre}.wav"), mix)
