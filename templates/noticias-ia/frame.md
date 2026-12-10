---
version: 1
name: El Frontend
description: Marca del canal El Frontend — negro/petróleo y morado #9641FA, paneles inclinados 20° como el logo, tarjeta "play" con sombra dura, tipo Saira semi-condensado y código en mono. Para videos y shorts del canal.
unit: the frame — 1920×1080 primary (YouTube); 1080×1920 (Shorts) and 1:1 supported
principle: todo se inclina 20° · el morado es la acción · el código es protagonista
brandAssets: "assets/brand/ — fonts.css (enlazar en <head>), fonts/, logo/logo-color.svg (fondo claro), logo/logo-dark-bg.svg (fondo oscuro), logo/logo-1color.svg (monocromo)"

colors:
  night: "#000000"     # suelo por defecto (como el identificador sobre negro)
  petrol: "#002323"    # suelo alternativo y SOMBRA DURA de la tarjeta play
  purple: "#9641FA"    # color de marca: formas, display ≥ 3cqw, wipes. Nunca texto pequeño sobre oscuro (4.4:1)
  lilac: "#B98CFF"     # morado legible para labels/código sobre night/petrol (≥ 6.5:1)
  white: "#FFFFFF"
  mist: "#8FA3A3"      # texto secundario sobre oscuro
  slate: "#5E6B6B"     # texto secundario sobre blanco

typography:
  display:  { fontFamily: "Saira Semi Condensed", cqw: 8.5, weight: 800, lineHeight: 0.95, tracking: "-0.01em", color: "white" }
  headline: { fontFamily: "Saira Semi Condensed", cqw: 4.6, weight: 700, lineHeight: 1.0, color: "white" }
  stat:     { fontFamily: "Saira Semi Condensed", cqw: 20, weight: 800, lineHeight: 0.85, tracking: "-0.02em", color: "purple" }
  body:     { fontFamily: "Saira", cqw: 1.7, weight: 400, lineHeight: 1.45, color: "white" }
  label:    { fontFamily: "Saira Semi Condensed", cqw: 1.0, weight: 700, tracking: "0.16em", upper: true, color: "lilac" }
  code:     { fontFamily: "JetBrains Mono", cqw: 1.6, weight: 400, lineHeight: 1.5, color: "white", accent: "lilac" }

spacing:
  pad-frame: "5cqw"
  slant: "20deg — ángulo del paralelograma del logo; skewX(20deg) = parte de abajo hacia la derecha"
  shadow-offset: "0.6cqw 0.6cqw"

components:
  slant-panel:
    backgroundColor: "{colors.petrol} o {colors.purple}"
    transform: "skewX(20deg)"
    rounded: "0"
    description: "Paralelogramo del logo. Fondo de titulares, contenedor de código, bloques de wipe. El contenido de dentro se des-inclina (skewX(-20deg))."
  play-card:
    backgroundColor: "{colors.purple}"
    transform: "skewX(20deg)"
    rounded: "1.4cqw"
    shadow: "0.6cqw 0.6cqw 0 — sombra dura sin blur; color = el suelo contrario: {colors.petrol} sobre night/white, {colors.night} sobre petrol"
    description: "La tarjeta del logo. Contiene el número, la palabra clave o el icono play. La única sombra del sistema."
  outline-panel:
    border: "0.35cqw solid {colors.white}"
    transform: "skewX(20deg)"
    description: "Versión en línea del paralelogramo (como el logo sobre negro). Marca de 'código' con el glifo <."
  code-window:
    backgroundColor: "{colors.petrol}"
    typography: "{typography.code}"
    rounded: "0.8cqw"
    description: "Bloque de código sin cromo de ventana; las keywords en {colors.lilac}, un cursor-bloque morado."
  bracket-glyph:
    content: "< y /> en Saira Semi Condensed 800, color {colors.purple}"
    description: "Acento recurrente que enmarca palabras clave (<palabra />)."
  logo-sting:
    block: "assets/brand/blocks/logo-sting.html — sub-composición lista (id ef-logo-sting, 2.5s, fondo transparente, sobre night o petrol)"
    usage: '<div id="logo-sting" class="clip" data-composition-id="ef-logo-sting" data-composition-src="assets/brand/blocks/logo-sting.html" data-start="<t>" data-duration="2.5" data-track-index="5" data-width="1920" data-height="1080"></div> — en 9:16 pon data-width="1080" data-height="1920"; el bloque hereda el tamaño del host y escala solo (min(75cqw, 64cqh))'
    description: "Apertura y/o cierre de cada video: el paralelogramo se dibuja en diagonal, entra el <, la tarjeta play cae con su sombra, gira el play y sube el wordmark letra a letra. No reimplementar: usar el bloque."

  bg-slants:
    block: "assets/brand/blocks/bg-slants.html — id ef-bg-slants; fondo negro + 3 paneles petróleo inclinados que entran barriendo y derivan. Cualquier formato. Track más bajo."
  cta-subscribe:
    block: "assets/brand/blocks/cta-subscribe.html — id ef-cta-subscribe; botón Suscríbete inclinado (pop) → cursor → clic → 'Suscrito'. ~2.4s de animación. Va debajo del logo-sting centrado; empieza 1.4s después que él."
  recetas:
    intro: "bg-slants (track 0) + logo-sting (track 1), 3s — videos/logo-sting-el-frontend-vertical"
    outro-shorts: "bg-slants + logo-sting + cta-subscribe (data-start 1.4), 4s, 9:16 — videos/outro-shorts-el-frontend"
