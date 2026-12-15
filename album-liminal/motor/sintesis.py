"""Motor de síntesis del álbum.

Todo el sonido sale de osciladores matemáticos (seno, triángulo, sierra, pulso,
ruido) y de procesamiento escrito aquí. No se carga ningún archivo de audio,
preset, sample ni respuesta de impulso externa: la reverberación usa una
respuesta de impulso *sintetizada* a partir de ruido.

Cada instrumento es una función que parte de "init" (oscilador desnudo) y cuyos
parámetros quedan explícitos en el código: eso es el "patch".
"""
import os
import subprocess

import numpy as np
from scipy import signal

SR = 48000


# ----------------------------------------------------------------- utilidades
def midi_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def n_muestras(seg):
    return int(round(seg * SR))


def tiempo(n):
    return np.arange(n) / SR


def rng(semilla):
    return np.random.default_rng(semilla)


# --------------------------------------------------------------- osciladores
def fase_desde_freq(f_inst):
    """Integra una frecuencia instantánea (array) -> fase en ciclos."""
    return np.cumsum(f_inst) / SR


def onda(kind, fase, ancho=0.5):
    ph = fase % 1.0
    if kind == "seno":
        return np.sin(2 * np.pi * ph)
    if kind == "triangulo":
        return 4 * np.abs(ph - 0.5) - 1
    if kind == "sierra":
        return 2 * ph - 1
    if kind == "pulso":
        return np.where(ph < ancho, 1.0, -1.0)
    raise ValueError(kind)


def osc(kind, f, t, phase=0.0):
    """Oscilador de frecuencia fija (compatibilidad con motivos.py)."""
    return onda(kind, f * t + phase)


def ruido(n, semilla=0):
    return rng(semilla).uniform(-1, 1, n)


# --------------------------------------------------------------- envolventes
def env_adsr(n, a, d, s, r, sr=SR):
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    sus = max(n - a - d - r, 0)
    e = np.concatenate([np.linspace(0, 1, a, endpoint=False),
                        np.linspace(1, s, d, endpoint=False),
                        np.full(sus, s),
                        np.linspace(s, 0, r)])
    return e[:n] if len(e) >= n else np.pad(e, (0, n - len(e)))


def env_exp(n, t60):
    return 10 ** (-3 * tiempo(n) / t60)


# ------------------------------------------------------------------- filtros
def pasa_bajos(x, fc, orden=2):
    b, a = signal.butter(orden, min(fc, SR * 0.45), "low", fs=SR)
    return signal.lfilter(b, a, x, axis=0)


def pasa_altos(x, fc, orden=2):
    b, a = signal.butter(orden, fc, "high", fs=SR)
    return signal.lfilter(b, a, x, axis=0)


def pasa_banda(x, f1, f2, orden=2):
    b, a = signal.butter(orden, [f1, min(f2, SR * 0.45)], "band", fs=SR)
    return signal.lfilter(b, a, x, axis=0)


def resonador(x, fc, q):
    b, a = signal.iirpeak(min(fc, SR * 0.45), q, fs=SR)
    return signal.lfilter(b, a, x)


# ------------------------------------------------------------------- estéreo
def panear(x, pan):
    """pan -1 (izq) .. +1 (der), ley de potencia constante."""
    ang = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(ang), x * np.sin(ang)], axis=1)


def a_estereo(x):
    return x if x.ndim == 2 else np.stack([x, x], axis=1)


def colocar(destino, fuente, inicio_seg):
    """Suma `fuente` en `destino` empezando en inicio_seg (recorta lo que sobre)."""
    i = n_muestras(inicio_seg)
    if i >= len(destino):
        return destino
    m = min(len(fuente), len(destino) - i)
    destino[i:i + m] += fuente[:m]
    return destino


# ============================================================ INSTRUMENTOS
# Cada uno parte de osciladores básicos. Los parámetros son el patch.

