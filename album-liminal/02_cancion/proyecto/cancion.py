"""PROYECTO EDITABLE — Canción 2 «Ventanilla en cinco» (título provisional) v1.0

Ejecutar:  python3 cancion.py
Genera:    ../midi/*.mid, ../patches/*.json, ../stems/*.flac (24 bits),
           ../mezcla/cancion2_ventanilla_en_cinco_v1.0.wav (24 bits / 48 kHz),
           ../documentacion/RENDER_v1.0.json

Todo lo editable está arriba (tempo, estructura, acordes, motivo, patches, niveles,
automatización). Todo el audio se sintetiza en motor/sintesis.py; no se lee ningún
archivo de audio. Estética Frutiger Aero: limpia, sin degradación de cinta.

AUTORÍA (ver ../documentacion/DECLARACION_AUTORIA.md):
- Estética, lugar, imagen/emoción, elecciones (motivo D, arreglo 3) y aprobación
  de la estructura: el autor.
- Motivo, armonía, arreglo, estructura propuesta, diseño sonoro, código y mezcla:
  el asistente (Claude).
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
from arreglo import rms_db  # noqa: E402

VERSION = "v1.0"
TITULO = "Ventanilla en cinco"

# ------------------------------------------------------------------ TIEMPO
TEMPO = 66
NEGRA = 60 / TEMPO
COMPAS = 4 * NEGRA
PREROLL = 0.2
COLA = 7.0  # segundos de cola de reverberación tras el último compás

# ------------------------------------------------------------- ESTRUCTURA
# (nombre, compás inicial, nº de compases) — aprobada por el autor el 2026-12-15
SECCIONES = [("intro", 0, 4), ("A1", 4, 8), ("B", 12, 8), ("pausa", 20, 2), ("A2", 22, 8), ("final", 30, 4)]
TOTAL_COMPASES = 34
NUBE = (18, 20)  # compases en los que el tren atraviesa la nube (filtro sobre todo)

# ---------------------------------------------------------------- ACORDES
EMAJ7, FMAJ7 = (52, 56, 59, 63), (53, 57, 60, 64)
AMAJ9, GSM7, FSM9, BSUS4 = (57, 61, 64, 68, 71), (56, 59, 63, 66), (54, 57, 61, 64, 68), (59, 64, 66, 71)
RAIZ_DE = {EMAJ7: 40, FMAJ7: 41, AMAJ9: 45, GSM7: 44, FSM9: 42, BSUS4: 35}


def acorde_del_compas(c):
    sec, ini = seccion_del_compas(c)
    k = c - ini
    if sec in ("intro", "A1", "A2"):
        return (EMAJ7, FMAJ7)[(k // 2) % 2]
    if sec == "B":
        return (AMAJ9, GSM7, FSM9, BSUS4)[k // 2]
    if sec == "final":
        return FMAJ7
    return None  # pausa: sin pad


def seccion_del_compas(c):
    for nombre, ini, n in SECCIONES:
        if ini <= c < ini + n:
            return nombre, ini
    return None, None


# ----------------------------------------------------------------- MOTIVO
# Motivo D «Andén vacío»: (nota MIDI | None, duración en negras)
MOTIVO = [(71, 2), (76, 1), (69, 3), (None, 2), (71, .5), (66, 4.5), (None, 2)]
AUMENTADO = [(n, d * 2) for n, d in MOTIVO]   # sección B: al doble de lento
FRAGMENTO = MOTIVO[:3]
TRITONO = 18  # eco fantasma: una octava + tritono por encima

# (pista, negra de inicio, notas, transporte)
APARICIONES = [
    ("vidrio", 16, MOTIVO, 12), ("vidrio", 32, MOTIVO, 12), ("voz", 32, MOTIVO, 0),          # A1
    ("fantasma", 17, MOTIVO, TRITONO), ("fantasma", 33, MOTIVO, TRITONO),
    ("voz", 48, AUMENTADO, 0),                                                              # B
    ("fantasma", 80, FRAGMENTO, TRITONO),                                                   # pausa
    ("vidrio", 88, MOTIVO, 12), ("voz", 88, MOTIVO, 0), ("fantasma", 89, MOTIVO, TRITONO),  # A2
    ("vidrio", 104, MOTIVO, 12), ("voz", 104, MOTIVO, 0), ("fantasma", 105, MOTIVO, TRITONO),
    ("vidrio", 120, FRAGMENTO, 12),                                                         # final
]

# ---------------------------------------------------------------- PATCHES
PATCHES = {
    "vidrio": {"motor": "campana_fm", "osciladores": "seno (FM 2 pares)", "ratio": 4.0, "indice": 2.0,
               "t60": 2.8, "par2_ratio": 1.41, "duracion_minima_s": 3.0},
    "voz": {"motor": "lead_pulso", "osciladores": "pulso", "ancho": 0.5, "vibrato": 0.004, "brillo": 1300},
    "fantasma": {"motor": "campana_fm", "ratio": 4.0, "indice": 2.0, "t60": 2.8, "transporte": TRITONO,
                 "retraso_negras": 1},
    "pad": {"motor": "pad_degradado ×2 (base + capa una octava arriba) + chorus",
            "osciladores": "3 sierras desafinadas + pulso subarmónico por nota",
            "base": {"brillo": 4500, "detune_cents": 7, "wow": 0.0008, "ataque": 1.2, "release": 2.0},
            "capa_alta": {"brillo": 6500, "detune_cents": 5, "wow": 0.0005, "ataque": 3.0, "release": 3.0,
                          "nivel": 0.35},
            "chorus": {"prof": 0.002, "vel": 0.25}},
    "bajo": {"motor": "subgrave", "osciladores": "seno + 2º armónico", "ataque": 0.4},
    "tren": {"motor": "golpe_rail", "metodo": "impulso de ruido -> 3 resonadores metálicos (1150, 2870, 4630 Hz) "
             "+ golpe grave con barrido + ruido corto; pasa-bajos 3,5 kHz",
             "patron_negras": [0, 0.25, 2.5, 2.75], "ciclo_negras": 5, "humanizacion_s": 0.006},
    "rumor": {"motor": "rumor_tren", "metodo": "ruido pasa-bajos 180 Hz con ondulación + zumbido 61/122 Hz"},
    "burbujas": {"motor": "burbujas", "metodo": "senos con barrido ascendente y caída rápida, tiempos aleatorios",
                 "densidad": 1.4, "semilla": 25},
    "viento": {"motor": "viento", "metodo": "ruido en 7 bandas con ganancias onduladas y desfasadas",
               "semilla": 26},
    "sala": {"motor": "ir_sintetica", "t60": 5.5, "oscuridad": 0.35, "semilla": 24,
             "metodo": "respuesta de impulso generada con ruido que decae (no grabada)"},
}

# ------------------------------------------------------ NIVELES (dB RMS)
NIVELES = {"pad": -25, "bajo": -29, "vidrio": -25, "voz": -28, "fantasma": -40, "tren": -30,
           "rumor": -36, "burbujas": -38, "viento": -35}
ENVIO_SALA = {"pad": 0.35, "vidrio": 0.45, "voz": 0.4, "fantasma": 0.8, "tren": 0.3, "burbujas": 0.5}
PAN = {"vidrio": -0.2, "voz": 0.15, "fantasma": 0.7, "tren": -0.1}

# ------------------------------------------- AUTOMATIZACIÓN (compás, valor)
AUTO = {
    "tren": [(0, 0), (3, 1), (19.9, 1), (20, 0), (22, 0), (22.05, 1), (34, 1)],
    "rumor": [(0, 0), (2, 1), (19.8, 1), (20, 0), (21.8, 0), (22, 1), (31, 1), (34, 0)],
    "viento": [(0, 0), (1, 1), (19.5, 1), (20, 1.8), (21.8, 1.8), (22, 1), (32, 1.3), (35, 1)],
    "fantasma": [(0, 0.6), (19.9, 0.6), (20, 1.5), (22, 1.0), (34, 1.0)],
    "burbujas": [(0, 0), (2, 0.6), (22, 0.6), (22.5, 1.2), (30, 1.2), (34, 0.4)],
}
# final: el tren se aleja -> el ciclo del traqueteo se alarga
CICLO_TREN = [(0, 5), (30, 5), (32, 8), (34, 14)]
TREN_PASA_BAJOS_FINAL = [(0, 3500), (30, 3500), (34, 700)]
# la nube: frecuencia de corte del filtro sobre todas las pistas
AUTO_NUBE = [(0, 18000), (NUBE[0], 18000), (NUBE[0] + 0.6, 400), (NUBE[1] - 0.4, 400), (NUBE[1], 18000), (99, 18000)]

MASTER = {"saturacion": 1.1, "pico_dbfs": -1.0, "fundido_salida_s": 4.0}


# ===================================================================== RENDER
def seg(beat):
    return PREROLL + beat * NEGRA


def curva(puntos, n):
    t = np.arange(n) / s.SR
    return np.interp(t, [seg(c * 4) for c, _ in puntos], [v for _, v in puntos])


def instrumento(pista, nota, dur, semilla):
    if pista in ("vidrio", "fantasma"):
        p = PATCHES["vidrio"]
        return s.campana_fm(nota, max(dur, p["duracion_minima_s"]), p["ratio"], p["indice"], p["t60"])
    p = PATCHES["voz"]
    return s.lead_pulso(nota, dur, p["ancho"], p["vibrato"], p["brillo"], semilla)


def construir(T):
    n = s.n_muestras(T)
    pistas = {k: np.zeros((n, 2)) for k in NIVELES}
    midi = {k: [] for k in ("vidrio", "voz", "fantasma", "pad", "bajo", "tren")}

    for k, (pista, beat, notas, tr) in enumerate(APARICIONES):
        b = beat
        for j, (nota, dur) in enumerate(notas):
            if nota is not None:
                v = instrumento(pista, nota + tr, dur * NEGRA, k * 100 + j)
                s.colocar(pistas[pista], s.panear(v, PAN[pista]), seg(b))
                midi[pista].append((b, dur, nota + tr, 80))
            b += dur

    pp = PATCHES["pad"]
    for c in range(TOTAL_COMPASES):
        sec, ini = seccion_del_compas(c)
        acorde = acorde_del_compas(c)
        if acorde is None:
            continue
        cambia = c == 0 or acorde_del_compas(c - 1) != acorde
        if not cambia:
            continue
        # duración: hasta que cambie el acorde
        fin = c + 1
        while fin < TOTAL_COMPASES and acorde_del_compas(fin) == acorde:
            fin += 1
        dur = (fin - c) * COMPAS
        base = s.pad_degradado(list(acorde), dur + 0.6, semilla=100 + c, **pp["base"])
        alto = s.pad_degradado([x + 12 for x in acorde], dur + 0.6, semilla=200 + c, **{
            k: v for k, v in pp["capa_alta"].items() if k != "nivel"})
        s.colocar(pistas["pad"], base, seg(c * 4))
        s.colocar(pistas["pad"], pp["capa_alta"]["nivel"] * alto, seg(c * 4))
        s.colocar(pistas["bajo"], s.a_estereo(s.subgrave(RAIZ_DE[acorde], dur - 0.2, PATCHES["bajo"]["ataque"])),
                  seg(c * 4))
        for x in acorde:
            midi["pad"].append((c * 4, (fin - c) * 4, x, 60))
        midi["bajo"].append((c * 4, (fin - c) * 4, RAIZ_DE[acorde], 90))
    pistas["pad"] = s.chorus(pistas["pad"], pp["chorus"]["prof"], pp["chorus"]["vel"])

    # traqueteo en ciclos de 5 negras (el final se va espaciando)
    pt = PATCHES["tren"]
    r = s.rng(23)
    tren = np.zeros(n)
    b, k = 0.0, 0
    while b < TOTAL_COMPASES * 4:
        ciclo = float(np.interp(b / 4, [c for c, _ in CICLO_TREN], [v for _, v in CICLO_TREN]))
        for p in pt["patron_negras"]:
            pos = b + p * ciclo / 5
            if pos >= TOTAL_COMPASES * 4:
                break
            s.colocar(tren, s.golpe_rail(r.uniform(0.6, 1.0), semilla=k), max(seg(pos) + r.normal(0, pt["humanizacion_s"]), 0))
            midi["tren"].append((pos, 0.25, 37, 90))
            k += 1
        b += ciclo
    fc = curva(TREN_PASA_BAJOS_FINAL, n)
    pistas["tren"] = s.panear(s.pasa_bajos_variable(tren, fc)[:, 0], PAN["tren"])

    pistas["rumor"] = s.rumor_tren(T, 5)
    pistas["burbujas"] = s.burbujas(T, PATCHES["burbujas"]["densidad"], PATCHES["burbujas"]["semilla"])
    pistas["viento"] = s.viento(T, PATCHES["viento"]["semilla"])
    for k, pts in AUTO.items():
        pistas[k] = s.a_estereo(pistas[k]) * curva(pts, n)[:, None]
    return pistas, midi


def procesar(pistas, T):
    n = s.n_muestras(T)
    ps = PATCHES["sala"]
    sala = s.ir_sintetica(t60=ps["t60"], oscuridad=ps["oscuridad"], semilla=ps["semilla"])
    nube = 2 ** curva([(c, np.log2(v)) for c, v in AUTO_NUBE], n)  # interpolación logarítmica (perceptual)
    stems = {}
    for k, x in pistas.items():
        x = s.a_estereo(x)
        if k in ENVIO_SALA:
            x = s.reverb(x, sala, ENVIO_SALA[k])[:n]
        x = s.pasa_altos(x, 22)
        x = x * 10 ** ((NIVELES[k] - rms_db(x)) / 20)
        stems[k] = s.pasa_bajos_variable(x, nube)  # filtro lineal: igual por pista que sobre la suma
    return stems


def escribir_midi(eventos):
    carpeta = os.path.join(RAIZ, "midi")
    os.makedirs(carpeta, exist_ok=True)
    tpb = 480
    canal = {"vidrio": 0, "voz": 1, "fantasma": 2, "pad": 3, "bajo": 4, "tren": 9}

    def pista_midi(nombre, evs):
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage("track_name", name=nombre))
        msgs = []
        for b, d, nota, v in evs:
            msgs.append((int(round(b * tpb)), 1, mido.Message("note_on", note=nota, velocity=v, channel=canal[nombre])))
            msgs.append((int(round((b + d) * tpb)), 0, mido.Message("note_off", note=nota, velocity=0, channel=canal[nombre])))
        msgs.sort(key=lambda m: (m[0], m[1]))
        ahora = 0
        for t, _, msg in msgs:
            tr.append(msg.copy(time=t - ahora))
            ahora = t
        return tr

    def cabecera(marcadores):
        cab = mido.MidiTrack()
        cab.append(mido.MetaMessage("track_name", name=TITULO))
        cab.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(TEMPO)))
        cab.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
        if marcadores:
            previo = 0
            for nombre, ini, _ in SECCIONES:
                t = ini * 4 * tpb
                cab.append(mido.MetaMessage("marker", text=nombre, time=t - previo))
                previo = t
        return cab

    completo = mido.MidiFile(type=1, ticks_per_beat=tpb)
    completo.tracks.append(cabecera(True))
    for nombre, evs in eventos.items():
        completo.tracks.append(pista_midi(nombre, evs))
        solo = mido.MidiFile(type=1, ticks_per_beat=tpb)
        solo.tracks.append(cabecera(False))
        solo.tracks.append(pista_midi(nombre, evs))
        solo.save(os.path.join(carpeta, f"{nombre}.mid"))
    completo.save(os.path.join(carpeta, "ventanilla_en_cinco_completo.mid"))


def guardar_flac24(ruta, x):
    crudo = ruta + ".f32"
    np.asarray(x, dtype=np.float32).tofile(crudo)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(s.SR), "-ac", "2",
                    "-i", crudo, "-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24", ruta],
                   check=True)
    os.remove(crudo)


if __name__ == "__main__":
    T = PREROLL + TOTAL_COMPASES * COMPAS + COLA
    pistas, eventos = construir(T)
    stems = procesar(pistas, T)
    # fundido de salida en la cola, igual para todos los stems
    m = s.n_muestras(MASTER["fundido_salida_s"])
    for k in stems:
        stems[k][-m:] *= np.linspace(1, 0, m)[:, None]
    suma = sum(stems.values())
    pre = 1 / np.max(np.abs(suma))
    mezcla = s.pasa_altos(s.saturar(suma * pre, MASTER["saturacion"]), 22)
    g = 10 ** (MASTER["pico_dbfs"] / 20) / np.max(np.abs(mezcla))
    mezcla *= g

    for d in ("stems", "mezcla", "patches", "documentacion"):
        os.makedirs(os.path.join(RAIZ, d), exist_ok=True)
    nombre_mix = f"cancion2_ventanilla_en_cinco_{VERSION}.wav"
    s.guardar_wav24(os.path.join(RAIZ, "mezcla", nombre_mix), mezcla, normalizar=False)
    for k, x in stems.items():
        y = x * pre * g
        assert np.max(np.abs(y)) < 1.0, k
        guardar_flac24(os.path.join(RAIZ, "stems", f"{k}.flac"), y)
    for k, p in PATCHES.items():
        with open(os.path.join(RAIZ, "patches", f"{k}.json"), "w") as f:
            json.dump({"patch": k, "parte_de": "init (oscilador sin procesar)", "sin_samples": True, **p},
                      f, ensure_ascii=False, indent=2)
    escribir_midi(eventos)
    info = {
        "titulo": TITULO, "version": VERSION, "fecha_render": datetime.date.today().isoformat(),
        "duracion_s": round(len(mezcla) / s.SR, 2), "frecuencia_muestreo": s.SR, "bits": 24, "tempo": TEMPO,
        "secciones": SECCIONES, "niveles_rms_objetivo_db": NIVELES, "master": MASTER,
        "ganancia_stems": float(pre * g),
        "nota": "mezcla = saturación suave(suma de stems × ganancia). La saturación es no lineal, "
                "así que la suma de stems no es idéntica bit a bit a la mezcla.",
    }
    with open(os.path.join(RAIZ, "documentacion", f"RENDER_{VERSION}.json"), "w") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    print(json.dumps({"duracion_s": info["duracion_s"]}))
    for k, x in stems.items():
        print(f"{k:9s} {rms_db(x * pre * g):6.1f} dB RMS")
