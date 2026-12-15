# Procedencia de cada sonido — «Ventanilla en cinco» v1.0 (2026-12-15)

Ningún sonido procede de samples, loops, presets, grabaciones (públicas o propias), sonidos
de sistemas operativos, videojuegos, efectos descargados ni generadores musicales de IA.
Todo se calcula en `album-liminal/motor/sintesis.py`; parámetros en `patches/*.json`.

| Stem | Qué es | Cómo se genera (desde "init") |
|---|---|---|
| `vidrio` | Motivo principal | FM de 2 operadores seno, ratio armónico 4, índice 2, T60 2,8 s. |
| `voz` | Motivo doblado / aumentado en B | Pulso al 50 %, vibrato 0,4 %, pasa-bajos 1,3 kHz. |
| `fantasma` | Eco del motivo a una octava + tritono, 1 negra tarde | Mismo patch que `vidrio`, muy reverberado y a la derecha. |
| `pad` | Acordes | 3 sierras desafinadas + pulso subarmónico por nota, pasa-bajos 4,5 kHz; capa una octava arriba (6,5 kHz, entrada lenta); chorus por línea de retardo modulada. |
| `bajo` | Grave | Seno + 2º armónico. |
| `tren` | Traqueteo de ruedas en ciclos de 5 negras | Impulso de ruido que excita 3 resonadores metálicos (1150/2870/4630 Hz) + golpe grave con barrido de tono + ruido corto; humanización ±6 ms; en el final el ciclo se alarga y se oscurece (el tren se aleja). |
| `rumor` | Rumor continuo del tren | Ruido pasa-bajos 180 Hz con ondulación lenta + zumbido 61/122 Hz. |
| `burbujas` | Burbujas Frutiger Aero | Senos cortos con barrido ascendente y caída rápida, en tiempos aleatorios. |
| `viento` | Viento | Ruido repartido en 7 bandas con ganancias onduladas y desfasadas. |

## Procesamiento (programado, sin respuestas de impulso externas)
- **Reverb:** convolución con respuesta de impulso *generada* con ruido (T60 5,5 s).
- **Chorus:** línea de retardo modulada.
- **La nube (compases 18–20):** pasa-bajos variable sobre todas las pistas (18 kHz → 400 Hz → 18 kHz, interpolación logarítmica).
- **Máster:** saturación tanh suave (1,1), filtro de continua, normalización a −1 dBFS. Sin degradación de cinta.

## Herramientas
Python 3, numpy, scipy, mido, ffmpeg (solo escritura de WAV/FLAC). Software libre.