def pad_degradado(notas_midi, dur, semilla=0, brillo=1800, detune_cents=9,
                  wow=0.004, ataque=1.2, release=2.0):
    """Pad: 3 sierras desafinadas por nota + pulso suave, pasa-bajos,
    vibrato lento irregular (cinta gastada) y ruido de soplido."""
    r = rng(semilla)
    n = n_muestras(dur + release)
    t = tiempo(n)
    # modulación de cinta: dos senos lentos + deriva aleatoria suavizada
    deriva = pasa_bajos(r.normal(0, 1, n), 0.7) * 40
    mod = 1 + wow * (0.6 * np.sin(2 * np.pi * 0.31 * t) + 0.4 * np.sin(2 * np.pi * 0.07 * t + 1)) \
        + wow * 0.5 * deriva
    izq, der = np.zeros(n), np.zeros(n)
    for nota in notas_midi:
        f = midi_hz(nota)
        for k, c in enumerate((-detune_cents, 0, detune_cents)):
            fk = f * 2 ** (c / 1200)
            v = onda("sierra", fase_desde_freq(fk * mod) + r.random())
            if k == 0:
                izq += v
            elif k == 2:
                der += v
            else:
                izq += 0.7 * v
                der += 0.7 * v
        p = 0.3 * onda("pulso", fase_desde_freq(f * 0.5 * mod) + r.random(), 0.3)
        izq += p
        der += p
    x = np.stack([izq, der], axis=1) / (len(notas_midi) * 3)
    x = pasa_bajos(x, brillo, 2)
    x += 0.015 * pasa_banda(np.stack([ruido(n, semilla + 1), ruido(n, semilla + 2)], 1), 500, 4000)
    e = env_adsr(n, ataque, 0.5, 0.85, release)
    return x * e[:, None]


def campana_fm(nota, dur=4.0, ratio=3.5, indice=3.5, t60=3.5, semilla=0):
    """Campana FM de 2 operadores: modulador inarmónico (ratio 3.5) con índice
    que decae; segundo par sutil con ratio 1.41 para dar 'vidrio'."""
    f = midi_hz(nota)
    n = n_muestras(dur)
    t = tiempo(n)
    ind = indice * env_exp(n, t60 * 0.35) + 0.3
    m1 = np.sin(2 * np.pi * f * ratio * t)
    c1 = np.sin(2 * np.pi * f * t + ind * m1)
    m2 = np.sin(2 * np.pi * f * 1.41 * t)
    c2 = np.sin(2 * np.pi * f * 2.0 * t + 0.8 * ind * m2)
    ataque = np.minimum(1, tiempo(n) / 0.002)
    return (c1 + 0.25 * c2 * env_exp(n, t60 * 0.4)) * env_exp(n, t60) * ataque


def piano_sintetizado(nota, dur, vel=0.8, semilla=0, inarm=0.00035, t60=6.0, desafinado=1.5):
    """Piano por síntesis aditiva: 14 parciales con inarmonicidad de cuerda
    (f_k = k f sqrt(1 + B k^2)), 2 'cuerdas' ligeramente desafinadas por parcial
    (batido), decaimiento más rápido en agudos, martillo de ruido filtrado."""
    r = rng(semilla)
    f = midi_hz(nota)
    n = n_muestras(dur + 2.5)
    t = tiempo(n)
    x = np.zeros(n)
    for k in range(1, 15):
        fk = k * f * np.sqrt(1 + inarm * k * k)
        if fk > SR * 0.45:
            break
        amp = (1 / k ** 1.2) * (0.6 + 0.4 * vel) ** (k * 0.3)
        tk = t60 / (k ** 0.7) * (440 / max(f, 110)) ** 0.3
        for c in (-desafinado, desafinado):
            x += amp * np.sin(2 * np.pi * fk * 2 ** (c / 1200) * t + r.random() * 6.28) * env_exp(n, tk)
    x *= 0.5
    martillo = pasa_bajos(ruido(n_muestras(0.03), semilla), 2500 + 3000 * vel) * np.linspace(1, 0, n_muestras(0.03))
    x[:len(martillo)] += 0.25 * martillo
    # apagador: al soltar la tecla cae en 0.35 s
    apag = np.ones(n)
    i = n_muestras(dur)
    apag[i:] = 10 ** (-3 * tiempo(n - i) / 0.35)
    return x * apag * vel


def subgrave(nota, dur, ataque=0.08, release=0.6):
    """Grave sutil: seno + 2º armónico muy leve."""
    f = midi_hz(nota)
    n = n_muestras(dur + release)
    t = tiempo(n)
    x = np.sin(2 * np.pi * f * t) + 0.12 * np.sin(4 * np.pi * f * t)
    return x * env_adsr(n, ataque, 0.2, 0.9, release)


