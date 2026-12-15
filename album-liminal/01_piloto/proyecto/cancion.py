"""PROYECTO EDITABLE — Canción piloto «Cinta del cumpleaños» (v1.0)

Ejecutar:  python3 cancion.py
Genera:    ../midi/*.mid, ../patches/*.json, ../stems/*.flac (24 bits),
           ../mezcla/piloto_cinta_del_cumpleanos_v1.wav (24 bits / 48 kHz),
           ../documentacion/RENDER_v1.json

Todo lo editable está arriba: TEMPO, ESTRUCTURA, ACORDES, MOTIVO, PATCHES,
NIVELES, AUTOMATIZACIÓN y MÁSTER. Todo el audio se sintetiza en motor/sintesis.py;
no se lee ningún archivo de audio.

AUTORÍA (ver ../documentacion/DECLARACION_AUTORIA.md):
- Lugar, emoción, recuerdos sensoriales, elecciones (motivo B, arreglo 3) y
  aprobación de la estructura: el autor.
- Motivo, armonía, arreglo, estructura propuesta, diseño sonoro, código y
  mezcla: el asistente (Claude).
"""
import datetime
import json
import os
import subprocess
import sys

import mido
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "..", "motor"))
import sintesis as s  # noqa: E402

VERSION = "v1.0"
TITULO = "Cinta del cumpleaños"

# ------------------------------------------------------------------ TIEMPO
TEMPO = 72
NEGRA = 60 / TEMPO
COMPAS = 4 * NEGRA
PREROLL = 0.6  # segundos antes del primer tiempo (clic de 'play')

# ------------------------------------------------------------- ESTRUCTURA
# (nombre, compás inicial, nº de compases) — aprobada por el autor el 2026-12-15
SECCIONES = [("intro", 0, 4), ("A1", 4, 8), ("B", 12, 8), ("corte", 20, 4), ("A2", 24, 8), ("final", 32, 4)]
TOTAL_COMPASES = 36

# ---------------------------------------------------------------- ACORDES
DM7, G7, BBMAJ7, AM7 = [50, 57, 60, 65], [55, 59, 62, 65], [58, 62, 65, 69], [57, 60, 64, 67]
C = [55, 60, 64, 67]
CICLO_A = [DM7, G7, BBMAJ7, AM7]
CICLO_B = [BBMAJ7, C, AM7, G7]
ACORDES_CORTE = [DM7, DM7, BBMAJ7, AM7]
RAIZ_DE = {tuple(DM7): 38, tuple(G7): 43, tuple(BBMAJ7): 34, tuple(AM7): 33, tuple(C): 36}  # notas MIDI del bajo


def acorde_del_compas(c):
    for nombre, ini, n in SECCIONES:
        if ini <= c < ini + n:
            k = c - ini
            if nombre == "B":
                return CICLO_B[k % 4]
            if nombre == "corte":
                return ACORDES_CORTE[k]
            return CICLO_A[k % 4]
    return None


def seccion_del_compas(c):
    for nombre, ini, n in SECCIONES:
        if ini <= c < ini + n:
            return nombre
    return None


# ----------------------------------------------------------------- MOTIVO
# Motivo B «Eco que se va»: (nota MIDI | None, duración en negras)
MOTIVO = [(65, .5), (69, .5), (74, 2), (72, 1), (71, 1.5), (69, .5), (None, 1), (67, .5), (69, 3.5)]
FRAGMENTO = MOTIVO[:3]          # respuesta de la sección B
INCOMPLETO = MOTIVO[:-1]        # última aparición: no llega a la nota final

# (pista, tiempo en negras desde el compás 0, notas, transporte)
APARICIONES = [
    ("lead", 16, MOTIVO, 0), ("lead", 32, MOTIVO, 0),                       # A1
    ("campana", 48, MOTIVO, 12), ("lead", 60, FRAGMENTO, 0),                # B
    ("campana", 64, MOTIVO, 12), ("lead", 76, FRAGMENTO, 0),
    ("lead", 96, MOTIVO, 0), ("campana", 96, MOTIVO, 12),                   # A2
    ("lead", 112, INCOMPLETO, 0), ("campana", 112, INCOMPLETO, 12),
]

