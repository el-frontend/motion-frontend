---
version: 1
name: Claude Closed
description: Una misma toma cambia de escala y se convierte en recuadro sobre papel de cuaderno, con notas manuscritas y capturas superpuestas.
unit: fotograma vertical de 1080 × 1920 (9:16) a 30 fps
principle: la voz y el gesto siguen mientras el encuadre abre espacio para mostrar la evidencia

colors:
  paper: "#EEDDD4"
  paperEdge: "#DFD2C8"
  rule: "#C1C7CA"
  marginRule: "#C7AE9F"
  ink: "#3E2128"
  ivory: "#FFF3E7"
  white: "#FBFDFD"
  aqua: "#AFD1D1"
  captionStroke: "#25191B"

typography:
  display: { fontFamily: "Inter", cqw: 10, weight: 900, lineHeight: 0.88, tracking: "-0.065em", upper: true, color: "white" }
  paperHeadline: { fontFamily: "Inter", cqw: 6.8, weight: 900, lineHeight: 0.95, tracking: "-0.055em", upper: true, color: "ink" }
  note: { fontFamily: "Caveat", cqw: 8.4, weight: 600, lineHeight: 1.24, color: "ink" }
  noteEmphasis: { fontFamily: "Caveat", cqw: 10.3, weight: 700, lineHeight: 1.12, color: "ink" }
  caption: { fontFamily: "Inter", cqw: 4.8, weight: 400, lineHeight: 1.08, tracking: "-0.035em", color: "white" }
  keyword: { fontFamily: "Inter", cqw: 5.8, weight: 700, lineHeight: 1, tracking: "-0.045em", color: "ink" }
  keywordItalic: { fontFamily: "Instrument Serif", fontStyle: "italic", cqw: 7.4, weight: 400, lineHeight: 0.95, color: "ink" }

spacing:
  title-left: "4.2cqw"
  title-top: "15%"
  note-left: "9.5cqw"
  note-top: "16%"
  rule-step: "10.5cqw"
  caption-center-y: "62%"
  caption-max-width: "80cqw"

components:
  paper:
    backgroundColor: "{colors.paper}"
    description: "Papel rosa crema con viñeta suave en los bordes. Variante rayada con líneas horizontales de 3 px cada 114 px y un margen vertical fino en x = 5cqw. Variante lisa para la demostración del teléfono."
  talking-head:
    description: "La toma vertical llena el cuadro. Anclar el recorte entre los ojos y el micrófono. Escalas de partida 1.00, 1.12 y 1.25. Ajustar la posición en cada corte para que el gesto siga siendo legible."
  video-pip:
    borderRadius: "3.2cqw"
    border: "5px solid {colors.ivory}"
    shadow: "0 10px 24px #3E212826"
    description: "La misma toma en movimiento. Variante mini en x = 68cqw, y = 55%, ancho = 26cqw y proporción 9:16. Variante grande a la derecha en x = 28cqw, y = 21%, ancho = 68cqw, alto = 59%. Variante grande centrada en x = 14cqw, y = 30%, ancho = 72cqw, alto = 51%."
  evidence:
    backgroundColor: "{colors.white}"
    description: "Captura rectangular con filo blanco y sombra difusa. Ancho de 82cqw cuando domina arriba y de 37cqw cuando se solapa con el recuadro grande. Giros ligeros de −2° a −4°. Conservar la jerarquía y la proporción de la captura limpia."
  phone:
    description: "Demostración vertical con borde marfil, ancho de 36cqw, x = 4cqw e y = 17%. Se superpone al recuadro de la presentadora. Los cambios suceden dentro de la pantalla del teléfono."
  captions:
    description: "Texto blanco cercano al centro del pecho, con contorno de 3 px en captionStroke. Uno a tres términos sincronizados a la voz. Centrar dentro del recuadro grande y omitirlos en el recuadro mini cuando la nota manuscrita lleva la frase."
  keyword-sticker:
    backgroundColor: "{colors.ivory}"
    description: "Etiqueta ceñida a la palabra con radio de 2.4cqw y relleno de 0.7cqw × 2.1cqw. Sans negrita para nombres y términos. Serif cursiva para énfasis expresivo, con giro opcional de −2° a −4°."