def lead_pulso(nota, dur, ancho=0.35, vibrato=0.006, brillo=2200, semilla=0):
    """Melodía de pulso con vibrato retardado y filtro: timbre de juguete viejo."""
    f = midi_hz(nota)
    n = n_muestras(dur + 0.4)
    t = tiempo(n)
    vib_env = np.clip((t - 0.25) / 0.4, 0, 1)
    fi = f * (1 + vibrato * vib_env * np.sin(2 * np.pi * 5.2 * t))
    x = onda("pulso", fase_desde_freq(fi), ancho)
    x = pasa_bajos(x, brillo, 2)
    return x * env_adsr(n, 0.015, 0.2, 0.6, 0.4)


def zumbido_fluorescente(dur, semilla=0, base=100.0):
    """Zumbido de tubo: armónicos de 100 Hz con parpadeo irregular + chisporroteo."""
    r = rng(semilla)
    n = n_muestras(dur)
    t = tiempo(n)
    x = sum((1 / k) * np.sin(2 * np.pi * base * k * t + r.random() * 6.28) for k in (1, 2, 3, 5, 7))
    parpadeo = 1 + 0.25 * pasa_bajos(r.normal(0, 1, n), 3) * 8
    chisp = pasa_altos(ruido(n, semilla + 5), 5000) * (r.random(n) < 0.0004).astype(float)
    chisp = pasa_bajos(np.convolve(chisp, np.ones(200) / 20, "same"), 9000)
    return 0.3 * x * parpadeo + 0.3 * chisp


# ---------------------------------------------------- percusión desde cero
def bombo(vel=1.0, f0=110, f1=42, dur=0.6):
    n = n_muestras(dur)
    t = tiempo(n)
    f = f1 + (f0 - f1) * np.exp(-t / 0.04)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, dur * 0.9)
    click = pasa_bajos(ruido(n_muestras(0.004), 3), 3000)
    x[:len(click)] += 0.3 * click
    return x * vel


def charles(vel=1.0, dur=0.08, semilla=0):
    n = n_muestras(dur)
    x = pasa_altos(ruido(n, semilla), 7000) * env_exp(n, dur * 0.6)
    return x * vel


def palmada(vel=1.0, semilla=0):
    """Palmada: 3 ráfagas de ruido escalonadas + cola, filtradas en banda."""
    n = n_muestras(0.35)
    x = np.zeros(n)
    for k, off in enumerate((0, 0.011, 0.023)):
        i = n_muestras(off)
        m = n_muestras(0.012)
        x[i:i + m] += ruido(m, semilla + k) * np.linspace(1, 0.2, m)
    x += ruido(n, semilla + 9) * env_exp(n, 0.18) * 0.4
    return pasa_banda(x, 800, 3500) * vel


# --------------------------------------------- voces infantiles sintetizadas
# Formantes aproximados de voz infantil (Hz) — síntesis por fuente-filtro.
VOCALES = {
    "a": (1000, 1650, 3300), "e": (620, 2600, 3600), "i": (420, 3150, 3900),
    "o": (650, 1150, 3300), "u": (460, 1150, 3200),
}


def silaba(f0, dur, vocal, contorno=0.0, aspiracion=0.15, semilla=0):
    """Una sílaba sin consonantes reconocibles: pulso glotal (sierra suavizada)
    con contorno de altura, filtrado por 3 resonadores de formantes."""
    n = n_muestras(dur)
    t = tiempo(n)
    fi = f0 * 2 ** (contorno * t / dur)
    fuente = pasa_bajos(onda("sierra", fase_desde_freq(fi)), 3500, 1)
    fuente += aspiracion * ruido(n, semilla)
    y = sum(g * resonador(fuente, fc, 6) for fc, g in zip(VOCALES[vocal], (1.0, 0.6, 0.25)))
    return y * env_adsr(n, 0.02, dur * 0.3, 0.7, dur * 0.35)


