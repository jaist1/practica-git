"""Motor de síntesis mínimo del proyecto. Todo el sonido sale de osciladores
matemáticos (seno, triángulo, sierra, pulso, ruido) y procesamiento propio.
No carga ningún archivo de audio externo."""
import numpy as np
import subprocess, os

SR = 48000

def midi_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)

def osc(kind, f, t, phase=0.0):
    ph = (f * t + phase) % 1.0
    if kind == "seno":
        return np.sin(2 * np.pi * ph)
    if kind == "triangulo":
        return 4 * np.abs(ph - 0.5) - 1
    if kind == "sierra":
        return 2 * ph - 1
    if kind == "pulso":
        return np.where(ph < 0.5, 1.0, -1.0)
    raise ValueError(kind)

def env_adsr(n, a, d, s, r, sr=SR):
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    sus = max(n - a - d - r, 0)
    e = np.concatenate([np.linspace(0, 1, a, endpoint=False),
                        np.linspace(1, s, d, endpoint=False),
                        np.full(sus, s),
                        np.linspace(s, 0, r)])
    return e[:n] if len(e) >= n else np.pad(e, (0, n - len(e)))

def delay_retro(x, tiempo, feedback, mezcla, sr=SR):
    d = int(tiempo * sr)
    y = np.copy(x)
    out = np.zeros(len(x) + d * 8)
    out[:len(x)] = x
    for k in range(1, 8):
        out[k * d:k * d + len(x)] += x * (feedback ** k)
    return (1 - mezcla) * np.pad(y, (0, len(out) - len(y))) + mezcla * out

def guardar_wav24(ruta, x, sr=SR):
    """Normaliza a -1 dBFS y escribe WAV PCM 24 bits (vía ffmpeg desde float32 crudo)."""
    x = np.asarray(x, dtype=np.float32)
    pico = np.max(np.abs(x)) or 1.0
    x = x / pico * 10 ** (-1 / 20)
    canales = 1 if x.ndim == 1 else x.shape[1]
    crudo = ruta + ".f32"
    x.tofile(crudo)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(sr),
                    "-ac", str(canales), "-i", crudo, "-c:a", "pcm_s24le", ruta], check=True)
    os.remove(crudo)
