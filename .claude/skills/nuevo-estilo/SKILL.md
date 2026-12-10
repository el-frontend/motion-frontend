---
name: nuevo-estilo
description: Crea o edita un estilo de video en styles/<id>/frame.md (paleta, tipografía, componentes y lenguaje de movimiento). Úsala cuando el usuario diga "/nuevo-estilo", "crea un estilo", "quiero un estilo como…", pase una referencia (URL, imagen, marca, video) o pida ajustar un estilo existente.
---

# /nuevo-estilo — referencia → estilo reutilizable

Un estilo es UN archivo: `styles/<id>/frame.md`, en el formato de design spec de HyperFrames
(`.claude/skills/hyperframes-creative/references/design-spec.md`) más un bloque `motion:` propio de
este repo. `npm run new` lo copia a cada video como `frame.md`.

## Pasos
1. **Referencia.** Obtén del usuario una referencia: palabras de mood, una marca, una URL
   (`npx hyperframes capture <url>` extrae colores/fuentes), una imagen o un video. Si es vago,
   ofrece partir de un preset: lista `.claude/skills/hyperframes-creative/frame-presets/` (13 looks,
   cada uno con `frame-showcase.html` para verlo) o de `references/visual-styles.md`.
2. **Dirección.** Usa la skill `motion-art-direction` para fijar energía, pacing y jerarquía de
   movimiento. Lee `hyperframes-creative/references/typography.md` (preferir fuentes del set
   embebido; si no, `@font-face` local en el video) y `motion-principles.md`.
3. **Escribe `styles/<id>/frame.md`** con `id` en kebab-case y esta estructura (copia la forma de
   `styles/swiss-kinetic/frame.md`):
   - Frontmatter: `name`, `description` (una línea, en español — es lo que ve `npm run styles`),
     `unit`, `principle`, `colors`, `typography`, `spacing`, `components`, y
   - `motion`: `energy`, `eases` (enter/exit/move + uno especial), `durations` (fast/base/slow con
     ratio ≥ 3× entre slow y fast), `stagger`, `entrances`, `exits`, `transitions` (nombradas según
     `hyperframes-animation/transitions/catalog.md`), `ambient`, `pacing`.
   - Cuerpo: Overview, The Frame, Motion, Do / Don't.
   - Si la marca trae logos o fuentes propias, ponlos en `styles/<id>/assets/` (`fonts/`, `logo/`,
     `fonts.css`); `npm run new` los copia a `videos/<slug>/assets/brand/`. Fuentes de Google: baja
     el subset latin en woff2 (cubre tildes y ñ). Verifica contraste de cada par texto/fondo (≥ 4.5:1
     texto normal, ≥ 3:1 display) y deriva un tono legible si el color de marca no llega.
4. **Muestra de prueba.** Genera un video de 6–8s con el estilo
   (`npm run new -- muestra-<id> --style <id> --duration 8`) con 2 escenas: titular + stat.
   `check`, `snapshot`, revisa los PNG, `render`. Enséñale al usuario el MP4 y ajusta el
   `frame.md` según su feedback. El video muestra puede borrarse después.

## Reglas
- Valores exactos y finitos: hex concretos, familias concretas, eases GSAP válidos.
- Un estilo debe poder distinguirse de los demás **solo por su movimiento** — si el bloque
  `motion` se parece al de otro estilo, no es un estilo nuevo.
- Editar un estilo no cambia videos ya creados (tienen su copia); dilo si el usuario espera eso.