def balbuceo(dur, n_voces=6, semilla=0, densidad=0.55, risas=0.15):
    """Multitud de voces infantiles ininteligibles: cada voz encadena sílabas
    aleatorias con su propia altura; a veces ríe (sílabas aspiradas
    descendentes). Devuelve estéreo."""
    r = rng(semilla)
    n = n_muestras(dur)
    out = np.zeros((n, 2))
    for v in range(n_voces):
        base = r.uniform(250, 420)
        pan = r.uniform(-0.9, 0.9)
        pos = r.uniform(0, 1.5)
        voz = np.zeros(n)
        while pos < dur - 0.5:
            if r.random() < risas:
                for j in range(r.integers(3, 6)):
                    s = silaba(base * 1.3 * (0.95 ** j), 0.12, "a", -0.3, 0.6, int(r.integers(1e9)))
                    colocar(voz, s, pos)
                    pos += 0.16
            else:
                for _ in range(r.integers(2, 6)):
                    d = r.uniform(0.09, 0.24)
                    s = silaba(base * r.uniform(0.85, 1.25), d, r.choice(list(VOCALES)),
                               r.uniform(-0.5, 0.6), 0.12, int(r.integers(1e9)))
                    colocar(voz, s, pos)
                    pos += d * r.uniform(0.9, 1.2)
            pos += r.exponential(1 / densidad)
        out += panear(voz * r.uniform(0.4, 1.0), pan)
    return out / np.sqrt(n_voces)


# ======================================================== PROCESAMIENTO
def ir_sintetica(t60=4.0, predelay=0.03, oscuridad=0.5, semilla=0, ancho=1.0):
    """Respuesta de impulso de sala creada con ruido blanco que decae: la parte
    aguda cae antes que la grave (sala grande y blanda). Estéreo decorrelado."""
    n = n_muestras(t60 * 1.2 + predelay)
    t = tiempo(n)
    canales = []
    for c in range(2):
        w = ruido(n, semilla + c * 7)
        grave = pasa_bajos(w, 1200) * env_exp(n, t60)
        agudo = pasa_altos(w, 1200) * env_exp(n, t60 * (1 - 0.75 * oscuridad))
        ir = grave + 0.6 * agudo
        ir[: n_muestras(predelay)] = 0
        ir *= np.clip((t - predelay) / 0.08, 0, 1)  # entrada difusa suave
        canales.append(ir)
    ir = np.stack(canales, axis=1)
    medio = ir.mean(1, keepdims=True)
    ir = medio + ancho * (ir - medio)
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


def reverb(x, ir, mezcla=0.3):
    x = a_estereo(x)
    n = len(x) + len(ir) - 1
    nfft = 1 << (n - 1).bit_length()
    y = np.stack([np.fft.irfft(np.fft.rfft(x[:, c], nfft) * np.fft.rfft(ir[:, c], nfft), nfft)[:n]
                  for c in range(2)], axis=1)
    seco = np.pad(x, ((0, n - len(x)), (0, 0)))
    return (1 - mezcla) * seco + mezcla * y


def ecos_irregulares(x, taps=((0.37, 0.45, -0.6), (0.81, 0.32, 0.7), (1.43, 0.22, -0.3), (2.2, 0.14, 0.5)),
                     oscurecer=True):
    """Delay multi-toma con tiempos no múltiplos del pulso: cada eco más
    oscuro y en otra posición estéreo."""
    x = a_estereo(x)
    largo = len(x) + n_muestras(max(t for t, _, _ in taps)) + 1
    y = np.zeros((largo, 2))
    y[: len(x)] += x
    mono = x.mean(1)
    for k, (t, g, pan) in enumerate(taps):
        e = pasa_bajos(mono, 4000 / (k + 1) ** 0.7) if oscurecer else mono
        colocar(y, panear(e * g, pan), t)
    return y


def chorus(x, prof=0.003, vel=0.4):
    x = a_estereo(x)
    n = len(x)
    t = tiempo(n)
    y = np.copy(x)
    idx = np.arange(n)
    for c, ph in ((0, 0), (1, np.pi / 2)):
        d = (0.012 + prof * np.sin(2 * np.pi * vel * t + ph)) * SR
        y[:, c] = 0.6 * x[:, c] + 0.4 * np.interp(idx - d, idx, x[:, c])
    return y


def cinta(x, wow=0.0015, flutter=0.0003, semilla=0):
    """Desgaste de cinta: retardo variable (wow lento + flutter + deriva)."""
    x = a_estereo(x)
    r = rng(semilla)
    n = len(x)
    t = tiempo(n)
    d = 0.01 + wow * np.sin(2 * np.pi * 0.55 * t) + flutter * np.sin(2 * np.pi * 6.3 * t) \
        + wow * 0.6 * pasa_bajos(r.normal(0, 1, n), 0.4) * 30
    idx = np.arange(n) - d * SR
    return np.stack([np.interp(idx, np.arange(n), x[:, c]) for c in range(2)], axis=1)


