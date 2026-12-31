---
version: 1
name: Contraluz
description: Retrato vertical con títulos detrás de la silueta, subtítulos al pecho y zooms por corte. Conserva la luz de la toma.
unit: "1080 × 1920 · 9:16 · 30 fps"
principle: "La voz marca el corte. El título ocupa la pared y la persona se mueve por delante."
colors:
  ivory: "#FFF9F2"
  white: "#FFFDFC"
  shadow: "#160F10"
  umber: "#553F38"
  amber: "#72452C"
  black: "#100B0C"
  paper: "#FCFBF8"
  brandPaper: "#FFFFFF"
typography:
  display: { fontFamily: "Instrument Serif", style: "italic", weight: 400, cqw: 29, lineHeight: 0.94, tracking: "-0.045em", color: "ivory" }
  stat: { fontFamily: "Instrument Serif", style: "italic", weight: 400, cqw: 32, lineHeight: 0.95, tracking: "-0.04em", color: "ivory" }
  keyword: { fontFamily: "Geist", weight: 800, cqw: 17.5, lineHeight: 0.98, tracking: "-0.07em", color: "white" }
  aside: { fontFamily: "Geist", weight: 800, cqw: 8, lineHeight: 1, tracking: "-0.055em", color: "white" }
  caption: { fontFamily: "Geist", weight: 750, cqw: 6.45, lineHeight: 1.06, tracking: "-0.05em", color: "white" }
  diagram: { fontFamily: "Geist", weight: 750, cqw: 7.3, lineHeight: 1, tracking: "-0.05em", color: "shadow" }
  brand: { fontFamily: "Space Grotesk", weight: 700, cqw: 6.5, lineHeight: 1, tracking: "-0.05em", color: "shadow" }
spacing:
  pad-frame: "7cqw"
  safe-y: "14%–80%"
  title-width: "64% base · hasta 84% según la palabra"
  axis: "50% de la altura, admitiendo 50–57% para salvar labios, micrófono y manos"
components:
  telon: { description: "Conservar la luz del fondo, la ropa y la piel. Dar contraste únicamente a las letras." }
  marcas: { backgroundColor: "{colors.brandPaper}", typography: "{typography.brand}", description: "Usar archivos oficiales. Respetar proporciones y colores. Añadir el nombre solo si el archivo es un símbolo suelto." }
  rotulo: { typography: "{typography.display}", description: "Cruzar la parte inferior de una o dos letras con la coronilla. Dos fragmentos laterales pueden completar la frase." }
  contraste: { typography: "{typography.keyword}", description: "Una palabra de acción detrás de la persona. Suprimir el subtítulo si se está leyendo esa palabra." }
  cifra: { typography: "{typography.stat}", description: "Número a un lado y sustantivo al otro. Situar ambos fuera del barrido de la cabeza." }
  voz: { typography: "{typography.caption}", description: "Un grupo de 1–3 palabras, sin caja, eje horizontal fijo. Sombra difusa en planos claros." }
  doble: { backgroundColor: "{colors.paper}", description: "Explicación gráfica arriba 47.2%, franja oscura central 5.6%, retrato abajo 47.2%. La letra queda en la franja." }
motion:
  energy: "Ágil en la dicción, contenida en el retrato. Máxima intensidad en el cambio de idea."
  eases: { enter: "power3.out", exit: "power2.in", move: "power2.out", accent: "expo.out" }
  durations: { fast: 0.1, base: 0.3, slow: 1.5 }
  stagger: "0.10 s si hay dos apoyos. Para cifra y unidad manda la sílaba de entrada."
  entrances: "Corte para voz. El título sube 2.4cqw desde desenfoque de 0.65cqw y opacidad 0, nítido a 0.30 s. La cifra llega primero."
  exits: "Cortar al relevo de voz. Retirar el rótulo en 0.10 s si se mantiene el plano."
  transitions: "Corte directo entre ideas. Zoom por corte al 120% para acentos. Regreso al plano abierto en 1,50 s. Sin destellos."
  ambient: "Gesto real como movimiento continuo. La luz base y la posición del subtítulo quedan fijas."
  pacing: "Voz en unidades de 0.20–0.55 s. Mantener el titular de apertura 3–5 s. Alternar cambios de sección con pausas visuales. Diagrama durante una explicación completa."
---

# Contraluz

## Overview
La persona habla a cámara y las palabras parecen pintadas en la habitación. La serif inclinada
introduce una idea, la grotesca señala una acción y la línea pequeña recoge el habla. Las dos
fuentes locales y sus licencias viajan en `assets/`. Son aproximaciones ópticas a la referencia.
Los nombres junto a símbolos de patrocinadores siguen la identidad del evento. En el sorteo,
Space Grotesk 700 y su licencia están junto a los archivos oficiales en `assets/marcas/`.

## The Frame
- Medir la silueta **en movimiento**. Por debajo del texto queda el espacio real, por encima la
  coronilla, las manos o el objeto que cruza. La cara nunca lleva letras. Aplicar el mismo recorte,
  desplazamiento y zoom a vídeo, título y máscara. El subtítulo pertenece al visor y queda inmóvil.
- Arranque de revista, título grande detrás de la cabeza y calificadores cortos a izquierda y derecha.
  Si el título es largo, reducirlo hasta caber o elegir otra palabra de la voz. Ocultar solo el borde
  inferior de los glifos. Nunca ocultar dígitos, nombres, tildes ni unidades.
- En la referencia, la luz lateral y el perfil ámbar corresponden al rodaje. Con una toma ya
  grabada, conservar su luz. En paredes claras usar una sombra de texto con un núcleo de 8 px
  y una caída difusa de 24 y 46 px a 1080 de ancho. No teñir ni oscurecer la habitación.
- Sobre sombra, el marfil da 18,10:1. Sobre umber, 9,32:1. Blanco sobre ámbar da 7,96:1.
  Tinta shadow sobre papel da 18,28:1. En vídeo real medir también el fotograma más luminoso.
- En la variante didáctica, concentrar la explicación en el tercio central del papel. Conservar el
  eje de lectura al pasar del retrato a la división. Reencuadrar el rostro dentro de la mitad inferior.

## Motion
1. Abrir sobre la persona. El primer título puede estar compuesto desde el primer fotograma.
   Entrar en plano cercano y retroceder al general en 45 fotogramas. El título sigue la pared.
2. Cortar al 120% en una sílaba fuerte, conservar ojos y verticales. Sostener o volver suavemente.
   Para cámara fija usar estos saltos como segundo plano. Reservar los cambios de ángulo para tomas reales.
3. Al cambiar de capítulo, sincronizar el corte con el pico de un clic breve o un paso de aire.
   Mantener la exposición estable. El desenfoque de entrada afecta únicamente a las letras.
4. Cerrar sobre gesto real y una palabra sostenida. Eliminar el rótulo duplicado del pecho cuando la
   voz sube al fondo. Mantener la última expresión hasta el final del audio.

## Do / Don't
- Sí a la tipografía muy junta, el pulso de la voz, el encuadre asimétrico al mostrar un objeto y el
  descanso de leer un diagrama quieto.
- Evitar rebotes, karaoke multicolor, contornos gruesos, contadores de dinero, destellos en cada
  grupo, iconos de la interfaz de la grabación, máscaras circulares fijas y negros que borren la piel.
