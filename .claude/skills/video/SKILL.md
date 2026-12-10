---
name: video
description: Convierte una idea o un guion en un video MP4 (HTML + GSAP renderizado con HyperFrames) usando uno de los estilos de styles/. Úsala cuando el usuario diga "/video", "hazme un video", "genera un video sobre…", pase un guion, o pida rehacer/iterar un video de videos/.
---

# /video — idea o guion → video

Pipeline de este repo. Las skills de HyperFrames (`/hyperframes`, `hyperframes-core`, `-animation`,
`-creative`, `-cli`, `-audio`) son la referencia técnica; esta skill decide el ORDEN y las PAUSAS.

## 0. Entrada
Extrae del mensaje: **idea** y/o **guion**, **estilo**, **formato** (landscape | portrait | square),
**duración**, **voz en off** (sí/no) y **música**. Si falta el estilo, ejecuta `npm run styles` y
pregunta con AskUserQuestion mostrando las descripciones (recomienda uno según la idea). Para lo
demás usa defaults sensatos (portrait si menciona reels/TikTok/shorts; si no, landscape; 30s; sin voz)
y dilo en una línea en vez de preguntar.

Si el usuario pasa un slug existente (`/video mi-video`), salta a la fase que falte según los
archivos que ya existan en `videos/<slug>/`.

## 1. Scaffold
```bash
npm run new -- <slug> --style <estilo> --format <formato> --duration <s>
```
Rellena `videos/<slug>/brief.md` con lo que sabes. Los datos que aparezcan en pantalla salen SOLO
de la sección "Hechos verificados" del brief o del guion del usuario — nunca inventes cifras.

## 2. Guion → beat sheet → keyframes  (PAUSA)
1. Lee `videos/<slug>/frame.md` completo (frontmatter = valores exactos; sección `motion` = lenguaje
   de movimiento obligatorio) y `.claude/skills/hyperframes-creative/references/house-style.md`,
   `video-composition.md` y `beat-direction.md`.
2. Escribe `videos/<slug>/script.md`:
   - Si el usuario trajo guion: respétalo palabra por palabra en VO; tú decides en pantalla/visual.
   - Si solo trajo idea: escribe el guion (hook en los 2 primeros segundos, una idea por escena,
     CTA o cierre claro). Narración: `hyperframes-creative/references/narration.md`.
   - Rellena tabla de escenas, beat sheet con timestamps y 4 keyframes descritos.
3. **Para y muestra** la tabla de escenas + keyframes. Espera aprobación antes de escribir HTML,
   salvo que el usuario haya dicho "sin pausas" / "directo".

## 3. Audio (si aplica)
- Voz: genera la VO por escena (ElevenLabs MCP si está conectado; si no, `hyperframes-audio` / Kokoro),
  guárdala en `assets/vo/`. Mide duraciones reales y **ajusta las duraciones de escena al audio**,
  no al revés. Transcribe (`npx hyperframes transcribe`) si vas a hacer subtítulos palabra a palabra.
- Si el usuario trae su propio audio (p. ej. VO de ElevenLabs), NO lo regeneres: detecta arranques de
  frase con `ffmpeg -af silencedetect=noise=-40dB:d=0.3` (no requiere whisper), mapea pausas → frases
  del guion y pon los cortes de escena ~0.1s antes de cada frase. Tras el render, verifica que las
  pausas del MP4 coinciden con las del audio original.
- Reels/Shorts: zona segura — nada importante en el 14% superior ni el 20% inferior.
- Música: `npx hyperframes beats` y alinea cortes a beats (obligatorio en estilos con pacing "en el beat").

## 4. Composición
Sigue `hyperframes-core` (contrato técnico) y `hyperframes-animation` (patrones y transiciones).
- `index.html` = timeline raíz; una sub-composición por escena en `compositions/NN-nombre.html`.
- Cada escena: build / breathe / resolve. Tres capas mínimo (fondo, contenido, acento).
- Usa EXACTAMENTE colores, fuentes y eases del `frame.md`. Las transiciones entre escenas son las
  que nombra `motion.transitions` del estilo.
- Si el estilo trae bloques en `assets/brand/blocks/` (p. ej. el logo-sting de `el-frontend`), úsalos
  tal cual como sub-composición según el `usage` del `frame.md`; no los reimplementes.
- Determinismo: nada de `Date.now()`, `Math.random()` sin semilla, `setTimeout`, rAF ni fetch.

## 5. Verificación (no saltar)
```bash
npm run check -- <slug>
npm run snapshot -- <slug>
```
Abre los PNG del snapshot con Read y compáralos con los keyframes de `script.md` y con el Do/Don't
del estilo (`hyperframes-creative/references/design-adherence.md`). Corrige y repite hasta que
`check` pase sin errores y los frames coincidan.

## 6. Render
```bash
npm run render -- <slug>      # → out/<slug>.mp4
```
Comprueba con `ffprobe` duración y resolución. Reporta: ruta del MP4, duración, estilo, y 1–3
cosas que podrían mejorarse en la siguiente iteración. Para iterar, el usuario nombra cambios
concretos ("escena 3 más lenta", "el número en rojo") y vuelves a la fase 4.
