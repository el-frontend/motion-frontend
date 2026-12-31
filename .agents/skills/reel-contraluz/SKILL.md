---
name: reel-contraluz
description: "Edita en motion-frontend un reel vertical de alguien hablando a cámara, con títulos detrás de su silueta, subtítulos por grupos, zooms por corte, gráficos en pantalla dividida y sonido sincronizado. Úsala para repetir la edición del sorteo de fin de año o adaptar esa dinámica a otra toma."
---

# Reel a contraluz

Trabaja desde la raíz del proyecto con el flujo de [video](../video/SKILL.md) y el estilo
`styles/contraluz/frame.md`. Para entender exactamente cómo se alternan planos, exposición y
tipografía en la referencia, consulta [la lectura por segundos](references/lectura.md).
La versión del sorteo conserva la luz original. El tratamiento de luz de la referencia es opcional.

## Preparar el plano

1. Lee con `ffprobe` duración, orientación, transferencia de color, fps y canales. Conserva el original.
   Si hay HDR, crea una copia SDR con gestión de color para HyperFrames. La conversión del sorteo
   en `videos/sorteo-fin-de-ano/preparar-toma.sh` solo corresponde a un máster HLG BT.2020.
2. Mira el inicio, el centro, el final y los cambios de gesto. En una captura de pantalla mide por
   tiempo de presentación. Distingue un salto de escala de un acercamiento físico comprobando si
   también cambian de tamaño los objetos fijos. No imites el cursor ni los controles del reproductor.
3. Escucha la toma y verifica la transcripción. Marca comienzos de frase, silencios y sílabas
   acentuadas. Separa datos confirmados de inferencias. No desgloses premios por aritmética si
   la voz admite varios repartos. Vincula cada logotipo al archivo oficial suministrado.
4. Propón la apertura, una transformación, una cifra y un cierre sobre fotogramas reales.
   Incluye el guion y los tiempos. Aplica la pausa de aprobación del proyecto.

## Hacer que las letras queden detrás

Monta un contenedor de cámara que tenga el vídeo y, por encima, un segundo contenedor de
títulos recortado por el inverso de la silueta. La línea de voz y el gráfico de participación
quedan fuera de la cámara. Así se obtiene profundidad sin decodificar dos copias de la toma.

En macOS, para extraer una máscara blanca de la persona sobre negro, compila el archivo Swift incluido.
Ajusta dimensiones a la toma ya orientada, y fps al montaje. Trabaja en un directorio de salida
nuevo y separa las tomas en los cortes de origen.

```bash
set -o pipefail
mkdir -p "$trabajo"
swiftc -O .agents/skills/reel-contraluz/scripts/silueta.swift -o "$trabajo/silueta"
ffmpeg -v error -i "$toma" -vf "fps=$fps:round=up" -pix_fmt bgra -f rawvideo - |
  "$trabajo/silueta" "$ancho" "$alto" |
  ffmpeg -v error -f rawvideo -pixel_format gray -video_size "${ancho}x${alto}" \
    -framerate "$fps" -i - -c:v ffv1 "$trabajo/persona.mkv"
```

- Comprueba cantidad de máscaras y orientación. Compara bordes sobre fondo oscuro y claro,
  sobre todo en el gesto máximo y justo antes y después del zoom.
- Si el fondo se pega al pelo o a la gorra, sigue una costura o punto interior por correlación
  con varias poses. Corrige los cambios bruscos en los fotogramas dudosos y suaviza con ventana
  simétrica para evitar retraso. Guarda posiciones por fotograma. Una máscara parcial es válida
  solo si todas las letras quedan dentro de la región estudiada.
- El ejemplo `videos/sorteo-fin-de-ano/montar.mjs` usa una curva Bézier que sigue la coronilla,
  una ruta con regla par-impar y una pista GSAP con tiempo absoluto. Las coordenadas, escala del
  primer segundo y ángulos de `assets/corona.json` son exclusivos de esa toma. El archivo
  `videos/sorteo-fin-de-ano/seguir-gorra.py` muestra cómo calcularlos con OpenCV y NumPy.
  Vuelve a medir la zona de búsqueda y las poses manuales para cada toma nueva.
  Para siluetas irregulares usa el contorno completo de la máscara en el área de texto.
- Haz cruzar apenas el pie de una o dos letras. Cambia el tamaño o la posición antes de ocultar
  una cifra o parte de una marca. Mantén la iluminación del lugar por defecto. Sobre pared clara
  da contraste solo a la tinta con sombra corta, sin modificar piel, ropa o fondo.

## Montar y escuchar

- Elige entre tres funciones del texto. Título persistente para el tema, palabra al fondo para el
  énfasis, grupo corto en el pecho para el habla. Evita repetir una palabra simultáneamente.
- En una toma fija alterna corte al 120%, reposo y regreso suave. Deja el salto fuerte para el
  dato principal. Los ejemplos complejos admiten división del cuadro y voz en la costura central.
- Si lleva música, usa instrumental original, detecta pulsos con `hyperframes beats` y contrasta
  con la voz. Corta por la sílaba si el pulso tapa la intención. Sincroniza el **pico** del sonido
  de aire o del obturador con el corte. Atenúa las frecuencias de la música ocupadas por el habla
  con `hyperframes-audio/scripts/carve.mjs`. Escucha la mezcla también en mono.
- Valida con `npm run check -- <slug>`, `npm run snapshot -- <slug> --at <tiempos>` y
  `npm run render -- <slug>`. Abre los PNG. En el MP4 comprueba además que la máscara siga la
  cabeza durante el movimiento, que los textos entren con el audio y que las pausas de la voz
  mantengan sus tiempos. Informa de las limitaciones de la toma y entrega el archivo local.