motion:
  energy: conversacional y ágil
  eases:
    enter: "power2.out"
    exit: "power1.in"
    move: "power2.inOut"
    accent: "none"
  durations: { fast: 0.12, base: 0.22, slow: 0.65 }
  stagger: "Revelar cada línea o palabra importante al oírla. Usar 0.35–0.90s por renglón manuscrito como punto de partida."
  entrances: "Titulares por línea o mediante máscara horizontal breve. El papel y el recuadro pueden entrar juntos. Las capturas aparecen en posición con un desvanecido corto."
  exits: "Corte seco entre escalas de cámara. Disolver brevemente la toma anterior cuando entra el papel con su recuadro."
  transitions: "Hard cut entre planos de la misma toma y crossfade de 0.12–0.18s para cambios de composición. Usar un zoom out corto de hasta 0.22s cuando sea visible antes de que se asiente el recuadro."
  ambient: "La toma sigue viva en cualquier tamaño. Papel, líneas, capturas y marcos se quedan quietos tras entrar."
  pacing: "Recorte de cámara o énfasis al cambiar la frase o marcar un gesto. Sostener la composición 5–9s si la voz sigue explicando la misma evidencia y dejar que cambien las notas o la pantalla."
---

# Claude Closed

## Estilo

Montaje conversacional de una persona a cámara. Un solo plano vertical se reutiliza como primer plano, plano medio, tarjeta grande y miniatura. Al reducirlo, el espacio libre se convierte en una página de cuaderno o en una mesa de montaje para mostrar una captura. El micrófono, las manos y la voz conservan la continuidad.

