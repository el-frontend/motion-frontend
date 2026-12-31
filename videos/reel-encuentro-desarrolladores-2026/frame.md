---
version: 1
name: Encuentro de Desarrolladores Cubanos 2026
description: La sala del encuentro se abre alrededor del presentador con ventanas de vidrio sobre carbón y arte naranja.
unit: 1080 × 1920, 24 fps
colors:
  carbon: "#101012"
  panel: "#1A1A1D"
  orange: "#FF6B21"
  cream: "#FFEDD2"
  foreground: "#F8F5EF"
  outline: "#323236"
typography:
  display: { fontFamily: "Barlow Condensed", weight: 700, lineHeight: 0.92 }
  body: { fontFamily: "Space Grotesk", weight: 700, lineHeight: 1.12 }
  label: { fontFamily: "DM Mono", weight: 400, lineHeight: 1.2 }
spacing:
  safe-left: "72px"
  safe-right: "162px"
  safe-top: "270px"
  safe-bottom: "384px"
motion:
  ease_enter: "power3.out"
  ease_exit: "power2.in"
  fast: 0.18
  base: 0.36
  slow: 0.72
  stagger: 0.06
  hold: "0.36 s como mínimo tras el último movimiento de un rótulo"
  transitions: "Cortes por frase o gesto. Un único zoom atrás de 0.72 s une el plano y el layout."
---

# Dirección visual

El plano vertical del presentador se convierte en una ventana de la sala a mitad de frase. Ese zoom atrás revela el arte del encuentro y prepara las capturas que aparecen después.

- **Identidad.** Carbón y crema de la web con el naranja reservado para el año, las cifras y los acentos. Barlow Condensed para el nombre del encuentro, cifras y titulares. Space Grotesk para subtítulos y marcas en texto. DM Mono para etiquetas de las ventanas.
- **Vidrio.** Panel carbón translúcido, desenfoque de fondo de 16–20 px, borde crema fino con reflejo arriba y sombra corta. Usar radio de 28–36 px. El texto va sobre una zona oscura. Las tarjetas se desplazan un máximo de 32 px al entrar y de 20 px al salir.
- **Capas.** Presentador, cifra o captura como foco principal según la frase. Los paneles secundarios entran con 0,06 s de separación. El arte del evento puede ocupar el fondo con contraste reducido. En el cierre, los logos quedan quietos durante la lectura.
- **Zona segura.** Reservar x=72–918 e y=270–1536 para el contenido esencial. Antes de colocar rótulos sobre la toma, comprobar el movimiento de cara y manos. Los clips y el arte pueden sangrar fuera de esta zona.
- **Subtítulos.** Mantener un carril bajo el contenido principal, hasta y=1536, con dos líneas como máximo. Ajustar a la voz real y suprimir la línea puntual cuando la cifra o el titular ya reproducen esa misma información.