def degradar(x, bits=11, sr_red=18000):
    """Reducción de bits y de frecuencia de muestreo (muestreo y retención)."""
    x = a_estereo(x)
    paso = SR / sr_red
    idx = (np.floor(np.arange(len(x)) / paso) * paso).astype(int)
    y = x[idx]
    q = 2 ** (bits - 1)
    return np.round(y * q) / q


def saturar(x, drive=1.5):
    return np.tanh(x * drive) / np.tanh(drive)


def parada_cinta(x, dur=1.4):
    """Final con 'cinta que se para': la velocidad de lectura cae a 0."""
    x = a_estereo(x)
    n = n_muestras(dur)
    ini = len(x) - n
    vel = np.linspace(1, 0, n) ** 1.6
    pos = ini + np.cumsum(vel)
    cola = np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in range(2)], axis=1)
    cola *= np.linspace(1, 0, n)[:, None] ** 0.5
    return np.concatenate([x[:ini], cola])


def fundido(x, ent=0.0, sal=0.0):
    x = a_estereo(x).copy()
    if ent:
        m = n_muestras(ent)
        x[:m] *= np.linspace(0, 1, m)[:, None]
    if sal:
        m = n_muestras(sal)
        x[-m:] *= np.linspace(1, 0, m)[:, None]
    return x


# ------------------------------------------------------------------- salida
def guardar_wav24(ruta, x, sr=SR, normalizar=True):
    """Escribe WAV PCM 24 bits (vía ffmpeg desde float32 crudo).
    Con normalizar=True ajusta el pico a -1 dBFS."""
    x = np.asarray(x, dtype=np.float32)
    if normalizar:
        pico = np.max(np.abs(x)) or 1.0
        x = x / pico * 10 ** (-1 / 20)
    canales = 1 if x.ndim == 1 else x.shape[1]
    crudo = ruta + ".f32"
    x.tofile(crudo)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(sr),
                    "-ac", str(canales), "-i", crudo, "-c:a", "pcm_s24le", ruta], check=True)
    os.remove(crudo)


def delay_retro(x, tiempo_s, feedback, mezcla, sr=SR):
    """Eco simple con realimentación (usado en las escuchas de motivos)."""
    d = int(tiempo_s * sr)
    out = np.zeros(len(x) + d * 8)
    out[: len(x)] = x
    for k in range(1, 8):
        out[k * d:k * d + len(x)] += x * (feedback ** k)
    return (1 - mezcla) * np.pad(x, (0, len(out) - len(x))) + mezcla * out


def velocidad_variable(x, vel):
    """Lectura de cinta a velocidad variable. `vel` es la velocidad (1 = normal)
    para cada muestra de SALIDA; cambia tono y tiempo a la vez, como una cinta real."""
    x = a_estereo(x)
    pos = np.cumsum(vel) - vel[0]
    pos = np.clip(pos, 0, len(x) - 1)
    idx = np.arange(len(x))
    return np.stack([np.interp(pos, idx, x[:, c]) for c in range(2)], axis=1)


def siseo_cinta(dur, semilla=0):
    """Siseo de cinta: ruido blanco teñido (más energía en medios-agudos) con
    leve modulación de nivel."""
    n = n_muestras(dur)
    r = rng(semilla)
    x = np.stack([pasa_banda(ruido(n, semilla + c), 1500, 9000) for c in range(2)], axis=1)
    mod = 1 + 0.15 * pasa_bajos(r.normal(0, 1, n), 2) * 10
    return x * mod[:, None]


def clic_play(semilla=0):
    """Mecánica de 'play': dos chasquidos de ruido + golpe grave amortiguado."""
    n = n_muestras(0.5)
    x = np.zeros(n)
    for k, (off, g) in enumerate(((0.0, 1.0), (0.085, 0.6))):
        m = n_muestras(0.006)
        i = n_muestras(off)
        x[i:i + m] += g * pasa_banda(ruido(m, semilla + k), 1500, 7000) * np.linspace(1, 0, m)
    golpe = bombo(0.5, f0=90, f1=55, dur=0.15)
    x[: len(golpe)] += 0.5 * golpe
    return x


