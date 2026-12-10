---
version: 1
name: Warm Film
description: Documental cálido — crema con grano, serif editorial, ámbar y salvia, disoluciones lentas y movimiento de cámara suave. Para historias, marca personal y narración.
unit: the frame — 1920×1080 primary; 1:1 and 9:16 supported
principle: respira · la cámara se mueve, el texto se posa · calidez antes que impacto

colors:
  cream: "#EFE6D6"
  paper: "#F7F1E6"
  ink: "#2A211B"
  amber: "#D9822B"
  sage: "#7D8B6A"
  dust: "#A3968A"

typography:
  display:  { fontFamily: "Fraunces", cqw: 7.5, weight: 400, lineHeight: 1.0, tracking: "-0.02em", color: "ink", italicAccent: true }
  headline: { fontFamily: "Fraunces", cqw: 4.2, weight: 400, lineHeight: 1.1, color: "ink" }
  stat:     { fontFamily: "Fraunces", cqw: 16, weight: 300, lineHeight: 0.9, color: "amber" }
  body:     { fontFamily: "Montserrat", cqw: 1.5, weight: 400, lineHeight: 1.6, color: "ink" }
  label:    { fontFamily: "Montserrat", cqw: 0.85, weight: 600, tracking: "0.22em", upper: true, color: "dust" }

spacing:
  pad-frame: "6cqw"

components:
  film-grain:
    description: "SVG feTurbulence con seed fijo sobre todo el frame, opacidad 0.08, mix-blend multiply. El seed cambia por frame de forma determinista (floor(t*12)) para grano vivo."
  vignette:
    background: "radial-gradient(ellipse at center, transparent 55%, rgba(42,33,27,.22))"
  italic-accent:
    description: "La palabra emocional del titular en Fraunces itálica y color {colors.amber}."
  hairline:
    stroke: "1px {colors.ink} al 30%"
    description: "Línea fina bajo labels; se dibuja de izquierda a derecha."

motion:
  energy: baja, cinematográfica
  eases:
    enter: "power2.out"
    exit: "sine.in"
    move: "sine.inOut"
    camera: "none (lineal) para Ken Burns largos"
  durations: { fast: 0.5, base: 0.9, slow: 1.8 }
  stagger: "0.12 por línea; palabras con opacity + blur 6px → 0"
  entrances: "opacity 0 → 1 con blur 8px → 0 y y: 1cqh → 0; imágenes con scale 1.08 → 1"
  exits: "opacity → 0 con sine.in, nunca hacia un lado"
  transitions: "slow dissolve / focus pull / light leak (css-dissolve.md, css-light.md); color dip a crema entre capítulos"
  ambient: "Ken Burns continuo (scale 1 → 1.06 durante toda la escena) en fondos e imágenes"
  pacing: "escenas de 4–7s; deja 1s de silencio visual tras cada idea fuerte"
---

# Warm Film

## Overview
Película de 16mm, revista de viajes, documental de autor. Todo respira: el texto se posa en lugar de
entrar, la cámara se desplaza despacio y las escenas se disuelven unas en otras. El ámbar marca la
emoción; la salvia, lo secundario.

## The Frame
- Composición asimétrica: titular abajo-izquierda, imagen o forma grande a la derecha.
- Capas: crema/imagen con Ken Burns (1), titular + body (2), grano + viñeta (3, siempre).
- 50–60% de espacio negativo.

## Motion
- Nunca más de 2 elementos entrando a la vez.
- Los titulares se revelan por línea; la palabra emocional llega última, en itálica ámbar.
- Entre capítulos: color dip a `cream` de 0.6s.

## Do / Don't
- ✅ Itálicas como acento. ✅ Silencio visual. ✅ Grano siempre presente.
- ❌ Cortes secos (salvo un único golpe dramático). ❌ back/elastic eases. ❌ Colores saturados fríos.