motion:
  energy: media-alta, técnica y segura (entre Corporate y Energetic)
  eases:
    enter: "expo.out"
    exit: "power3.in"
    move: "power4.inOut"
    pop: "back.out(1.7) — SOLO para la play-card y el stat"
  durations: { fast: 0.2, base: 0.4, slow: 0.8 }
  stagger: "0.05 por palabra/línea; líneas de código 0.08 (como si se escribieran)"
  entrances: "deslizar a lo largo de la diagonal de 20° (dx = 0.364·dy): sube desde abajo-derecha, p.ej. x:+29px, y:+80px → 0 con expo.out; titulares por máscara (yPercent 100 → 0) por línea"
  exits: "continúan la misma diagonal hacia arriba-izquierda (x:-29px, y:-80px) con power3.in, 60% de la duración de entrada"
  pop: "play-card: scale 0.6 → 1 con back.out(1.7) y la sombra se despega de 0 a shadow-offset 0.12s después"
  transitions: "slant wipe — un slant-panel morado cruza el frame en diagonal (ver css-cover.md / diagonal split en css-radial.md); push slide en dirección de la diagonal para pasos consecutivos; hard cut solo para el hook"
  ambient: "cursor-bloque que parpadea en código (steps vía timeline, 0.5s on/off); drift muy leve de los slant-panels de fondo (x ±0.5cqw)"
  typing: "código se 'teclea' por caracteres con duración fija por carácter (0.025s), nunca por tiempo real"
  pacing: "boletín de 55s; hook de 4.2s con promesa visible antes de 1.5s; cuatro noticias de 10–13s con dos golpes visuales por noticia sincronizados con la voz; cierre de 5s con logo-sting existente"
---

# El Frontend

## Overview
La identidad del canal: un paralelogramo de "código" (`<`) y una tarjeta morada de "video" (play)
que se monta encima con una sombra dura petróleo. El estilo convierte esa geometría en sistema:
todo lo que es contenedor se inclina 20°, el morado marca la acción y el código es un elemento
visual de primera clase. Suelo negro por defecto (como el identificador sobre negro); petróleo
como suelo alternativo para alternar escenas; blanco solo para escenas de "pizarra" puntuales.

## The Frame
- Contenido anclado a izquierda/abajo; los slant-panels pueden sangrar fuera del frame.
- Capas: suelo + slant-panels de fondo a baja opacidad (1), titular/código (2), play-card, label o
  bracket-glyph como acento (3).
- Un solo elemento morado protagonista por frame (play-card O stat O wipe).
- 9:16 (Shorts): display 13cqw, safe-area arriba 14% y abajo 20%.
- Fuentes: copia las `@font-face` de `assets/brand/fonts.css` DENTRO del `<style>` del video con rutas
  `assets/brand/fonts/...` (lint exige `@font-face` en el propio archivo). JetBrains Mono viene embebida.

## Motion
- Firma: el movimiento sigue la diagonal del logo. Nada entra en horizontal o vertical puro salvo
  las máscaras de texto.
- La play-card "cae" (pop) y su sombra se separa después: es el golpe de cada escena importante.
- El código se escribe carácter a carácter y el cursor parpadea; las palabras clave se colorean en
  lilac al terminar de escribirse.
- Cambio de sección: slant wipe morado (0.9s, power4.inOut, ancho 140cqw). El corte de escena va en el
  PUNTO MEDIO del wipe (inicio + 0.45s), que es cuando el panel cubre todo el frame.
- Máscaras de texto: oculta con yPercent 120 (no 100) — el padding de la máscara deja asomar el borde.
- Cierre editorial: logo-sting existente + "IA AL DÍA" + "Fuentes en la descripción".

## Do / Don't
- ✅ Inclinar contenedores 20° y des-inclinar su contenido. ✅ Sombra dura petróleo solo en la play-card.
- ✅ Mostrar código real y legible (≥ 1.6cqw). ✅ `<` y `/>` como acento.
- ❌ Morado para texto pequeño sobre oscuro (usa lilac). ❌ Sombras con blur, degradados, glow.
- ❌ Más de un morado protagonista por frame. ❌ Modificar o recolorear el logo.