La referencia dura 68.15 s y es una grabación de pantalla de 1180 × 2556 a unos 60 fps. Las posiciones se estimaron en el área de reproducción visible y los valores del estilo se adaptaron al lienzo de 1080 × 1920. Los hex del papel, el rayado, la tinta y el aqua se muestrearon de la captura. Las fuentes, los encuadres y las curvas son equivalencias de trabajo. Las familias originales y el recorte del máster requieren el proyecto fuente para confirmarse. Las fuentes locales aproximan la caligrafía y la cursiva de las etiquetas. [Caveat](https://github.com/google/fonts/blob/main/ofl/caveat/METADATA.pb) · [Instrument Serif](https://github.com/google/fonts/blob/main/ofl/instrumentserif/METADATA.pb)

## Composición

- **A cámara.** Alternar plano medio, primer plano y un recorte más abierto que deje entrar las manos. Mantener los subtítulos en la misma posición relativa salvo al encerrar el plano. Enfatizar solo palabras puntuales con la etiqueta marfil.
- **Cuaderno.** Alinear la escritura a la izquierda sobre papel rayado. Cada viñeta ocupa un renglón y queda visible mientras se escribe la siguiente. Una captura clara puede ocupar el tercio superior o dar paso a la lista. La miniatura conserva la reacción de la presentadora abajo a la derecha.
- **Recorte y evidencia.** Usar papel liso o rayado bajo una tarjeta de video grande. La captura de apoyo se solapa por arriba a la izquierda para que la mirada vaya del documento a la persona. En el bloque del teléfono se actualiza la pantalla mientras la presentadora y el fondo mantienen su posición.
- **Titulares.** Arriba a la izquierda y en mayúscula apretada. Sobre cámara, primera línea blanca y segunda en aqua. Sobre papel, usar tinta oscura, con aqua detrás de palabras o como subrayado. Para texto sobre zonas claras de la toma, oscurecer localmente con un degradado suave.
- **Grabación de pantalla.** Excluir barra de estado, isla dinámica del dispositivo, encabezado de Instagram, botones, contadores, perfiles, pie de publicación y caja de comentarios. Conservar las capturas y el teléfono que aparecen dentro del montaje como evidencia narrativa.

## Cambios de encuadre observados

| Tiempo en la captura | Cambio de plano | Cómo reproducirlo |
| --- | --- | --- |
| 00:03.53 y 00:04.33 | Cambios secos entre encuadres de la misma toma, con un titular breve sobre uno de ellos. | Elegir recortes discretos. Mantener el fondo reconocible y usar el gesto para decidir dónde cortar. |
| 00:09.10–00:09.20 | El plano completo se disuelve hacia papel rayado con captura arriba y miniatura activa abajo a la derecha. | Mostrar el estado pequeño en el mismo fotograma de origen mientras sale el plano grande. La escritura aparece después de que el conjunto se asienta. |
| 00:17.44 | Regreso seco a pantalla completa. | Cortar al plano de cámara al cerrar la nota escrita, con la voz en la misma pista. |
| 00:22.43–00:22.57 | Breve paso por un plano abierto y disolución a una tarjeta grande a la derecha con un formulario delante. | Poner el recuadro grande detrás de la captura y conservar el subtítulo dentro de la tarjeta. Dejar que el encabezado manuscrito se revele al final de la transición. |
| 00:30.2 y 00:34.97–00:35.07 | Regreso a cámara y segundo paso al cuaderno, esta vez con lista y miniatura. | Reservar el ancho izquierdo para la lista. Añadir cada línea con la locución y subrayar la conclusión cuando aparece. |
| 00:41.5 y 00:43.80–00:44.95 | Regreso a cámara, apertura para un gesto con la mano y acercamiento al recuperar el énfasis. | Abrir el recorte cuando el gesto necesita espacio y acercar cuando vuelve el foco al rostro. Mantener ojos y micrófono en una posición legible. |
| 00:51.10–00:51.24 → 00:53.07–00:53.20 | El plano roza el tamaño del lienzo dentro de un borde redondeado. Después pasa a una tarjeta centrada de aproximadamente 72% del ancho sobre papel. | Trabajar dos tamaños distintos de recuadro. En el primero apenas se ven los márgenes. En el segundo, el papel ocupa el espacio que gana el titular. Mantener el gesto durante el cambio. |
| 00:55.9–00:56.1 | Destello breve del plano amplio y paso al montaje de teléfono a la izquierda con video a la derecha. | Reencuadrar al presentador y superponer el teléfono. Los cambios de pantalla siguientes mantienen las posiciones de ambos. |
| 01:04.8–01:05.2 y 01:07.25 | Regreso al primer plano, titular por partes y documento superpuesto. La captura vuelve al gancho al repetirse el reel. | Recuperar la escala del comienzo. Apilar el documento sobre el tercio inferior y sostenerlo para lectura antes de enlazar con el primer plano. |

## Animación

- Usar una única pista de voz. Si hacen falta dos instancias visuales durante la disolución, sincronizarlas al mismo tiempo de origen y silenciarlas. Si el recorte cambia de forma continua, animar el tamaño y la posición del contenedor interno, su radio y su borde, manteniendo el centro de interés con `object-position`. Aplicar el cambio de escala al video, dejando independientes subtítulos y captura.
- Para un salto de plano, fijar escala y posición en el corte. Para pasar de pantalla completa al cuaderno, una disolución corta basta cuando las imágenes se solapan. Reservar la interpolación de escala para el acercamiento o alejamiento que se vea durante el gesto.
- Revelar la escritura de izquierda a derecha con una máscara que conserve el ancho final de cada línea. Las etiquetas y los subtítulos cambian con la palabra pronunciada. Los titulares destacados pueden sumar una segunda línea en el siguiente acento de voz.
- Mantener el papel fijo durante la explicación. Una textura local leve y una viñeta cálida reproducen el fondo de la referencia.

## Pautas para la réplica

- Usar tomas y capturas limpias como fuentes. Si solo se dispone de la grabación de pantalla, las capas de Instagram están incrustadas y cubren píxeles del reel.
- Conservar una jerarquía por momento. En cámara domina el rostro. En el cuaderno domina la escritura. En la demostración domina la captura mientras el rostro aporta continuidad.
- Evitar animaciones de rebote y movimientos continuos en marcos o papel. Mantener visibles los documentos el tiempo que dura su explicación.
- Cargar `assets/brand/fonts.css` desde el HTML de un proyecto creado con este estilo. Inter lo aporta HyperFrames.
