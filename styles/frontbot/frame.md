---
version: 1
name: Frontbot
description: Producto Frontbot — casi negro, rosa #F2A3C9, ventanas de la app que flotan en perspectiva y se enderezan, la mascota rebota, cursor y clics. Para demos y presentaciones de la app.
unit: the frame — 1920×1080 primary; 9:16 supported (ventanas apiladas)
principle: la app es la protagonista · el rosa es la acción · nada se publica sin tu clic
brandAssets: "assets/brand/logo/mascot.png — cabeza de la mascota (PNG con transparencia, 512×412). Usar entera, nunca recortada ni teñida."

colors:
  ink: "#0B0B0C"       # fondo (Theme.background de la app)
  panel: "#111113"     # ventanas / tarjetas (Theme.surface)
  raised: "#18181B"    # chips, burbujas del usuario (Theme.raised)
  line: "#232326"      # bordes 1px (Theme.border)
  text: "#ECECEE"
  soft: "#B4B4BA"      # texto secundario
  mute: "#8B8B92"      # labels (5.9:1 sobre ink)
  pink: "#F2A3C9"      # acento de marca: acción, palabra clave, cursor-clic (11:1 sobre ink)
  on-pink: "#1A0F15"
  draft: "#F5B454"     # estados de post — solo dentro de la UI
  approved: "#5FD08A"
  inflight: "#6AA7FF"
  published: "#B58CFF"

typography:
  display:  { fontFamily: "Montserrat", cqw: 7.2, weight: 900, lineHeight: 0.95, tracking: "-0.035em", color: "text" }
  headline: { fontFamily: "Montserrat", cqw: 4.2, weight: 900, lineHeight: 1.0, tracking: "-0.025em", color: "text" }
  body:     { fontFamily: "Montserrat", cqw: 1.6, weight: 400, lineHeight: 1.45, color: "soft" }
  ui:       { fontFamily: "Montserrat", cqw: 0.95, weight: 400, lineHeight: 1.4, color: "text", note: "texto dentro de las ventanas de la app; mínimo 18px" }
  label:    { fontFamily: "JetBrains Mono", cqw: 0.9, weight: 700, tracking: "0.14em", upper: true, color: "mute" }

spacing:
  pad-frame: "5cqw"
  radius-window: "1.1cqw"
  radius-chip: "0.6cqw"

components:
  app-window:
    backgroundColor: "{colors.panel}"
    border: "1px {colors.line}"
    rounded: "{spacing.radius-window}"
    shadow: "0 4cqw 8cqw rgba(0,0,0,.55) — la única sombra; suave, sin color"
    description: "Recreación de una pantalla de la app (sidebar #0F0F11 + contenido). Tres semáforos grises arriba a la izquierda. Es el héroe de casi todas las escenas."
  pink-word:
    color: "{colors.pink}"
    description: "Una palabra clave por titular va en rosa. Nunca dos."
  status-chip:
    rounded: "999px"
    description: "Píldora con punto + texto (Borrador ámbar, Aprobado verde, Programado azul, Publicado violeta), fondo del color al 12%."
  cursor:
    description: "Flecha macOS blanca con borde negro. Al hacer clic: escala 0.85 y un anillo rosa que se expande (0 → 3cqw, opacidad 0.8 → 0)."
  mascot:
    block: "assets/brand/logo/mascot.png"
    description: "Aparece en apertura, cierre y como 'el agente piensa'. Siempre con bob ambiental."
  scene-label:
    typography: "{typography.label}"
    description: "Etiqueta tipo '02 · CHAT' arriba a la izquierda con un punto rosa delante."

motion:
  energy: media, amable y precisa (producto Apple-like con un toque juguetón)
  eases:
    enter: "power3.out"
    exit: "power2.in"
    move: "power2.inOut"
    accent: "back.out(1.7) — chips, burbujas y la mascota"
    settle: "expo.out — la ventana que se endereza desde la perspectiva"
  durations: { fast: 0.3, base: 0.6, slow: 1.2 }
  stagger: "0.08 por elemento de UI (filas, burbujas, chips); 0.03 por palabra en titulares"
  entrances: "ventanas: rotateX 18° + y 8cqh + opacidad 0 → plano en 1.2s expo.out (perspective 1800px). Titulares: palabra a palabra y 40% → 0 con blur 8px → 0. Chips/burbujas: scale 0.6 → 1 back.out"
  exits: "la escena entera hace scale 1 → 0.94 y blur 0 → 10px en 0.5s power2.in mientras entra la siguiente"
  transitions: "blur crossfade (css-blur) entre escenas; zoom-through (css-scale) al entrar en una ventana para mostrar un detalle; whip pan horizontal solo en la escena de recorrido por funciones"
  ambient: "mascota: bob y ±0.8cqh sine.inOut 1.6s yoyo; ventanas: drift rotateY ±2° muy lento; glow rosa radial (8% opacidad) detrás del héroe que respira"
  pacing: "escenas de 6–12s pegadas a la voz; cada escena build/breathe/resolve; un respiro de 0.8s con la mascota antes del cierre"
---

# Frontbot

## Overview
El video se siente como la propia app: fondo casi negro, ventanas oscuras con bordes finos y un único
rosa que marca lo que importa. Las pantallas de la app flotan en perspectiva y se enderezan como si
alguien las pusiera delante de la cámara. La mascota aporta el toque humano y juguetón.

## The Frame
- Capa 1: ink + glow rosa radial muy tenue detrás del héroe.
- Capa 2: una app-window (o dos como mucho) ocupando 55–70% del ancho.
- Capa 3: titular corto a un lado (izquierda en 16:9) + scene-label; cursor cuando hay interacción.
- Texto en pantalla corto: el titular resume lo que dice la voz, no lo repite.

## Motion
- Las ventanas siempre entran en perspectiva y se asientan (settle); dentro, la UI se construye con stagger.
- El cursor se mueve con power2.inOut y hace clic con anillo rosa; el elemento clicado reacciona (scale 0.96 → 1).
- Mensajes del chat: burbuja con back.out; el texto del agente se escribe por líneas (typewriter por bloques, no por letra).
- Entre escenas: blur crossfade; para mostrar un detalle de la UI, zoom-through hacia ese punto.

## Do / Don't
- ✅ La UI recreada con los colores exactos de la app. ✅ Un rosa por frame. ✅ La mascota en apertura y cierre.
- ❌ Inventar funciones que la app no tiene. ❌ Degradados de colores, neones, glitch. ❌ Más de una sombra. ❌ Texto de UI menor de 18px.
