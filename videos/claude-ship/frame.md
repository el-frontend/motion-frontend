---
version: 1
name: Anthropic Editorial
description: Presentación con fondos marfil, terracota y carbón. Un panel de PR cambia de estado durante la narración.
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
  sage: "#D8E3CD"
  successPanel: "#294132"
  successLine: "#77936E"
  charcoal: "#242421"
  graphite: "#33332E"
  panelBorder: "#45453C"
  alertPanel: "#56352F"
  alertFocus: "#743E34"

typography:
  display: { fontFamily: "Poppins", cqw: 9.6, weight: 700, lineHeight: 1.02, tracking: "-0.045em", color: "ink" }
  headline: { fontFamily: "Poppins", cqw: 6.8, weight: 700, lineHeight: 1.08, tracking: "-0.04em", color: "ink" }
  body: { fontFamily: "Lora", cqw: 4.4, weight: 400, lineHeight: 1.23, color: "ink" }
  label: { fontFamily: "Poppins", cqw: 2.9, weight: 700, lineHeight: 1.2, color: "accentText" }
  code: { fontFamily: "IBM Plex Mono", cqw: 3.4, weight: 600, lineHeight: 1.25, color: "ink" }
  captions: { fontFamily: "Poppins", cqw: 4.2, weight: 700, lineHeight: 1.15, color: "paper" }

spacing:
  left: "7cqw"
  right: "12cqw"
  safe-top: "14%"
  safe-bottom: "20%"
  caption-width: "77cqw"

components:
  evidence-card:
    backgroundColor: "{colors.surface}"
    borderRadius: "2.4cqw"
    description: "Panel de PR de bordes amplios, con eventos, resultados y detalles técnicos en español."
  step-line:
    stroke: "3px {colors.rule}"
    description: "Une lo que responde la API, cuándo llama el cliente y las rutas de aprobación."
  decision-mark:
    backgroundColor: "{colors.accent}"
    description: "Punto o pastilla de terracota junto al estado activo, con texto oscuro si va dentro."
  caption-band:
    backgroundColor: "{colors.ink}"
    description: "Subtítulos por frase en hasta dos líneas. Se sitúan por encima de la interfaz de la plataforma."

motion:
  energy: presentación ágil y precisa
  eases:
    enter: "power3.out"
    exit: "power2.in"
    move: "power2.inOut"
    accent: "power2.out"
  durations: { fast: 0.18, base: 0.34, slow: 0.92 }
  stagger: "El cambio de cada estado lo marca la palabra que lo presenta."
  entrances: "Desplazamientos de 16–42px y opacidad. Las líneas muestran hacia dónde avanza cada acción."
  exits: "El encabezado de apertura se retira 23px al presentar Claude Ship."
  transitions: "Cortes por continuidad del panel en los cambios de agente. Cada cambio de fondo señala una función."
  ambient: "Formas de fondo estables. Los puntos se mueven para mostrar una acción concreta."
  pacing: "Abrir con un PR y los problemas que se acumulan. Sostener el antes y el después del reintento y los resultados de la política."
---

# Anthropic Editorial

## Overview

Presentación para El Frontend, inspirada en la paleta y tipografía de Anthropic. Las escenas muestran en orden qué detiene un PR y qué tarea cubre cada agente.

## The Frame

- Marfil para el PR y la política, carbón para los eventos técnicos y terracota para la corrección. Salvia para una comprobación que pasa o una aprobación permitida.
- Titulares Poppins y apoyo Lora. Los nombres de archivo y encabezados HTTP van en IBM Plex Mono.
- Una acción por plano, alineada a la izquierda, con margen para los controles laterales de Shorts y Reels.
- Fondo, diagrama y énfasis de estado componen las tres capas. Los subtítulos ocupan una banda inferior con su propio espacio.

## Motion

- El titular se posa en 0.34s. Los paneles se completan con los disparadores de la locución.
- La petición inmediata entra pegada a la respuesta de la API. El reintento corregido solo aparece al completarse el recorrido de la pausa.
- Las rutas de documentación y facturación se abren por separado con sus condiciones a la vista.

## Do / Don't

- Usar términos del producto, texto de alto contraste y suficiente tiempo para leer cada ejemplo.
- Evitar animaciones continuas, interfaces densas y acabados que parezcan publicidad oficial.