# ---------------------------------------------------------------- PATCHES
# Cada patch parte de "init" (oscilador desnudo); estos son todos sus parámetros.
PATCHES = {
    "lead": {"motor": "lead_pulso", "osciladores": "pulso", "ancho": 0.35, "vibrato": 0.006,
             "vibrato_hz": 5.2, "filtro": "pasa-bajos Butterworth 2º orden", "brillo": 2200,
             "env_adsr": [0.015, 0.2, 0.6, 0.4]},
    "campana": {"motor": "campana_fm", "osciladores": "seno (FM 2 pares)", "ratio": 3.5, "indice": 3.5,
                "t60": 3.5, "par2_ratio": 1.41, "duracion_minima_s": 3.5},
    "pad": {"motor": "pad_degradado + chorus", "osciladores": "3 sierras desafinadas + pulso subarmónico",
            "brillo": 2400, "detune_cents": 9, "wow": 0.004, "ataque": 1.2, "release": 2.0,
            "chorus": {"prof": 0.003, "vel": 0.4}},
    "bajo": {"motor": "lead_pulso", "osciladores": "pulso", "ancho": 0.5, "vibrato": 0, "brillo": 500,
             "duracion_negras": 1.2, "ritmo_negras": [0, 2.5]},
    "bateria": {"bombo": {"f0": 110, "f1": 42, "dur": 0.6, "metodo": "seno con barrido de tono + clic de ruido"},
                "palmada": {"metodo": "3 ráfagas de ruido + cola, pasa-banda 800–3500 Hz"},
                "charles": {"dur": 0.08, "dur_abierto": 0.3, "metodo": "ruido pasa-altos 7 kHz"}},
    "fiesta": {"motor": "balbuceo", "metodo": "fuente glotal (sierra) + 3 resonadores de formantes",
               "n_voces": 12, "densidad": 1.0, "risas": 0.25, "semilla": 21, "pasa_bajos": 2500},
    "cinta": {"motor": "clic_play + siseo_cinta", "metodo": "ráfagas de ruido + golpe sintetizado; ruido pasa-banda"},
    "sala": {"motor": "ir_sintetica", "t60": 2.2, "oscuridad": 0.4, "semilla": 13,
             "metodo": "respuesta de impulso generada con ruido que decae (no grabada)"},
}

# ------------------------------------------------------ NIVELES (dB RMS)
NIVELES = {"pad": -26, "bajo": -27, "lead": -22, "campana": -30, "bateria": -27, "fiesta": -31, "cinta": -46}
ENVIO_SALA = {"pad": 0.3, "lead": 0.25, "campana": 0.4, "bateria": 0.12, "fiesta": 0.4}

# ------------------------------------------- AUTOMATIZACIÓN (compás, valor)
AUTO_FIESTA = [(0, 0.0), (1.5, 0.8), (4, 0.7), (20, 0.7), (20.5, 1.0), (23.5, 1.0), (24, 0.75), (32, 0.75), (33, 1.0)]
# velocidad de la cinta: caída en el corte (compases 21–23) — cambia tono y tiempo
AUTO_VELOCIDAD = [(0, 1.0), (21, 1.0), (22, 0.93), (23.2, 1.0)]
FALLO_CINTA = (22 * 4 + 2, 0.6)  # (negra de inicio, duración en s): silencio total
PARADA_FINAL_S = 1.6

# ------------------------------------------------------------------ MÁSTER
MASTER = {"degradar_bits": 11, "degradar_sr": 20000, "pasa_bajos": 8000, "saturacion": 1.6,
          "wow": 0.0025, "flutter": 0.0006, "pico_dbfs": -1.0}


# ===================================================================== RENDER
def seg(beat):
    return PREROLL + beat * NEGRA


def automatizacion(puntos, n):
    t = np.arange(n) / s.SR
    xs = [seg(c * 4) for c, _ in puntos]
    return np.interp(t, xs, [v for _, v in puntos])


def instrumento(pista, nota, dur, semilla):
    p = PATCHES[pista]
    if pista == "lead":
        return s.lead_pulso(nota, dur, p["ancho"], p["vibrato"], p["brillo"], semilla)
    if pista == "campana":
        return s.campana_fm(nota, max(dur, p["duracion_minima_s"]), p["ratio"], p["indice"], p["t60"])
    raise ValueError(pista)


