"""Tres motivos candidatos para la canción 2 (tren por las nubes, Frutiger Aero).
AUTORÍA: compuestos por el asistente (Claude) el 2026-12-15 a petición expresa del autor («compón tú»).
Formato: (nota MIDI | None = silencio, duración en negras)."""
import os
import sys

import mido
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "motor"))
from sintesis import SR, midi_hz, osc, env_adsr, delay_retro, guardar_wav24  # noqa: E402

T3 = 1 / 3
MOTIVOS = {
    # Mi mayor, 4/4, 88 BPM. Salto amplio hacia arriba y bajada que se queda en la séptima mayor (Re#).
    "A_anden_de_nubes": dict(
        tempo=88, compas=(4, 4), tonica=52,
        notas=[(71, 1), (76, 1), (78, 1), (83, 3), (81, .5), (80, .5), (78, 1), (75, 4), (None, 2)]),
    # La lidio (Re#), 5/4, 92 BPM. El compás de 5 hace que el ciclo nunca cuadre del todo: extraño pero fluido.
    "B_via_en_cinco": dict(
        tempo=92, compas=(5, 4), tonica=45,
        notas=[(69, .5), (73, .5), (76, 1), (75, .5), (76, .5), (71, 2), (68, 1), (66, 1), (64, 3), (None, 2)]),
    # Fa# mayor pentatónico, 84 BPM, ritmo largo-corto en tresillo: el vaivén del vagón.
    "C_vaiven": dict(
        tempo=84, compas=(4, 4), tonica=54,
        notas=[(73, 2 * T3), (75, T3), (78, 2), (75, 2 * T3), (73, T3), (70, 2), (68, 2 * T3), (70, T3),
               (73, 4), (None, 2)]),
}

# Segunda tanda (2026-12-15), tras pedir el autor «algunas más liminales»:
# más lentas, con más silencio, sin resolver y con ambigüedad tonal.
MOTIVOS_2 = {
    # Sin tercera (solo cuartas y quintas): no se sabe si es mayor o menor. 60 BPM, mucho silencio.
    "D_anden_vacio": dict(
        tempo=60, compas=(4, 4), tonica=40,
        notas=[(71, 2), (76, 1), (69, 3), (None, 2), (71, .5), (66, 4.5), (None, 2)]),
    # La frase se repite y a la segunda una nota se oscurece (Sol mayor -> Sol menor): una nube tapa el sol.
    "E_nube_que_tapa_el_sol": dict(
        tempo=66, compas=(4, 4), tonica=43,
        notas=[(67, 1), (74, 1), (76, 2), (74, 1), (71, 3), (None, 1),
               (67, 1), (74, 1), (75, 2), (74, 1), (70, 4), (None, 2)]),
    # Escala de tonos enteros: sin centro tonal, flota. Un silencio largo parte la frase en dos.
    "F_senal_lejana": dict(
        tempo=70, compas=(4, 4), tonica=48,
        notas=[(78, 1.5), (76, .5), (80, 3), (None, 3), (74, .5), (76, .5), (72, 4), (None, 2)]),
}


def escribir_midi(nombre, m):
    mid = mido.MidiFile(ticks_per_beat=480)
    pista = mido.MidiTrack()
    mid.tracks.append(pista)
    pista.append(mido.MetaMessage("track_name", name=nombre))
    pista.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(m["tempo"])))
    num, den = m["compas"]
    pista.append(mido.MetaMessage("time_signature", numerator=num, denominator=den))
    espera = 0
    for nota, dur in m["notas"]:
        ticks = int(round(dur * 480))
        if nota is None:
            espera += ticks
            continue
        pista.append(mido.Message("note_on", note=nota, velocity=80, time=espera))
        pista.append(mido.Message("note_off", note=nota, velocity=0, time=ticks))
        espera = 0
    mid.save(os.path.join(AQUI, nombre + ".mid"))


def escucha_previa(m):
    """Timbre neutro solo para escuchar: seno+triángulo, pedal de tónica, eco simple."""
    negra = 60 / m["tempo"]
    total = sum(d for _, d in m["notas"]) * negra
    out = np.zeros(int((total + 1) * SR))
    pos = 0.0
    for nota, dur in m["notas"]:
        if nota is not None:
            t = np.arange(int(dur * negra * SR) + int(0.8 * SR)) / SR
            f = midi_hz(nota)
            v = 0.7 * osc("seno", f, t) + 0.3 * osc("triangulo", f, t) + 0.08 * osc("seno", 2 * f, t)
            i = int(pos * SR)
            out[i:i + len(t)] += (v * env_adsr(len(t), 0.01, 0.4, 0.35, 0.8))[:len(out) - i]
        pos += dur * negra
    t = np.arange(len(out)) / SR
    pedal = 0.12 * osc("seno", midi_hz(m["tonica"]), t) * env_adsr(len(t), 1.5, 0, 1, 1.5)
    return delay_retro(out + pedal, negra * 0.75, 0.35, 0.3)


if __name__ == "__main__":
    lote = MOTIVOS_2 if "--tanda2" in sys.argv else MOTIVOS
    for nombre, m in lote.items():
        escribir_midi(nombre, m)
        guardar_wav24(os.path.join(AQUI, nombre + "_escucha.wav"), escucha_previa(m))
        print("ok", nombre)
