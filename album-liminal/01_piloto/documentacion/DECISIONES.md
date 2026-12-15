# Canción piloto — registro de decisiones

## Paso 1 · Lugar y emociones (2026-12-15) — aporte del autor
- **Lugar:** piscina de bolas de un parque infantil.
- **Emoción principal:** nostalgia.
- **Recuerdos sensoriales:** voces de niños divirtiéndose, eco, ruido de cumpleaños.

Texto original del autor: «Una piscina de bolas de un parque infantil quiero nostalgia. Recuerdo voces de niños divirtiéndose un eco, ruido de cumpleaños»

## Decisión de diseño sonoro (2026-12-15) — elección del autor
- Voces de niños y ruido de cumpleaños: **opción A — sintetizadas** (ruido + filtros de formantes vocálicos, ininteligibles, lejanas y con eco). Sin grabaciones externas.

## Paso 2 · Motivo — CAMBIO DE AUTORÍA (2026-12-15)
El autor pidió expresamente que el asistente compusiera el motivo («Haz el paso 2 tú», y tras ser
informado de las implicaciones de autoría: «Compón tú»).
**Por tanto, el motivo de esta canción es de composición del asistente (IA), no del autor.**
Esta canción no debe presentarse como composición melódica humana.

Candidatos compuestos por el asistente (`01_piloto/motivos/`):
- **A · Carrusel lidio** — Fa lidio, 3/4, 76 BPM: La4 Do5 Mi5 | Re5 Si4 Sol4 | La4 (larga). Termina en la tercera, sin resolver.
- **B · Eco que se va** — Re dórico, 4/4, 66 BPM: Fa4 La4 Re5– Do5 | Si4. La4 (silencio) Sol4 La4 (larga). Termina en la quinta.
- **C · Vela soplada** — Mi♭ mixolidio, 6/8: Si♭4 Mi♭5 Fa5 Re♭5. | Do5 Si♭4 Do5 La♭4 (muy larga). Termina en la cuarta, suspendida.

Las escuchas previas usan un timbre neutro (seno + triángulo, pedal de tónica, eco simple) y NO son el arreglo.
Se evitaron deliberadamente melodías conocidas (p. ej. «Cumpleaños feliz», canciones infantiles tradicionales);
no se puede garantizar al 100 % la ausencia de coincidencias casuales con obras existentes.

**Elección del autor (2026-12-15): motivo B · «Eco que se va», sin modificaciones.**

## Paso 3 · MIDI
`01_piloto/motivos/B_eco_que_se_va.mid` (Re dórico, 4/4, 66 BPM).

## Paso 4 · Tres arreglos propuestos (asistente) — bocetos de ~45 s
Código: `01_piloto/arreglos/bocetos.py`. Audio: `01_piloto/arreglos/boceto_*.wav`.
Armonía, estructura e instrumentación de los tres bocetos: propuestas del asistente.

1. **Fiesta tras la pared** — 66 BPM. Acordes Rem9 · Sol(add9) · Si♭maj7 · Do6.
   Pad degradado, motivo en campana FM + piano sintetizado, grave sutil, bombo muy filtrado
   (música oída a través de un tabique), voces sintetizadas lejanas, segunda vuelta con ecos irregulares.
2. **Piscina vacía** — 54 BPM. Zumbido de fluorescentes sintetizado, dron grave, piano solo con el
   motivo INCOMPLETO (sin la nota final), silencio total intencionado (~2 s), pad tardío
   (Si♭maj7/Re → Re sus2), campana con solo las 3 primeras notas, una risa lejanísima. Reverb de ~8 s.
3. **Cinta del cumpleaños** — 72 BPM. Acordes Rem7 · Sol7 · Si♭maj7 · Lam7. Percusión sintetizada
   (bombo, palmas de ruido, charles), melodía de pulso tipo juguete, pad con chorus, fiesta de voces,
   desgaste de cinta + reducción de bits, final con la cinta parándose.

**Elección del autor (2026-12-15): arreglo 3 · «Cinta del cumpleaños».**

## Paso 5 · Estructura completa (propuesta del asistente)
Intro 4 · A1 8 · B 8 · Corte 4 · A2 8 · Final 4 compases, 72 BPM, ~2:00.
B con acordes Si♭maj7 · Do · Lam7 · Sol7; corte con caída de cinta y silencio total; última aparición del motivo incompleta.
**Aprobada por el autor sin cambios (2026-12-15): «apruebo la estructura tal cual, constrúyela».**

## Paso 6 · Construcción y mezcla — v1.0 (2026-12-15)
Proyecto: `proyecto/cancion.py`. Mezcla: `mezcla/piloto_cinta_del_cumpleanos_v1.0.wav` (24 bits / 48 kHz, 2:01,6, −13,9 LUFS integrados, pico −1 dBFS).
Pendiente: escucha y aprobación del autor, o revisiones (v1.1…).