def construir(T):
    n = s.n_muestras(T)
    pistas = {k: np.zeros((n, 2)) for k in NIVELES}
    eventos_midi = {k: [] for k in ("lead", "campana", "pad", "bajo", "bateria")}

    # melodías
    for k, (pista, beat, notas, tr) in enumerate(APARICIONES):
        b = beat
        for j, (nota, dur) in enumerate(notas):
            if nota is not None:
                v = instrumento(pista, nota + tr, dur * NEGRA, semilla=k * 100 + j)
                pan = -0.05 if pista == "lead" else 0.3
                s.colocar(pistas[pista], s.panear(v, pan), seg(b))
                eventos_midi[pista].append((b, dur, nota + tr, 80))
            b += dur

    # pad, bajo y batería por compás
    pp, pb = PATCHES["pad"], PATCHES["bajo"]
    rnd = s.rng(12)
    for c in range(TOTAL_COMPASES):
        acorde = acorde_del_compas(c)
        sec = seccion_del_compas(c)
        v = s.pad_degradado(acorde, COMPAS + 0.6, semilla=40 + c, brillo=pp["brillo"],
                            detune_cents=pp["detune_cents"], wow=pp["wow"], ataque=pp["ataque"],
                            release=pp["release"])
        s.colocar(pistas["pad"], v, seg(c * 4))
        for nota in acorde:
            eventos_midi["pad"].append((c * 4, 4, nota, 60))
        if sec in ("A1", "B", "A2"):
            raiz = RAIZ_DE[tuple(acorde)]
            for b in pb["ritmo_negras"]:
                v = s.lead_pulso(raiz, pb["duracion_negras"] * NEGRA, pb["ancho"], pb["vibrato"], pb["brillo"])
                s.colocar(pistas["bajo"], s.a_estereo(v), seg(c * 4 + b))
                eventos_midi["bajo"].append((c * 4 + b, pb["duracion_negras"], raiz, 90))
            ultimo = (c - [i for _, i, _ in SECCIONES if i <= c][-1]) == 7
            for b in range(8):
                beat = c * 4 + b / 2
                if b in (0, 4) or (b == 5 and c % 2):
                    s.colocar(pistas["bateria"], s.panear(s.bombo(0.9), 0), seg(beat))
                    eventos_midi["bateria"].append((beat, 0.25, 36, 100))
                if b in (2, 6):
                    s.colocar(pistas["bateria"], s.panear(s.palmada(0.5, semilla=c * 8 + b), 0.1), seg(beat))
                    eventos_midi["bateria"].append((beat, 0.25, 39, 70))
                abierto = ultimo and b == 7
                vel = rnd.uniform(0.15, 0.35)
                h = s.charles(vel * (1.5 if abierto else 1), dur=0.3 if abierto else 0.08, semilla=c * 8 + b)
                s.colocar(pistas["bateria"], s.panear(h, 0.35), seg(beat))
                eventos_midi["bateria"].append((beat, 0.25, 46 if abierto else 42, int(vel * 250)))
    pistas["pad"] = s.chorus(pistas["pad"], pp["chorus"]["prof"], pp["chorus"]["vel"])

    # voces de la fiesta (sintetizadas) con automatización de nivel
    pf = PATCHES["fiesta"]
    fiesta = s.pasa_bajos(s.balbuceo(T, pf["n_voces"], pf["semilla"], pf["densidad"], pf["risas"]), pf["pasa_bajos"])
    pistas["fiesta"] = fiesta[:n] * automatizacion(AUTO_FIESTA, n)[:, None]

    # cinta: clic de play + siseo
    cinta = s.siseo_cinta(T, semilla=31) * 0.2
    s.colocar(cinta, s.a_estereo(s.clic_play(5)) * 6, 0.0)
    pistas["cinta"] = cinta
    return pistas, eventos_midi


def procesar(pistas, T):
    """FX de pista + niveles + cadena de cinta (lineal, idéntica para todas las pistas,
    para que los stems queden alineados con la mezcla)."""
    n = s.n_muestras(T)
    sala = s.ir_sintetica(t60=PATCHES["sala"]["t60"], oscuridad=PATCHES["sala"]["oscuridad"],
                          semilla=PATCHES["sala"]["semilla"])
    # velocidad de lectura: caída en el corte + parada final
    vel = automatizacion(AUTO_VELOCIDAD, n)
    m = s.n_muestras(PARADA_FINAL_S)
    vel[-m:] *= np.linspace(1, 0, m) ** 1.6
    # fallo de cinta (silencio total) en la línea de tiempo original
    ganancia = np.ones(n)
    i0 = s.n_muestras(seg(FALLO_CINTA[0]))
    i1 = i0 + s.n_muestras(FALLO_CINTA[1])
    r = s.n_muestras(0.01)
    ganancia[i0:i1] = 0
    ganancia[i0 - r:i0] = np.linspace(1, 0, r)
    ganancia[i1:i1 + r] = np.linspace(0, 1, r)

    stems = {}
    for k, x in pistas.items():
        x = s.a_estereo(x)
        if k == "lead":
            x = s.ecos_irregulares(x)[:n]
        if k in ENVIO_SALA:
            x = s.reverb(x, sala, ENVIO_SALA[k])[:n]
        x = s.pasa_altos(x, 22)
        x = x * 10 ** ((NIVELES[k] - rms_db(x)) / 20)
        x = s.cinta(x, wow=MASTER["wow"], flutter=MASTER["flutter"], semilla=14)
        x = x * ganancia[:, None]
        x = s.velocidad_variable(x, vel)
        stems[k] = s.pasa_bajos(x, MASTER["pasa_bajos"])
    return stems


