# motion-frontend

Estudio de video por código: **idea / guion → video MP4**. Cada video es una composición HTML + GSAP
renderizada de forma determinista con [HyperFrames](https://github.com/heygen-com/hyperframes)
(CLI fijado en `scripts/hf.mjs`). Todo el contenido del repo y de los videos es en español salvo
que el brief diga otro idioma.

## Flujo
- `/make-video-clon N` o `$make-video-clon N` — lee `.agents/skills/make-video-clon/SKILL.md`.
  Toma los próximos N pendientes de Obsidian y sigue `/video` por cada referencia.
  Con `lista` consulta el estado y con `continuar` retoma las fichas abiertas.
- `/video <idea o guion>` — pipeline completo (`.Codex/skills/video/SKILL.md`). Úsalo siempre para
  crear o iterar videos; no escribas composiciones fuera de él.
- `/nuevo-estilo <referencia>` — crea un estilo en `styles/` (`.Codex/skills/nuevo-estilo/SKILL.md`).
- Las skills `hyperframes*`, `media-use`, `general-video`, `motion-graphics`, `faceless-explainer`
  vienen de HyperFrames (sha en `.Codex/skills/.hyperframes-source-sha`) — son la referencia
  técnica; no las edites, se actualizan desde upstream.

## Estructura
- `styles/<id>/frame.md` — estilo = design spec de HyperFrames + bloque `motion:` (eases, tiempos,
  transiciones, pacing). Es la fuente de verdad visual y de movimiento.
- `templates/` — `brief.md` y `script.md` que copia `npm run new`.
- `videos/<slug>/` — un proyecto HyperFrames por video: `brief.md`, `script.md`, `frame.md` (copia
  del estilo), `index.html`, `compositions/`, `assets/`.
- `out/` — MP4 renderizados (ignorado por git).

## Comandos
```bash
npm run styles                                   # lista estilos
npm run new -- <slug> --style <id> [--format landscape|portrait|square] [--duration 30]
npm run check -- <slug>                          # lint + runtime + layout + contraste
npm run snapshot -- <slug>                       # PNG de frames clave para revisar
npm run preview -- <slug> --background           # Studio en el navegador (parar con --stop)
npm run render -- <slug>                         # → out/<slug>.mp4
npm run doctor                                   # dependencias (Chrome, ffmpeg, TTS…)
```

## Reglas
- Nunca declares un video terminado sin `check` limpio, revisar los PNG de `snapshot` y un render.
- Determinismo: cada píxel es función del tiempo. Sin `Date.now()`, `Math.random()` sin semilla,
  timers, rAF ni fetch.
- Pausa para aprobar el guion/keyframes antes de componer, salvo que el usuario pida ir directo.
- Cifras y hechos en pantalla solo desde el brief o el guion del usuario.
