"""Tres motivos candidatos para la piloto.
AUTORÍA: compuestos por el asistente (Claude) el 2026-12-15 a petición expresa del autor.
Formato: (nota MIDI o None = silencio, duración en negras)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "motor"))
import numpy as np, mido
from sintesis import SR, midi_hz, osc, env_adsr, delay_retro, guardar_wav24

A4, B4, C5, D5, E5, G4 = 69, 71, 72, 74, 76, 67
MOTIVOS = {
    "A_carrusel_lidio": dict(
        tempo=76, compas=(3, 4), tonica=53,  # Fa lidio, pedal Fa3
        notas=[(A4,1),(C5,1),(E5,1),(D5,1),(B4,1),(G4,1),(A4,3),(None,2)]),
    "B_eco_que_se_va": dict(
        tempo=66, compas=(4, 4), tonica=50,  # Re dórico, pedal Re3
        notas=[(65,.5),(69,.5),(74,2),(72,1),(71,1.5),(69,.5),(None,1),(67,.5),(69,3.5),(None,2)]),
    "C_vela_soplada": dict(
        tempo=104, compas=(6, 8), tonica=51,  # Mi bemol mixolidio, pedal Mib3
        notas=[(70,.5),(75,1),(77,.5),(73,1.5),(72,.5),(70,.5),(72,.5),(68,4.5),(None,2)]),
}

def escribir_midi(nombre, m, carpeta):
    mid = mido.MidiFile(ticks_per_beat=480)
    pista = mido.MidiTrack(); mid.tracks.append(pista)
    pista.append(mido.MetaMessage("track_name", name=nombre))
    pista.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(m["tempo"])))
    num, den = m["compas"]
    pista.append(mido.MetaMessage("time_signature", numerator=num, denominator=den))
    espera = 0
    for nota, dur in m["notas"]:
        ticks = int(dur * 480)
        if nota is None:
            espera += ticks; continue
        pista.append(mido.Message("note_on", note=nota, velocity=80, time=espera))
        pista.append(mido.Message("note_off", note=nota, velocity=0, time=ticks))
        espera = 0
    mid.save(os.path.join(carpeta, nombre + ".mid"))

def escucha_previa(m):
    """Timbre neutro solo para escuchar el motivo: seno+triángulo suave,
    pedal de seno en la tónica para que se perciba el modo, y un eco sencillo."""
    negra = 60 / m["tempo"]
    total = sum(d for _, d in m["notas"]) * negra
    out = np.zeros(int((total + 1) * SR))
    pos = 0.0
    for nota, dur in m["notas"]:
        n = int(dur * negra * SR)
        if nota is not None:
            t = np.arange(n + int(0.8 * SR)) / SR
            f = midi_hz(nota)
            v = 0.7 * osc("seno", f, t) + 0.3 * osc("triangulo", f, t) + 0.08 * osc("seno", 2 * f, t)
            e = env_adsr(len(t), 0.01, 0.4, 0.35, 0.8)
            i = int(pos * SR)
            out[i:i + len(t)] += (v * e)[:len(out) - i]
        pos += dur * negra
    t = np.arange(len(out)) / SR
    pedal = 0.12 * osc("seno", midi_hz(m["tonica"]), t) * env_adsr(len(t), 1.5, 0, 1, 1.5)
    return delay_retro(out + pedal, negra * 0.75, 0.35, 0.3)

if __name__ == "__main__":
    aqui = os.path.dirname(os.path.abspath(__file__))
    for nombre, m in MOTIVOS.items():
        escribir_midi(nombre, m, aqui)
        guardar_wav24(os.path.join(aqui, nombre + "_escucha.wav"), escucha_previa(m))
        print("ok", nombre)
