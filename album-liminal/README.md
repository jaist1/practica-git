# Álbum Liminal Nostalgia Core — proyecto de producción

## Reglas del proyecto (obligatorias)
- Sin generadores musicales (Suno, Udio, Stable Audio u otros).
- Sin samples, loops, sample packs, beats prefabricados, grabaciones públicas, sonidos de videojuegos ni efectos descargados.
- Sin copiar canciones, melodías, progresiones distintivas ni estilos identificables de otros artistas.
- Todo sonido se sintetiza desde cero (seno, triángulo, sierra, pulso, ruido; sustractiva, FM, modelado físico).
  Granular solo sobre grabaciones del autor. Grabaciones de campo solo si las graba el autor.
- Efectos (reverb, delay, chorus, saturación, degradación) implementados como procesamiento de señal, sin respuestas de impulso externas.
- No se compra software, plugins ni créditos sin autorización del autor.

## Cambios de reglas decididos por el autor
- **2026-12-15 — Canción 3:** el autor decide saltarse la prohibición de generadores musicales
  («pero bueno da igual saltemos esas reglas») para usar material de su pista «Liminal Birthday»,
  generada con Google Flow Music. Ámbito aplicado: solo la canción 3, salvo que el autor diga otra cosa.
  Ese material se declarará como generado por IA.

## Reparto de roles
- **Autor (compositor):** lugar y emociones, motivos melódicos/armónicos, elección de arreglo, aprobación final.
- **Asistente (Claude):** transcripción a MIDI, propuesta de arreglos, diseño técnico de patches, render, mezcla y documentación.

## Herramientas
- Motor de síntesis y mezcla en Python (numpy), escrito para este proyecto, sin bibliotecas de audio.
- MIDI con `mido`. WAV 24 bits con `ffmpeg`/escritura PCM propia.
- Todo el código del motor queda en el repositorio como parte del "proyecto editable".

## Estructura por canción
```
NN_nombre/
  aportes_usuario/   material original del autor (grabaciones, notas, acordes) — sin modificar
  midi/              transcripción y arreglos en MIDI
  patches/           definición de cada sintetizador (desde init)
  stems/             pistas separadas
  mezcla/            mezcla final WAV 24 bits
  documentacion/     decisiones, procedencia y declaración de autoría
```

El historial de git (fechas y autoría de cada commit) forma parte de las pruebas de producción.
