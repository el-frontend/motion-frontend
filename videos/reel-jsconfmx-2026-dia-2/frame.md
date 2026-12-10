---
version: 1
name: JSConf MX
description: Estética de jsconf.mx 2026 — azul noche, rosa neón, amarillo y rojo de fiesta mexicana; stickers con sombra dura de color, bandas de texto girado "GDL • OCT 29–30", tipo Chango gordo y Righteous. Para contenido de JSConf México.
unit: the frame — 1080×1920 primario (reels/shorts); 1920×1080 y 1:1 soportados
principle: es una fiesta · todo es un sticker que se pega · el rosa marca el borde, el amarillo marca el dato
brandAssets: "assets/brand/ — fonts.css (copiar @font-face al <style>), fonts/ (Chango, Righteous, Poppins 500/700, subset latin), logo/logo-white.svg (logo JSConf México en blanco, 670×166, solo sobre night/ink/blue)"
source: "https://jsconfmx.org → www.jsconf.mx (capturado 2026-11-01)"

colors:
  night: "#0B0F3A"     # suelo del hero de la web
  ink: "#101452"       # suelo alternativo, bordes de chips y tarjetas sobre claro
  blue: "#2630C3"      # bloques, wipes, chips activos
  pink: "#FF2D95"      # neón: anillos, subrayados, borde del sticker. Display/bordes; texto ≥ 3cqw sobre night (5.3:1)
  yellow: "#F3BA20"    # el dato: horas, números, texto destacado sobre night (10.4:1)
  gold: "#FFD700"      # sombra dura de botones rojos
  red: "#F22727"       # CTA y títulos display (≥ 6cqw); NO texto pequeño (4.1–4.5:1)
  maroon: "#AC1C1C"    # sombra dura de tarjetas blancas; texto rojo legible sobre blanco (7.2:1)
  orange: "#E1611A"    # acento de confeti
  sky: "#4B9EBF"       # texto secundario sobre night (6.1:1)
  cream: "#FDEFB6"     # tarjetas cálidas
  peach: "#F6CEB8"     # suelo claro (como la sección Agenda)
  white: "#FFFFFF"

typography:
  display:  { fontFamily: "Chango", cqw: 9, weight: 400, lineHeight: 1.0, tracking: "0", color: "white" }
  headline: { fontFamily: "Righteous", cqw: 6, weight: 400, lineHeight: 1.05, color: "white" }
  stat:     { fontFamily: "Chango", cqw: 18, weight: 400, lineHeight: 0.9, color: "yellow" }
  body:     { fontFamily: "Poppins", cqw: 3.4, weight: 500, lineHeight: 1.35, color: "white" }
  label:    { fontFamily: "Poppins", cqw: 2.6, weight: 700, tracking: "0.12em", upper: true, color: "yellow" }
  band:     { fontFamily: "Chango", cqw: 7, weight: 400, tracking: "0.18em", upper: true, color: "yellow", opacity: 0.22 }

spacing:
  pad-frame: "6cqw"
  radius-card: "3cqw"
  radius-pill: "999px"
  shadow-offset: "1cqw 1cqw — sombra dura sin blur"
  tilt: "±4deg — los stickers nunca están rectos"

components:
  sticker-card:
    backgroundColor: "{colors.white}"
    border: "0.5cqw solid {colors.ink}"
    rounded: "{spacing.radius-card}"
    shadow: "1cqw 1cqw 0 {colors.maroon}"
    description: "Tarjeta blanca de la web (speakers, boletos). Título en Chango {colors.red} o {colors.ink}, cuerpo Poppins ink. Siempre con tilt."
  time-pill:
    backgroundColor: "{colors.night}"
    border: "0.6cqw solid {colors.pink}"
    rounded: "{spacing.radius-pill}"
    shadow: "0.8cqw 0.8cqw 0 {colors.blue}"
    description: "La píldora 'Octubre 29-30, 2026' del hero: hora en Chango {colors.yellow}, detalle en Poppins blanco. Doble contorno rosa + sombra azul."
  chip:
    backgroundColor: "{colors.white}"
    border: "0.4cqw solid {colors.ink}"
    rounded: "{spacing.radius-pill}"
    description: "Chip de tema ('4 keynotes', 'IA'). Variante roja: fondo {colors.maroon}, texto blanco (KEYNOTE)."
  cta-button:
    backgroundColor: "{colors.red}"
    rounded: "{spacing.radius-pill}"
    shadow: "0.8cqw 0.8cqw 0 {colors.gold}"
    description: "'Comprar boletos': rojo con sombra dorada. Texto Poppins 700 blanco ≥ 4cqw."
  text-band:
    typography: "{typography.band}"
    transform: "rotate(-8deg)"
    description: "Banda de texto repetido 'JSCONF MX 2026 • GDL • OCT 29–30 •' girada, a baja opacidad, que deriva en horizontal. Fondo de las escenas sobre night."
  neon-ring:
    border: "1.2cqw solid {colors.pink}"
    rounded: "50%"
    description: "Anillo rosa del badge del hero. Enmarca una foto circular o sirve de iris en la transición."
  logo:
    asset: "assets/brand/logo/logo-white.svg"
    description: "Logo oficial en blanco. Solo sobre night/ink/blue, ancho ≥ 50cqw en 9:16. No recolorear."

