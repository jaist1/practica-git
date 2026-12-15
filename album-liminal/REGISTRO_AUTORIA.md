# Registro de autoría y producción

Cada entrada indica fecha, qué aportó el autor y qué tareas técnicas realizó el asistente.

| Fecha | Canción | Aporte del autor | Tarea del asistente | Archivos |
|---|---|---|---|---|
| 2026-12-15 | — | Definición del concepto del álbum, reglas, arco emocional (seguridad familiar → esperanza extraña) y estética sonora | Creación de la estructura de carpetas y de este registro. Sin material musical generado. | `README.md`, `REGISTRO_AUTORIA.md` |
| 2026-12-15 | Piloto | Lugar (piscina de bolas de parque infantil), emoción (nostalgia), recuerdos sensoriales (voces de niños, eco, ruido de cumpleaños) | Registro textual de la decisión | `01_piloto/documentacion/DECISIONES.md` |
| 2026-12-15 | Piloto | Elección: voces y ambiente de cumpleaños sintetizados (opción A) | Registro de la decisión | `01_piloto/documentacion/DECISIONES.md` |
| 2026-12-15 | Piloto | Petición expresa de que el asistente componga el motivo | **Composición por IA** de tres motivos candidatos (A, B, C), MIDI y escuchas previas sintetizadas; motor `motor/sintesis.py` | `01_piloto/motivos/`, `motor/sintesis.py` |
| 2026-12-15 | Piloto | Elección del motivo B sin cambios | Tres bocetos de arreglo (armonía, estructura, instrumentación propuestas por el asistente); ampliación del motor: pad, campana FM, piano aditivo, grave, pulso, percusión, voces por formantes, reverb con IR sintética, ecos irregulares, chorus, cinta, degradación | `01_piloto/arreglos/`, `motor/sintesis.py` |
| 2026-12-15 | Piloto | Elección del arreglo 3 «Cinta del cumpleaños» | Registro; propuesta de estructura completa pendiente de aprobación | `01_piloto/documentacion/DECISIONES.md` |
| 2026-12-15 | Piloto | Aprobación de la estructura sin cambios; orden de construir | Construcción y mezcla v1.0: proyecto, MIDI, patches, stems FLAC 24 bits, mezcla WAV 24 bits, procedencia, declaración de autoría, sumas SHA-256 | `01_piloto/` |
| 2026-12-15 | Canción 2 | Estética: Frutiger Aero | Registro; creación de carpetas | `02_cancion/` |
| 2026-12-15 | Canción 2 | Lugar: colina verde infinita de fondo de pantalla, sin nadie (opción C) | Registro | `02_cancion/documentacion/DECISIONES.md` |
| 2026-12-15 | Canción 2 | Imagen/emoción: tren liminal por las nubes, extraño y relajante | Registro | `02_cancion/documentacion/DECISIONES.md` |
| 2026-12-15 | Canción 2 | Petición expresa de que el asistente componga el motivo | **Composición por IA** de tres motivos candidatos, MIDI y escuchas previas | `02_cancion/motivos/` |
| 2026-12-15 | Canción 2 | Petición: motivos «más liminales» | **Composición por IA** de una segunda tanda (D, E, F) | `02_cancion/motivos/` |
| 2026-12-15 | Canción 2 | Elección del motivo D sin cambios | Tres bocetos de arreglo (asistente); motor ampliado: viento, burbujas, golpe de raíl, rumor de tren, filtro variable; `motor/arreglo.py` | `02_cancion/arreglos/`, `motor/` |
| 2026-12-15 | Canción 2 | Elección del arreglo 3 «Ventanilla en cinco» | Registro; propuesta de estructura completa | `02_cancion/documentacion/DECISIONES.md` |
| 2026-12-15 | Canción 2 | Aprobación de la estructura sin cambios; orden de construir | Construcción y mezcla v1.0: proyecto, MIDI, patches, 9 stems FLAC 24 bits, mezcla WAV 24 bits, procedencia, declaración de autoría, SHA-256 | `02_cancion/` |
| 2026-12-15 | Canción 3 | Aporta una pista generada con Google Flow Music | Detección de indicios de IA en metadatos y portada; consulta al autor; material excluido por las reglas del proyecto | `03_cancion/documentacion/DECISIONES.md` |
| 2026-12-15 | Canción 3 | Decide saltarse la regla de generadores para usar su pista de Google Flow Music | Registro del cambio de reglas; análisis de tempo, tonalidad y armonía del fragmento | `README.md`, `03_cancion/documentacion/DECISIONES.md` |