# ============================================ AÑADIDOS PARA LA CANCIÓN 2
def pasa_bajos_variable(x, fc_curva, bloque=512):
    """Pasa-bajos cuya frecuencia de corte sigue una curva (una por muestra).
    Se procesa por bloques conservando el estado del filtro."""
    x = a_estereo(x)
    y = np.zeros_like(x)
    zi = None
    for i in range(0, len(x), bloque):
        fc = float(np.clip(fc_curva[min(i, len(fc_curva) - 1)], 40, SR * 0.45))
        sos = signal.butter(2, fc, "low", fs=SR, output="sos")
        if zi is None:
            zi = np.zeros((sos.shape[0], 2, 2))
        seg_ = x[i:i + bloque]
        y[i:i + bloque], zi = signal.sosfilt(sos, seg_, axis=0, zi=zi)
    return y


def viento(dur, semilla=0, bandas=(250, 400, 650, 1000, 1600, 2500, 4000), vel=0.07):
    """Viento: ruido dividido en bandas cuya ganancia ondula lentamente y
    desfasada entre bandas -> ráfagas que 'barren' el espectro. Estéreo."""
    n = n_muestras(dur)
    t = tiempo(n)
    r = rng(semilla)
    out = np.zeros((n, 2))
    for k, fc in enumerate(bandas):
        w = np.stack([ruido(n, semilla + 10 * k + c) for c in range(2)], axis=1)
        b = pasa_banda(w, fc / 1.3, fc * 1.3)
        lfo = 0.5 + 0.5 * np.sin(2 * np.pi * vel * (1 + 0.3 * k) * t + r.random() * 6.28)
        lfo = lfo ** 2 * (0.7 + 0.3 * pasa_bajos(r.normal(0, 1, n), 0.3) * 20)
        out += b * np.clip(lfo, 0, None)[:, None] / (1 + k * 0.4)
    return out


def burbuja(semilla=0, f0=None, dur=None):
    """Burbuja: seno con barrido de tono ascendente y caída rápida."""
    r = rng(semilla)
    f0 = f0 or r.uniform(600, 1800)
    dur = dur or r.uniform(0.03, 0.09)
    n = n_muestras(dur)
    t = tiempo(n)
    f = f0 * (1 + 1.8 * t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (dur * 0.35)) * np.minimum(1, t / 0.002)


def burbujas(dur, densidad=1.5, semilla=0):
    r = rng(semilla)
    out = np.zeros((n_muestras(dur), 2))
    tt = r.exponential(1 / densidad)
    k = 0
    while tt < dur - 0.2:
        b = burbuja(semilla * 1000 + k)
        colocar(out, panear(b * r.uniform(0.3, 1), r.uniform(-0.8, 0.8)), tt)
        # a veces sale un pequeño racimo
        if r.random() < 0.3:
            for j in range(r.integers(2, 5)):
                colocar(out, panear(burbuja(semilla * 1000 + k * 10 + j) * 0.5, r.uniform(-0.8, 0.8)),
                        tt + 0.04 * (j + 1))
        tt += r.exponential(1 / densidad)
        k += 1
    return out


def golpe_rail(vel=1.0, semilla=0):
    """Golpe de rueda en junta de raíl: impulso que excita 3 resonadores
    metálicos + golpe grave + ruido corto."""
    n = n_muestras(0.35)
    imp = np.zeros(n)
    imp[:n_muestras(0.002)] = ruido(n_muestras(0.002), semilla)
    metal = sum(g * resonador(imp, f, q) for f, q, g in ((1150, 18, 1.0), (2870, 25, 0.6), (4630, 30, 0.35)))
    metal *= env_exp(n, 0.12)
    grave = bombo(0.8, f0=85, f1=48, dur=0.2)
    out = 0.6 * metal / (np.max(np.abs(metal)) + 1e-9)
    out[:len(grave)] += 0.7 * grave
    corto = pasa_bajos(ruido(n_muestras(0.02), semilla + 1), 2500) * np.linspace(1, 0, n_muestras(0.02))
    out[:len(corto)] += 0.4 * corto
    return out * vel


def rumor_tren(dur, semilla=0):
    """Rumor continuo del tren: ruido grave filtrado con ondulación lenta + zumbido de raíl."""
    n = n_muestras(dur)
    t = tiempo(n)
    r = rng(semilla)
    base = pasa_bajos(np.stack([ruido(n, semilla + c) for c in range(2)], axis=1), 180, 4)
    ond = 1 + 0.3 * np.sin(2 * np.pi * 0.11 * t) + 0.2 * pasa_bajos(r.normal(0, 1, n), 1) * 10
    zumb = 0.08 * (np.sin(2 * np.pi * 61 * t) + 0.4 * np.sin(2 * np.pi * 122 * t))
    return base * ond[:, None] * 3 + zumb[:, None]
