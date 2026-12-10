---
version: 1
name: Noticias · ElFrontend Web
description: Identidad actual de elfrontend.com: marfil, coral, bento y Bricolage Grotesque.
unit: the frame — 1080×1920, 30 fps
principle: una noticia · un hecho protagonista · tiempo para entenderlo
colors:
  background: "#F3F3EF"
  foreground: "#121316"
  accent: "#A8350E"
  surface: "#FFFFFF"
  muted: "#575C66"
typography:
  display: { fontFamily: "Bricolage Grotesque", cqw: 10.0, weight: 800, lineHeight: 1.0 }
  body: { fontFamily: "Geist", cqw: 4.0, weight: 500, lineHeight: 1.3 }
  label: { fontFamily: "Geist Mono", cqw: 2.5, weight: 400, tracking: "0.08em" }
spacing:
  pad-frame: "72px"
  safe-top: "270px"
  safe-bottom: "384px"
components:
  headline: "Titular de 3–7 palabras; anclado a la composición."
  evidence: "Tarjetas de puntaje y barras horizontales sobre una escala común por unidad."
  source: "Artificial Analysis · 24 nov 2026; CursorBench 4.1. Fuente y ajuste de razonamiento en zona segura."
  captions: "Subtítulos completos, máximo dos líneas, sincronizados con el audio original."
motion:
  energy: "cercana y editorial"
  eases: { enter: "expo.out", exit: "power2.in", move: "power2.inOut", accent: "expo.out" }
  durations: { fast: 0.2, base: 0.4, slow: 0.8 }
  stagger: "0.06 por tarjeta"
  entrances: "tarjetas suben 36px y encajan; sin inclinaciones ni perspectiva"
  exits: "el dato se retira dentro de su tarjeta; el contenedor persiste"
  transitions: "card morph anchor; paneles bento que se encajan"
  ambient: "sin deriva decorativa; barra de lectura continua"
  pacing: "Apertura con dos tarjetas de puntaje. El contenido cambia de puntaje a tiempo y costo al ritmo de la locución."
---

# Noticias · ElFrontend Web

## Overview
Marfil, coral, bento y Bricolage Grotesque de El Frontend. La comparación se entiende con tarjetas alineadas y una sola unidad dominante por escena.

## The Frame
Tres capas: fondo, noticia y acentos. Todo el texto importante entre y=270 e y=1536. La geometría cambia con el estilo; se conserva el contenido y la narración.

## Motion
Cercana y editorial. Card morph anchor; paneles bento que se encajan. El texto que ya está en lectura permanece quieto.

## Do / Don't
- Usar la paleta y las fuentes declaradas; assets locales y timeline determinista.
- Mantener visibles el ajuste de razonamiento y la tarifa estándar de Carbon en la comparación de costo.
- Dibujar las barras desde cero. Alinear sus etiquetas en columnas y mantener los valores visibles durante la lectura.

Fuente visual: https://www.elfrontend.com/, consultada el 16 de noviembre de 2026. Tokens extraídos de `.v4`: #F3F3EF, #FFFFFF, #ECECE6, #DCDCD4, #121316, #575C66, #FF6A3D, #140803, #A8350E. Tipos Bricolage Grotesque y Geist; tarjetas de radio amplio y marca elfrontend con punto coral.
