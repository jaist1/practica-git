# Canción 2 — registro de decisiones

## Paso 1 · Lugar y emociones (2026-12-15) — aporte del autor
- **Estética elegida por el autor:** Frutiger Aero (texto original: «quiero una frutiger aero»).
- **Lugar (elegido por el autor entre 4 opciones propuestas por el asistente):** un paisaje de fondo de pantalla «por dentro»: una colina verde infinita con cielo perfecto y nadie alrededor.
- **Emoción / imagen (autor):** «lo que transmitiría un tren liminal yendo por las nubes, por el cielo, como algo extraño y relajante».
  Interpretación técnica del asistente: maravilla + calma con un punto irreal; tren sobre la colina infinita, entre nubes.

## Paso 2 · Motivo — COMPUESTO POR EL ASISTENTE (2026-12-15)
El autor pidió expresamente: «compón tú». **El motivo de esta canción es composición de la IA.**

Candidatos (`02_cancion/motivos/`):
- **A · Andén de nubes** — Mi mayor, 4/4, 88 BPM: Si4 Mi5 Fa#5 Si5 (larga) La5 Sol#5 Fa#5 Re#5 (larga). Termina en la séptima mayor.
- **B · Vía en cinco** — La lidio, 5/4, 92 BPM: La4 Do#5 Mi5 Re#5 Mi5 Si4 (larga) | Sol#4 Fa#4 Mi4 (larga). Termina en la quinta.
- **C · Vaivén** — Fa# mayor pentatónico, 84 BPM, ritmo de tresillo largo-corto: Do#5 Re#5 Fa#5 | Re#5 Do#5 La#4 | Sol#4 La#4 Do#5 (larga). Termina en la quinta.

El autor pidió «algunas más liminales». Segunda tanda (asistente):
- **D · Andén vacío** — 60 BPM, sin tercera (cuartas y quintas): Si4 (larga) Mi5 La4 (larga) · silencio · Si4 Fa#4 (muy larga). Ambiguo mayor/menor.
- **E · Nube que tapa el sol** — 66 BPM: Sol4 Re5 Mi5 Re5 Si4 · silencio · Sol4 Re5 Mi♭5 Re5 Si♭4. La repetición se oscurece de mayor a menor.
- **F · Señal lejana** — 70 BPM, escala de tonos enteros: Fa#5 Mi5 Sol#5 (larga) · silencio largo · Re5 Mi5 Do5 (larga). Sin centro tonal.

**Elección del autor (2026-12-15): motivo D · «Andén vacío», sin cambios** («venga pues el D»).
MIDI: `02_cancion/motivos/D_anden_vacio.mid` (60 BPM, 4/4).

## Paso 4 · Tres arreglos propuestos (asistente) — bocetos ~45 s + cola
Código: `02_cancion/arreglos/bocetos.py`. Estética limpia (sin degradación de cinta).
1. **Expreso de cristal** — 60 BPM. Mimaj9 ↔ Domaj9#11 (cada 2 compases). Traqueteo regular, motivo en vidrio FM + voz suave, burbujas, viento, rumor de tren.
2. **Vagón entre nubes** — 54 BPM. Acordes sin tercera con notas del motivo (Misus2 · Lasus2 · Sisus4 · Misus2). Sin percusión, piano limpio, viento protagonista; una «nube» filtra toda la mezcla y la vuelve a abrir; vidrio con las 2 primeras notas.
3. **Ventanilla en cinco** — 66 BPM. Mimaj7 ↔ Famaj7. Traqueteo en ciclos de 5 tiempos contra el motivo en 4; eco fantasma del motivo a un tritono, casi inaudible; más burbujas.

**Elección del autor (2026-12-15): arreglo 3 · «Ventanilla en cinco».**

## Paso 5 · Estructura completa (propuesta del asistente)
Intro 4 · A1 8 · B 8 (con «nube» en los compases 18–19) · Pausa 2 · A2 8 · Final 4 compases, 66 BPM, ~2:04 + cola.
B: Lamaj9 · Sol#m7 · Fa#m9 · Sisus4, motivo aumentado en la voz. Final en Famaj7, el tren se aleja.
**Aprobada por el autor sin cambios (2026-12-15): «apruebo la estructura tal cual, constrúyela».**

## Paso 6 · Construcción y mezcla — v1.0 (2026-12-15)
Proyecto: `proyecto/cancion.py`. Mezcla: `mezcla/cancion2_ventanilla_en_cinco_v1.0.wav` (24 bits / 48 kHz, 2:10,8 con cola, −14,6 LUFS, pico −1 dBFS).
Título «Ventanilla en cinco»: provisional, tomado del nombre del arreglo; pendiente de que el autor lo confirme o cambie.
Pendiente: escucha y aprobación del autor, o revisiones (v1.1…).
- Nota: se evitará imitar sonidos de sistemas operativos, jingles o tonos de marcas concretas (obras identificables).
