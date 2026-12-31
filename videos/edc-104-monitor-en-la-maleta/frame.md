---
version: 2
name: ElFrontend · Encuentro de Desarrolladores Cubanos 2026
description: Identidad de ElFrontend desde diciembre de 2026. Isotipo naranja y blanco, Inter, carbón y placas de vidrio claro para tomas reales.
unit: the frame — 1080×1920 a 30 fps, adaptable a 16:9
principle: protagonismo de la toma real, una idea y un único acento naranja
brandAssets: "assets/brand/ — fonts.css, fonts/ y logo/ElFrontend-logo.svg"

colors:
  carbonEncuentro: "#101012"
  panelEncuentro: "#1A1A1D"
  naranjaEncuentro: "#FF6B21"
  crema: "#FFEDD2"
  textoEncuentro: "#F8F5EF"
  bordeEncuentro: "#323236"
  naranja: "#FC5F01"
  blanco: "#FFFFFF"
  carbon: "#101114"
  grafito: "#1B1E24"
  gris: "#B9BCC4"
  pizarra: "#4E5560"
  negro: "#000000"
  vidrioClaro: "#F7F9FC"
  vidrioBase: "#EBEEF2"

typography:
  titularEncuentro: { fontFamily: "Barlow Condensed", weight: 700, lineHeight: 0.92 }
  subtitulos: { fontFamily: "Space Grotesk", weight: 700, lineHeight: 1.12 }
  etiqueta: { fontFamily: "DM Mono", weight: 400, lineHeight: 1.2 }
  display: { fontFamily: "Inter", weight: 700, cqw: 11.1, lineHeight: 1.12, tracking: "-0.05em" }
  headline: { fontFamily: "Inter", weight: 700, cqw: 6.85, lineHeight: 1.15, tracking: "-0.045em" }
  label: { fontFamily: "Inter", weight: 700, cqw: 6.25, lineHeight: 1.18, tracking: "-0.035em" }
  body: { fontFamily: "Inter", weight: 400, cqw: 3.8, lineHeight: 1.25, tracking: "-0.025em" }
  code: { fontFamily: "JetBrains Mono", weight: 400, cqw: 3.5, lineHeight: 1.25 }

spacing:
  pad-frame: "72px"
  safe-top: "270px"
  safe-bottom: "384px"
  safe-right: "162px"
  unit: "8px"

components:
  isotipo: "SVG maestro completo, sobre fondo estable. Su huella visible ocupa el 65,2 % del ancho del lienzo cuadrado."
  rotulo: "Vidrio claro con borde de 3 px y radio de 32 px. Texto carbón y trazo horizontal naranja de 64 × 8 px."
  portada: "Placa de 840 px, radio de 40 px, entradilla y titular grande debajo."
  intertitulo: "Dos líneas centradas sobre negro o carbón. Una blanca y una naranja."
  firma: "Isotipo en el centro sobre carbón. Se puede usar una capa tenue de fondo si el encargo pide una marca de agua."

motion:
  energy: "Precisa y ágil. Los gestos mandan el ritmo."
  eases: { enter: "power3.out", exit: "power2.in", move: "sine.inOut", accent: "expo.out" }
  durations: { fast: 0.18, base: 0.36, slow: 0.72 }
  stagger: "0.06 s por línea"
  entrances: "La placa sube 32 px y se asienta. El trazo naranja crece desde su extremo izquierdo y el titular sube tras una máscara."
  exits: "El rótulo baja 20 px y se desvanece en 0.18 s."
  transitions: "Hard cut a la acción o al intertítulo. Cortar entre gestos afines."
  ambient: "Reencuadre suave solo del metraje cuando lo requiera la toma. El texto permanece fijo durante la lectura."
  pacing: "Titular completo en el primer segundo. Cortes por frase. Mantener 0,36 s de lectura tras el movimiento."
  zoom: "Una apertura de 0,72 s con sine.inOut. Volver al gesto por corte."
---

# ElFrontend · Identidad naranja

## Overview
La fuente de marca es el manual de identidad visual de diciembre de 2026 y el paquete ElFrontend-Reels-v2. El símbolo oficial usa naranja y blanco. La tipografía y los colores de apoyo siguen las propuestas del manual. Las fuentes locales proceden del HTML editable.

## The Frame
En una toma vertical, anclar las placas cerca del borde inferior de la zona segura. Dejar libres el rostro y las manos. Si el plano requiere desplazar el texto, comprobar primero el recorrido completo. El paquete usa una placa clara de borde redondeado sobre la toma y una marca naranja corta por encima del titular.

## Motion
El gesto de cámara termina antes del corte. La placa y su texto mantienen el tamaño aunque cambie la escala del vídeo. Dejar que el último plano se lea hasta el último fotograma.

## Do / Don't
- Conservar ambos trazados del maestro juntos. Mantener su proporción y su inclinación original. Reservar alrededor del isotipo principal un cuarto de la altura visible.
- Colocar el texto carbón sobre vidrio claro o naranja. Usar el blanco y el naranja sobre carbón.
- Evitar el texto blanco sobre naranja, los efectos en el isotipo, los cortes del triángulo y las rotaciones del símbolo.

## Aplicación al Encuentro

Se adopta el estilo de `../reel-encuentro-desarrolladores-2026/frame.md` para los titulares en Barlow Condensed, la sala en carbón, los acentos naranja y crema y las etiquetas en DM Mono. Usar el arte de La Habana en `assets/art/havana.webp` al pie. El logotipo maestro y la placa clara en Inter se rigen por ElFrontend. Mantener el isotipo intacto.

Área útil de x=72 a 918 y de y=270 a 1536. Ventanas con radio de 28 a 36 px y borde crema fino. Usar Space Grotesk para subtítulos, dos líneas como máximo bajo la toma. Omitir el subtítulo cuando repite el rótulo. El cambio de escala afecta solo a la toma. Mantener los textos estables durante la lectura.