motion:
  energy: alta y festiva — rebote y confeti, pero legible (Energetic con disciplina)
  eases:
    enter: "back.out(1.8)"
    exit: "power2.in"
    move: "sine.inOut"
    stick: "elastic.out(1, 0.55) — SOLO para el golpe del sticker (scale + rotate al pegarse)"
  durations: { fast: 0.25, base: 0.5, slow: 0.9 }
  stagger: "0.07 por palabra; letras del display 0.03 con un pequeño rebote en y"
  entrances: "los stickers se PEGAN: scale 1.35 → 1, rotate ±10° → ±4°, opacity 0 → 1 con stick; las píldoras entran desde abajo (y +60px) con back.out; texto display letra a letra (yPercent 100 → 0, back.out)"
  exits: "se despegan: scale 1 → 0.85 + rotate +6° + opacity → 0 con power2.in en 60% de la duración de entrada"
  pop: "la sombra dura aparece 0.1s después del sticker (0 → shadow-offset, power2.out) — se 'despega' del papel"
  transitions: "iris neón — un círculo night con borde rosa crece desde el centro hasta cubrir el frame (clip-path circle 0% → 150%, 0.7s, power3.inOut) y el corte va en el cierre del iris; entre tomas del mismo capítulo, whip-pan horizontal (x ±100% con blur de movimiento vía skewX 8°, 0.35s, power3.inOut); nunca slant wipe (eso es el-frontend)"
  ambient: "las text-band derivan en horizontal sin parar (x −20% por cada 10s, linear); confeti: 6–10 cuadritos de color (pink/yellow/blue/orange) que caen y giran con posiciones de semilla fija; el anillo rosa respira (scale 1 ↔ 1.03, sine.inOut, 1.2s)"
  pacing: "escenas de 2–4s; cortes en el beat; el sticker de cada capítulo cae en un tiempo fuerte; un respiro de 0.6s sin texto antes del cierre"
---

# JSConf MX

## Overview
La identidad de jsconf.mx 2026: noche azul con un badge de anillo rosa neón, bandas de texto girado
("JSCONF MX 2026 • GDL • OCT 29–30") que flotan de fondo, y una paleta de fiesta mexicana (rojo,
amarillo, rosa, naranja) aplicada a tarjetas tipo sticker con sombra dura de color. Tipografía
gorda y redonda (Chango para display, Righteous para titulares, Poppins para texto).
Se diferencia de `el-frontend` en todo: nada se inclina 20°, todo se PEGA con rebote; las
transiciones son iris circulares y whip-pans, no slant wipes.

## The Frame
- 9:16: zona segura arriba 14% y abajo 20% en reels (12% / 18% en Shorts).
- Capas: footage o suelo night (1) · text-band + confeti a baja opacidad (2, solo sobre suelo
  liso, nunca encima del footage) · stickers, píldoras y titulares (3).
- Sobre footage: los textos van SIEMPRE dentro de un contenedor sólido (sticker-card, time-pill,
  chip). Nunca texto suelto encima del video.
- Un solo acento cálido protagonista por frame (amarillo para el dato O rojo para el título).
- Fuentes: copia las `@font-face` de `assets/brand/fonts.css` dentro del `<style>` del video.

## Motion
- Firma: el sticker que se pega (scale 1.35 → 1 + rotate a ±4° con elastic) y su sombra dura que
  aparece un instante después.
- Los números y las horas cuentan o ruedan en Chango amarillo; las letras del display rebotan.
- Cambio de sección: iris neón con anillo rosa. Dentro de una sección: whip-pan o corte seco en el
  beat.
- Fondo vivo: bandas de texto que derivan y confeti determinista (semilla fija).

## Do / Don't
- ✅ Tilt ±4° en stickers y píldoras. ✅ Sombras duras de color (maroon, blue, gold), sin blur.
- ✅ Amarillo para horas, cifras y el dato. ✅ El logo blanco sobre night.
- ❌ Texto pequeño en rojo o rosa sobre night (usa yellow, sky o blanco). ❌ Sombras con blur o glow.
- ❌ Inclinar a 20° o usar slant wipes (eso es el-frontend). ❌ Usar el badge con fotos de ponentes
  de la web (son personas reales; usa el logo).
