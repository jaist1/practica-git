"""Bocetos de los tres arreglos propuestos para el motivo B («Eco que se va»).

AUTORÍA: motivo y arreglos (armonía, estructura, instrumentación) propuestos por el
asistente (Claude) el 2026-12-15, a petición del autor. Son BOCETOS (~40 s) para
elegir: no son la canción terminada.
Todo el audio se sintetiza en `motor/sintesis.py`; no se usa ningún archivo externo.
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "motor"))
import sintesis as s  # noqa: E402

# Motivo B tal como quedó elegido: (nota MIDI | None, duración en negras)
MOTIVO_B = [(65, .5), (69, .5), (74, 2), (72, 1), (71, 1.5), (69, .5), (None, 1), (67, .5), (69, 3.5)]


def melodia(instr, tempo, inicio_beat, total_seg, transporte=0, notas=MOTIVO_B, **kw):
    """Coloca el motivo con el instrumento dado. Devuelve mono."""
    negra = 60 / tempo
    out = np.zeros(s.n_muestras(total_seg))
    b = inicio_beat
    for k, (nota, dur) in enumerate(notas):
        if nota is not None:
            v = instr(nota + transporte, dur * negra, semilla=k, **kw)
            s.colocar(out, v, b * negra)
        b += dur
    return out


def acordes_pad(acordes, tempo, total_seg, compases_por_acorde=1, desde=0, hasta=None, semilla=0, **kw):
    negra = 60 / tempo
    out = np.zeros((s.n_muestras(total_seg), 2))
    hasta = hasta if hasta is not None else 10 ** 6
    c = desde
    k = 0
    while c * 4 * negra < total_seg and c < hasta:
        notas = acordes[k % len(acordes)]
        dur = compases_por_acorde * 4 * negra
        s.colocar(out, s.pad_degradado(notas, dur + 0.6, semilla=semilla + k, **kw), c * 4 * negra)
        c += compases_por_acorde
        k += 1
    return out


def graves(raices, tempo, total_seg, desde, hasta):
    negra = 60 / tempo
    out = np.zeros(s.n_muestras(total_seg))
    for c in range(desde, hasta):
        s.colocar(out, s.subgrave(raices[c % len(raices)], 4 * negra - 0.1), c * 4 * negra)
    return out


def mezclar(pistas):
    """pistas: {nombre: (audio, nivel_objetivo_dB_RMS)}. Ajusta cada pista a su
    nivel objetivo y suma. Devuelve la mezcla y las pistas ya niveladas (stems)."""
    niveladas = {}
    for k, (p, objetivo) in pistas.items():
        p = s.pasa_altos(s.a_estereo(p), 22)  # elimina componente continua
        niveladas[k] = p * 10 ** ((objetivo - rms_db(p)) / 20)
    largo = max(len(p) for p in niveladas.values())
    out = np.zeros((largo, 2))
    for p in niveladas.values():
        out[: len(p)] += p
    return out, niveladas


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12)


# =============================================================== ARREGLO 1
def arreglo_1():
    """«Fiesta tras la pared» — 66 BPM. La fiesta suena al otro lado de un
    tabique: bombo apagado, voces lejanas, campana FM + piano con el motivo."""
    tempo, compases = 66, 12
    negra = 60 / tempo
    T = compases * 4 * negra + 4
    dm9, gadd9, bbmaj7, c6 = [50, 57, 60, 64, 65], [55, 59, 62, 69], [58, 62, 65, 69], [55, 60, 64, 69]
    pad = acordes_pad([dm9, gadd9, bbmaj7, c6], tempo, T, brillo=1400, semilla=10)
    bajo = graves([38, 43, 34, 36], tempo, T, 2, 10)
    campana = melodia(s.campana_fm, tempo, 8, T, transporte=12)
    piano1 = melodia(lambda n, d, semilla: s.piano_sintetizado(n, d, 0.55, semilla), tempo, 8, T)
    piano2 = melodia(lambda n, d, semilla: s.piano_sintetizado(n, d, 0.7, semilla + 20), tempo, 24, T)
    campana_eco = s.ecos_irregulares(melodia(s.campana_fm, tempo, 24, T, transporte=24) * 0.5)
    # bombo "a través de la pared": muy filtrado
    golpes = np.zeros(s.n_muestras(T))
    for c in range(2, 10):
        for b in (0, 2):
            s.colocar(golpes, s.bombo(0.9 if b == 0 else 0.6), (c * 4 + b) * negra)
    golpes = s.pasa_bajos(golpes, 180, 4)
    voces = s.pasa_bajos(s.balbuceo(T, n_voces=8, semilla=3, densidad=0.7), 1800)
    voces = s.fundido(voces, ent=3, sal=4)

    sala = s.ir_sintetica(t60=4.5, oscuridad=0.6, semilla=1)
    lejos = s.ir_sintetica(t60=6.0, predelay=0.06, oscuridad=0.8, semilla=2)
    pistas = {
        "pad": (s.reverb(pad, sala, 0.35), -25),
        "bajo": (bajo, -27),
        "campana": (s.reverb(s.panear(campana, -0.25), sala, 0.45), -29),
        "piano": (s.reverb(s.panear(piano1 + piano2, 0.15), sala, 0.3), -22),
        "campana_eco": (s.reverb(campana_eco, lejos, 0.6), -36),
        "golpes_pared": (s.reverb(golpes, sala, 0.2), -31),
        "voces": (s.reverb(voces, lejos, 0.65), -31),
    }
    mix, pistas = mezclar(pistas)
    mix = s.saturar(s.cinta(mix, wow=0.0008, semilla=4), 1.2)
    return s.fundido(mix, sal=3), pistas


# =============================================================== ARREGLO 2
def arreglo_2():
    """«Piscina vacía» — 54 BPM. Después del cierre: zumbido de fluorescentes,
    piano solo con el motivo INCOMPLETO (sin la última nota), un silencio
    total intencionado, pad que entra tarde y una risa lejanísima."""
    tempo, compases = 54, 10
    negra = 60 / tempo
    T = compases * 4 * negra + 5
    zumbido = s.zumbido_fluorescente(T, semilla=7)
    # silencio intencionado: el zumbido también se corta durante 2 negras
    i0, i1 = s.n_muestras(14 * negra), s.n_muestras(16.5 * negra)
    rampa = s.n_muestras(0.02)
    zumbido[i0:i1] = 0
    zumbido[i0 - rampa:i0] *= np.linspace(1, 0, rampa)
    zumbido[i1:i1 + s.n_muestras(1.5)] *= np.linspace(0, 1, s.n_muestras(1.5))
    dron = s.subgrave(38, T - 3, ataque=4, release=3)
    incompleto = MOTIVO_B[:-1]  # se queda sin la nota de llegada
    piano = melodia(lambda n, d, semilla: s.piano_sintetizado(n, d, 0.5, semilla, t60=8), tempo, 4, T,
                    notas=incompleto)
    pad = acordes_pad([[50, 58, 62, 65, 69], [50, 57, 64, 69]], tempo, T, compases_por_acorde=2,
                      desde=5, hasta=10, brillo=900, semilla=30, ataque=3, release=4)
    campana = melodia(s.campana_fm, tempo, 22, T, transporte=12, notas=MOTIVO_B[:3])
    risa = s.pasa_bajos(s.balbuceo(4, n_voces=1, semilla=11, densidad=0.2, risas=1.0), 1500)
    risa_sola = np.zeros((s.n_muestras(T), 2))
    s.colocar(risa_sola, s.fundido(risa, ent=0.1, sal=2), 33 * negra)

    enorme = s.ir_sintetica(t60=8.0, predelay=0.08, oscuridad=0.7, semilla=5)
    pistas = {
        "zumbido": (zumbido, -45),
        "dron": (dron, -29),
        "piano": (s.reverb(s.panear(piano, -0.1), enorme, 0.45), -22),
        "pad": (s.reverb(pad, enorme, 0.5), -27),
        "campana": (s.reverb(s.ecos_irregulares(s.panear(campana, 0.4)), enorme, 0.7), -34),
        "risa": (s.reverb(risa_sola, enorme, 0.8), -44),
    }
    mix, pistas = mezclar(pistas)
    mix = s.cinta(mix, wow=0.0012, semilla=8)
    return s.fundido(mix, sal=4), pistas


# =============================================================== ARREGLO 3
def arreglo_3():
    """«Cinta del cumpleaños» — 72 BPM. Un vídeo casero de cumpleaños
    reproducido en un aparato viejo: percusión suave sintetizada, melodía de
    pulso de juguete, pad con chorus, fiesta de fondo, cinta gastada y
    final con la cinta parándose."""
    tempo, compases = 72, 12
    negra = 60 / tempo
    T = compases * 4 * negra + 2
    dm7, g7, bbmaj7, am7 = [50, 57, 60, 65], [55, 59, 62, 65], [58, 62, 65, 69], [57, 60, 64, 67]
    pad = s.chorus(acordes_pad([dm7, g7, bbmaj7, am7], tempo, T, brillo=2400, semilla=40))
    raices = [38, 43, 34, 33]
    bajo = np.zeros(s.n_muestras(T))
    for c in range(2, 11):
        for b in (0, 2.5):
            s.colocar(bajo, s.lead_pulso(raices[c % 4], negra * 1.2, ancho=0.5, vibrato=0, brillo=500),
                      (c * 4 + b) * negra)
    lead = melodia(lambda n, d, semilla: s.lead_pulso(n, d, semilla=semilla), tempo, 8, T)
    lead += melodia(lambda n, d, semilla: s.lead_pulso(n, d, semilla=semilla), tempo, 24, T)
    campana = melodia(s.campana_fm, tempo, 24, T, transporte=12)
    r = s.rng(12)
    bat = np.zeros((s.n_muestras(T), 2))
    for c in range(2, 11):
        for b in range(8):
            beat = c * 4 + b / 2
            if b in (0, 4) or (b == 5 and c % 2):
                s.colocar(bat, s.panear(s.bombo(0.9), 0), beat * negra)
            if b in (2, 6):
                s.colocar(bat, s.panear(s.palmada(0.5, semilla=c * 8 + b), 0.1), beat * negra)
            s.colocar(bat, s.panear(s.charles(r.uniform(0.15, 0.35), semilla=c * 8 + b), 0.35), beat * negra)
    fiesta = s.balbuceo(T, n_voces=12, semilla=21, densidad=1.0, risas=0.25)

    sala = s.ir_sintetica(t60=2.2, oscuridad=0.4, semilla=13)
    pistas = {
        "pad": (s.reverb(pad, sala, 0.3), -26),
        "bajo": (bajo, -27),
        "lead": (s.reverb(s.ecos_irregulares(s.panear(lead, -0.05)), sala, 0.25), -22),
        "campana": (s.reverb(s.panear(campana, 0.3), sala, 0.4), -33),
        "bateria": (s.reverb(bat, sala, 0.12), -27),
        "fiesta": (s.reverb(s.fundido(s.pasa_bajos(fiesta, 2500), ent=2), sala, 0.4), -31),
    }
    mix, pistas = mezclar(pistas)
    mix = s.cinta(mix, wow=0.0025, flutter=0.0006, semilla=14)
    mix = s.pasa_bajos(s.degradar(mix, bits=11, sr_red=20000), 8000)
    mix = s.saturar(mix, 1.6)
    return s.parada_cinta(mix, 1.6), pistas


if __name__ == "__main__":
    for nombre, fn in (("1_fiesta_tras_la_pared", arreglo_1), ("2_piscina_vacia", arreglo_2),
                       ("3_cinta_del_cumpleanos", arreglo_3)):
        mix, pistas = fn()
        mix = s.pasa_altos(mix, 22)
        assert np.all(np.isfinite(mix)), nombre
        print(nombre, f"{len(mix) / s.SR:.1f}s",
              " | ".join(f"{k} {rms_db(p):.0f}dB" for k, p in pistas.items()))
        s.guardar_wav24(os.path.join(AQUI, f"boceto_{nombre}.wav"), mix)