def master(suma):
    y = s.degradar(suma, MASTER["degradar_bits"], MASTER["degradar_sr"])
    y = s.saturar(y, MASTER["saturacion"])
    return s.pasa_altos(y, 22)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12)


# ===================================================================== MIDI
def escribir_midi(eventos):
    carpeta = os.path.join(RAIZ, "midi")
    os.makedirs(carpeta, exist_ok=True)
    tpb = 480
    canal = {"lead": 0, "campana": 1, "pad": 2, "bajo": 3, "bateria": 9}

    def pista_midi(nombre, evs):
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage("track_name", name=nombre))
        msgs = []
        for b, d, nota, v in evs:
            msgs.append((int(b * tpb), 1, mido.Message("note_on", note=nota, velocity=min(v, 127), channel=canal[nombre])))
            msgs.append((int((b + d) * tpb), 0, mido.Message("note_off", note=nota, velocity=0, channel=canal[nombre])))
        msgs.sort(key=lambda m: (m[0], m[1]))
        ahora = 0
        for t, _, msg in msgs:
            tr.append(msg.copy(time=t - ahora))
            ahora = t
        return tr

    completo = mido.MidiFile(type=1, ticks_per_beat=tpb)
    cab = mido.MidiTrack()
    cab.append(mido.MetaMessage("track_name", name=TITULO))
    cab.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(TEMPO)))
    cab.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    previo = 0
    for nombre, ini, _ in SECCIONES:
        t = ini * 4 * tpb
        cab.append(mido.MetaMessage("marker", text=nombre, time=t - previo))
        previo = t
    completo.tracks.append(cab)
    for nombre, evs in eventos.items():
        completo.tracks.append(pista_midi(nombre, evs))
        solo = mido.MidiFile(type=1, ticks_per_beat=tpb)
        c2 = mido.MidiTrack()
        c2.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(TEMPO)))
        solo.tracks.append(c2)
        solo.tracks.append(pista_midi(nombre, evs))
        solo.save(os.path.join(carpeta, f"{nombre}.mid"))
    completo.save(os.path.join(carpeta, "cinta_del_cumpleanos_completo.mid"))


def guardar_flac24(ruta, x):
    crudo = ruta + ".f32"
    np.asarray(x, dtype=np.float32).tofile(crudo)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(s.SR), "-ac", "2",
                    "-i", crudo, "-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24", ruta],
                   check=True)
    os.remove(crudo)


# ===================================================================== MAIN
if __name__ == "__main__":
    T = PREROLL + TOTAL_COMPASES * COMPAS + 1.0
    pistas, eventos = construir(T)
    stems = procesar(pistas, T)
    suma = sum(stems.values())
    mezcla = master(suma)

    # recorta tras la parada de cinta y normaliza a -1 dBFS; misma ganancia para los stems
    fin = s.n_muestras(T)
    g = 10 ** (MASTER["pico_dbfs"] / 20) / np.max(np.abs(mezcla[:fin]))
    mezcla = mezcla[:fin] * g

    for d in ("stems", "mezcla", "patches", "documentacion"):
        os.makedirs(os.path.join(RAIZ, d), exist_ok=True)
    nombre_mix = f"piloto_cinta_del_cumpleanos_{VERSION}.wav"
    s.guardar_wav24(os.path.join(RAIZ, "mezcla", nombre_mix), mezcla, normalizar=False)
    for k, x in stems.items():
        assert np.max(np.abs(x * g)) < 1.0, k
        guardar_flac24(os.path.join(RAIZ, "stems", f"{k}.flac"), x[:fin] * g)
    for k, p in PATCHES.items():
        with open(os.path.join(RAIZ, "patches", f"{k}.json"), "w") as f:
            json.dump({"patch": k, "parte_de": "init (oscilador sin procesar)", "sin_samples": True, **p},
                      f, ensure_ascii=False, indent=2)
    escribir_midi(eventos)

    info = {
        "titulo": TITULO, "version": VERSION, "fecha_render": datetime.date.today().isoformat(),
        "duracion_s": round(len(mezcla) / s.SR, 2), "frecuencia_muestreo": s.SR, "bits": 24,
        "tempo": TEMPO, "secciones": SECCIONES, "niveles_rms_objetivo_db": NIVELES,
        "master": MASTER, "ganancia_normalizacion": float(g),
        "nota": "mezcla = máster(suma de stems). El máster (reducción de bits + saturación) es no lineal, "
                "por lo que la suma de stems no es idéntica bit a bit a la mezcla.",
    }
    with open(os.path.join(RAIZ, "documentacion", f"RENDER_{VERSION}.json"), "w") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: info[k] for k in ("duracion_s", "ganancia_normalizacion")}))
    for k, x in stems.items():
        print(f"{k:8s} {rms_db(x * g):6.1f} dB RMS")
