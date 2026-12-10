---
version: 1
name: Anthropic Editorial
description: Marfil, terracota y tinta con tipografía editorial. Los diagramas se leen de arriba abajo y cambian de estado con disoluciones breves.
unit: fotograma vertical de 1080 × 1920
principle: cada cambio de estado tiene una causa visible

colors:
  paper: "#FAF9F5"
  ink: "#141413"
  surface: "#E8E6DC"
  rule: "#B0AEA5"
  accent: "#D97757"
  accentText: "#863B28"
  successText: "#365238"

typography:
  display: { fontFamily: "Poppins", cqw: 9.6, weight: 700, lineHeight: 1.02, tracking: "-0.045em", color: "ink" }
  headline: { fontFamily: "Poppins", cqw: 6.8, weight: 700, lineHeight: 1.08, tracking: "-0.04em", color: "ink" }
  body: { fontFamily: "Lora", cqw: 4.4, weight: 400, lineHeight: 1.23, color: "ink" }
  label: { fontFamily: "Poppins", cqw: 2.9, weight: 700, lineHeight: 1.2, color: "accentText" }
  code: { fontFamily: "IBM Plex Mono", cqw: 3.4, weight: 600, lineHeight: 1.25, color: "ink" }
  captions: { fontFamily: "Poppins", cqw: 4.2, weight: 700, lineHeight: 1.15, color: "paper" }

spacing:
  left: "7cqw"
  right: "15cqw"
  safe-top: "14%"
  safe-bottom: "20%"
  caption-width: "77cqw"

components:
  evidence-card:
    backgroundColor: "{colors.surface}"
    borderRadius: "2.4cqw"
    description: "Diagrama editorial con una línea técnica legible y una descripción breve en español."
  step-line:
    stroke: "3px {colors.rule}"
    description: "Conecta los estados de arriba abajo y se dibuja al narrar cada avance."
  decision-mark:
    backgroundColor: "{colors.accent}"
    description: "Punto o pastilla de terracota junto al estado activo, con texto oscuro si va dentro."
  caption-band:
    backgroundColor: "{colors.ink}"
    description: "Subtítulos por frase en hasta dos líneas. Se sitúan por encima de la interfaz de la plataforma."

motion:
  energy: editorial, serena y precisa
  eases:
    enter: "power2.out"
    exit: "power2.in"
    move: "power2.inOut"
    accent: "power2.out"
  durations: { fast: 0.18, base: 0.36, slow: 0.72 }
  stagger: "0.09s entre partes de la misma revelación"
  entrances: "Desplazamiento de 22px y opacidad en titulares. Los diagramas revelan primero la línea y luego el estado."
  exits: "Disolución en el mismo eje con un recorrido máximo de 10px."
  transitions: "Disolución de 0.36s a través del fondo marfil. Véase hyperframes-animation/transitions/css-dissolve.md."
  ambient: "Fondo estable. Los puntos de estado se desplazan solo cuando cambia el resultado."
  pacing: "Gancho inmediato. Los diagramas cambian al avanzar la narración y quedan quietos durante la lectura."
---

# Anthropic Editorial

## Overview

Pieza editorial para El Frontend, inspirada en la paleta y tipografía de Anthropic. Los titulares presentan la pregunta y los diagramas explican las decisiones del repositorio.

## The Frame

- Marfil constante, texto carbón y terracota para el estado activo.
- Titulares Poppins y apoyo Lora. Los nombres de archivo y encabezados HTTP van en IBM Plex Mono.
- Una acción por plano, alineada a la izquierda, con margen para los controles laterales de Shorts y Reels.
- Fondo, diagrama y énfasis de estado componen las tres capas. Los subtítulos ocupan una banda inferior con su propio espacio.

## Motion

- El titular se posa en 0.36s. Cada paso del diagrama se revela cuando se menciona en la locución.
- La línea del flujo conserva posición entre estados. Los bloques disuelven su contenido sin desplazar lo que ya se está leyendo.
- Los estados finales se sostienen antes del cambio de escena.

## Do / Don't

- Usar términos del producto, texto de alto contraste y suficiente tiempo para leer cada ejemplo.
- Evitar animaciones continuas, interfaces densas y acabados que parezcan publicidad oficial.
