---
version: 1
name: Swiss Kinetic
description: Tipografía suiza en movimiento — papel claro, tinta negra, un rojo señal, grid visible, cortes secos y entradas rápidas con expo.out. Para explicadores, lanzamientos y datos.
unit: the frame — 1920×1080 primary; 9:16 and 1:1 supported
principle: el tipo es la imagen · un rojo por frame · el grid manda

colors:
  paper: "#F2F0EB"
  ink: "#111111"
  red: "#FF3B1F"
  mute: "#6F6D69"
  rule: "#D6D3CC"

typography:
  display:  { fontFamily: "Archivo Black", cqw: 9.5, weight: 400, lineHeight: 0.9, tracking: "-0.03em", color: "ink", upper: true }
  headline: { fontFamily: "Archivo Black", cqw: 5.2, weight: 400, lineHeight: 0.95, tracking: "-0.02em", color: "ink" }
  stat:     { fontFamily: "Archivo Black", cqw: 22, weight: 400, lineHeight: 0.8, tracking: "-0.05em", color: "red" }
  body:     { fontFamily: "IBM Plex Mono", cqw: 1.6, weight: 400, lineHeight: 1.4, color: "ink" }
  label:    { fontFamily: "IBM Plex Mono", cqw: 0.9, weight: 600, tracking: "0.14em", upper: true, color: "mute" }

spacing:
  pad-frame: "4cqw"
  grid: "12 columns, 1.2cqw gutter, hairline rules in {colors.rule}"

components:
  grid-rules:
    stroke: "1px {colors.rule}"
    description: "Retícula visible (columnas + baseline superior). Se dibuja con scaleX/scaleY desde 0 al abrir el video."
  red-block:
    backgroundColor: "{colors.red}"
    description: "Rectángulo sólido que tapa/destapa texto. Es la única forma de color fuerte."
  index-label:
    typography: "{typography.label}"
    description: "Contador de escena '01 / 06' arriba a la izquierda, siempre presente."
  underline-bar:
    backgroundColor: "{colors.red}"
    size: "0.5cqw de alto"
    description: "Barra que subraya la palabra clave; crece con scaleX, transformOrigin left."

motion:
  energy: alta, precisa
  eases:
    enter: "expo.out"
    exit: "power3.in"
    move: "power4.inOut"
    accent: "back.out(1.4) — solo para el stat"
  durations: { fast: 0.25, base: 0.45, slow: 0.9 }
  stagger: "0.04–0.06 por palabra, 0.02 por letra; total < 0.5s"
  entrances: "clip-path inset desde abajo por línea (máscara), yPercent 100 → 0; nunca fade suelto"
  exits: "yPercent 0 → -100 con power3.in, 60% de la duración de la entrada"
  transitions: "hard cut por defecto; red-block wipe (bloque rojo cruza el frame) para cambios de sección; ver hyperframes-animation/transitions/css-cover.md"
  ambient: "ninguno o drift x de 1cqw en el grid; la quietud es parte del estilo"
  pacing: "escenas de 2–4s; corte en el beat; un respiro de 0.6s antes del CTA"
---

# Swiss Kinetic

## Overview
Póster tipográfico internacional que se mueve. Las palabras son el elemento visual principal: enormes,
pegadas al grid, recortadas por máscaras. Un único rojo señala lo importante. Nada de sombras, degradados,
esquinas redondeadas ni iconos decorativos.

## The Frame
- Contenido anclado a la izquierda y arriba; nunca centrado-flotando.
- Cada frame tiene: grid de fondo (capa 1), tipo display (capa 2), label/índice + barra roja (capa 3).
- 40–55% de espacio negativo. Un solo momento display por frame.
- En 9:16 el display baja a 12cqw y las líneas se apilan de 1–2 palabras.

## Motion
- Entradas por máscara: cada línea en un contenedor `overflow:hidden`, el texto sube `yPercent:100 → 0`.
- La palabra clave entra 0.1s después del resto y recibe la `underline-bar`.
- Los números cuentan (count-up) en 0.8s con `power4.out` y redondeo entero.
- Cambio de sección: `red-block` cruza el frame de izquierda a derecha (0.5s `power4.inOut`), la escena nueva ya está debajo.

## Do / Don't
- ✅ Recortar palabras contra el borde del frame. ✅ Cortes secos. ✅ Mayúsculas en display.
- ❌ Fades suaves. ❌ Más de un rojo visible a la vez. ❌ Iconos, emojis, sombras, radios.
