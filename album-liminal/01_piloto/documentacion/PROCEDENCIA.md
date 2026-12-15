# Procedencia de cada sonido — «Cinta del cumpleaños» v1.0 (2026-12-15)

Ningún sonido procede de samples, loops, sample packs, presets, grabaciones públicas,
sonidos de videojuegos, efectos descargados ni generadores musicales de IA. No se ha
utilizado ninguna grabación (tampoco del autor). Todo se calcula con fórmulas en
`album-liminal/motor/sintesis.py`; los parámetros de cada patch están en `patches/*.json`.

| Stem | Qué es | Cómo se genera (desde "init") |
|---|---|---|
| `lead` | Melodía de juguete (motivo) | Onda de pulso (ancho 35 %), vibrato retardado 5,2 Hz, pasa-bajos 2,2 kHz, ADSR. Ecos irregulares (4 tomas no sincronizadas) + reverb sintética. |
| `campana` | Motivo a la octava en B y A2 | FM de 2 operadores seno: modulador inarmónico ×3,5 con índice decreciente + par secundario ×1,41. |
| `pad` | Acordes | 3 sierras desafinadas ±9 cents + pulso subarmónico por nota, pasa-bajos 2,4 kHz, vibrato de cinta (senos lentos + deriva aleatoria), soplido de ruido filtrado, chorus por línea de retardo modulada. |
| `bajo` | Grave | Onda de pulso (50 %), pasa-bajos 500 Hz. |
| `bateria` | Bombo, palmas, charles | Bombo: seno con barrido de tono 110→42 Hz + clic de ruido. Palmas: 3 ráfagas de ruido + cola, pasa-banda. Charles: ruido pasa-altos 7 kHz. |
| `fiesta` | Voces infantiles ininteligibles | Síntesis fuente-filtro: tren glotal (sierra) con contornos de altura aleatorios, 3 resonadores de formantes vocálicos (a, e, i, o, u), risas = sílabas aspiradas descendentes. 12 voces, semilla 21. |
| `cinta` | Clic de "play" y siseo | Ráfagas de ruido + golpe grave sintetizado; ruido pasa-banda 1,5–9 kHz con modulación lenta. |

## Procesamiento (todo programado, sin respuestas de impulso externas)
- **Reverb:** convolución con una respuesta de impulso *generada* con ruido que decae (T60 2,2 s; agudos decaen antes).
- **Ecos irregulares, chorus:** líneas de retardo propias.
- **Cinta:** retardo variable (wow 0,55 Hz + flutter 6,3 Hz + deriva), caída de velocidad en el corte (hasta 93 %), fallo con silencio total de 0,6 s, parada final de 1,6 s. Aplicado igual a cada stem para que estén alineados con la mezcla.
- **Máster:** reducción a 11 bits / 20 kHz (muestreo y retención), pasa-bajos 8 kHz, saturación tanh, filtro de continua, normalización a −1 dBFS.

## Herramientas
Python 3, numpy, scipy (diseño de filtros), mido (MIDI), ffmpeg (solo escritura de WAV/FLAC). Software libre, sin coste.
