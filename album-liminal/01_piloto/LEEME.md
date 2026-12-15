# Canción piloto — «Cinta del cumpleaños»

| Carpeta | Contenido |
|---|---|
| `proyecto/cancion.py` | Proyecto editable: tempo, estructura, acordes, motivo, patches, niveles, automatización, máster. `python3 cancion.py` lo vuelve a generar todo. |
| `midi/` | Una pista MIDI por instrumento + `cinta_del_cumpleanos_completo.mid` (multipista con marcadores de sección). Batería en canal 10 (36 bombo, 39 palmas, 42/46 charles). |
| `patches/` | Parámetros de cada sintetizador (JSON). |
| `stems/` | Pistas separadas, FLAC 24 bits / 48 kHz (sin pérdidas), alineadas con la mezcla. Mezcla = máster(suma de stems). |
| `mezcla/` | Mezcla final WAV 24 bits / 48 kHz. |
| `motivos/`, `arreglos/` | Candidatos y bocetos previos (historial de decisiones). |
| `documentacion/` | Decisiones, procedencia, declaración de autoría, datos del render, sumas de verificación. |

Copia de seguridad: rama `claude/sleepy-cray-o0clkx` en GitHub (historial completo con fechas) + `documentacion/SHA256SUMS.txt` para verificar la integridad de cualquier copia descargada.
