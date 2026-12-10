---
version: 1
name: Neon Night
description: Short-form nocturno — fondo casi negro, cian y magenta con glow, tipo condensado gigante, cortes en el beat y glitch. Para reels/TikTok, hype y tech.
unit: the frame — 1080×1920 primary (9:16); 16:9 supported
principle: energía en el beat · glow solo en lo que importa · fondo nunca vacío

colors:
  night: "#07070B"
  surface: "#12121A"
  cyan: "#3CF2FF"
  magenta: "#FF2E88"
  text: "#F4F4F8"
  dim: "#6B6B80"

typography:
  display:  { fontFamily: "League Gothic", cqw: 26, weight: 400, lineHeight: 0.85, tracking: "0.01em", color: "text", upper: true }
  headline: { fontFamily: "League Gothic", cqw: 14, weight: 400, lineHeight: 0.9, color: "text", upper: true }
  stat:     { fontFamily: "League Gothic", cqw: 40, weight: 400, lineHeight: 0.8, color: "cyan" }
  body:     { fontFamily: "Montserrat", cqw: 3.6, weight: 600, lineHeight: 1.25, color: "text" }
  label:    { fontFamily: "JetBrains Mono", cqw: 2.2, weight: 500, tracking: "0.12em", upper: true, color: "dim" }

spacing:
  pad-frame: "6cqw"
  safe-area: "top 12%, bottom 18% libres para UI de la red social"

components:
  glow-text:
    shadow: "0 0 0.6cqw {colors.cyan}, 0 0 2.4cqw rgba(60,242,255,.45)"
    description: "Solo en la palabra clave o el stat. Máximo uno por frame."
  scanlines:
    background: "repeating-linear-gradient(0deg, rgba(255,255,255,.03) 0 2px, transparent 2px 4px)"
    description: "Capa fija encima de todo, opacidad constante."
  radial-bloom:
    background: "radial-gradient(circle at 70% 30%, rgba(255,46,136,.28), transparent 60%)"
    description: "Fondo; se desplaza lento como ambient."
  caption-pill:
    backgroundColor: "{colors.surface}"
    border: "2px solid {colors.magenta}"
    rounded: "999px"
    description: "Subtítulos palabra-a-palabra; la palabra activa en {colors.cyan}."

motion:
  energy: muy alta, rítmica
  eases:
    enter: "power4.out"
    exit: "power2.in"
    punch: "back.out(2.2) — escala 1.15 → 1 en golpes"
    move: "expo.inOut"
  durations: { fast: 0.15, base: 0.3, slow: 0.6 }
  stagger: "0.03 por palabra; las palabras golpean en el beat si hay música (hyperframes beats)"
  entrances: "scale 1.3 → 1 + blur 12px → 0 en 0.2s; o slam desde y:-40% con back.out"
  exits: "corte seco o glitch de 0.12s (desplazamiento RGB)"
  transitions: "glitch / chromatic aberration (css-distortion.md) y zoom through (css-scale.md); nunca crossfade"
  ambient: "radial-bloom deriva + leve camera shake determinista (seeded) de 0.3cqw en golpes"
  pacing: "escenas de 0.8–2s; hook visual antes de 0.5s; corte cada 1–1.5s"
---

# Neon Night

## Overview
Ciudad de noche, pantalla de arcade, estética de clip de música. Tipo condensado enorme que llena el
ancho, dos neones (cian = información, magenta = emoción) y un fondo que siempre tiene textura
(bloom + scanlines). Pensado para retención en 9:16.

## The Frame
- Respeta el safe-area de redes (arriba 12%, abajo 18%).
- Display ocupa 80–95% del ancho. Una idea por frame.
- Capas: bloom/scanlines (1), tipo (2), labels + caption-pill (3).

## Motion
- Hook en los primeros 0.5s: palabra slam + flash de 2 frames.
- Si hay música: `npx hyperframes beats` y alinea cada corte a un beat.
- Glow pulsa (opacity 0.7 ↔ 1) solo en la palabra clave, con `sine.inOut` y yoyo.
- Aleatoriedad SOLO con PRNG con semilla (mulberry32) — nunca `Math.random()`.

## Do / Don't
- ✅ Cortes rápidos. ✅ Subtítulos palabra a palabra. ✅ Números gigantes.
- ❌ Crossfades. ❌ Más de un glow por frame. ❌ Fondo negro plano sin textura.
