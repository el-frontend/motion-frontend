# Montaje — De La Habana a JSConf México 2026

Audio V2 y dirección visual aprobados por el usuario. Formato horizontal 1920 × 1080,
30 fps; duración de la voz y sus separadores: 461,608563 segundos.

## Decisiones de edición

- 113 planos en nueve capítulos. `montaje-visual.json` conserva tiempos y fuentes.
- El cambio visual de capítulo cae en el punto cubierto del iris, dentro de los
  separadores existentes de 0,7 segundos. No se añadieron pausas a la narración.
- Los vídeos verticales conservan el encuadre completo sobre una imagen de apoyo
  atenuada, con desenfoque canónico de HyperFrames. Las fotos tienen un acercamiento
  lento del 2,5 %. Los textos se presentan dentro de stickers sólidos.
- Los nombres y temas siguen la grabación y el guion. El material de conferencias
  se seleccionó con las referencias de los reels anteriores; los manifiestos
  `assets/seleccion-conf.json` y `assets/seleccion-viaje.json` registran las fuentes.
- Las copias de vídeo HDR se convirtieron desde los originales a SDR Rec.709.
  No se modificaron los originales.
- La voz aprobada permanece intacta, comprobada contra `audio-aprobado.json`.
- Música: `background.mp3` del material original del día 2. La cama final está
  unos 20 dB por debajo de la voz y tiene carve dinámico, cruces entre repeticiones
  y fades horneados. Véase `assets/music/README.md`. No volver a procesarla.

## Reconstrucción

1. `python3 videos/resumen-jsconfmx-2026/scripts/componer.py`
2. `npm run check -- resumen-jsconfmx-2026`
3. `npm run snapshot -- resumen-jsconfmx-2026`
4. Revisar los fotogramas y renderizar con `npm run render -- resumen-jsconfmx-2026`.
5. `python3 videos/resumen-jsconfmx-2026/scripts/finalizar.py --render out/resumen-jsconfmx-2026.mp4 --music assets/music/bed-final.wav`

El paso final conserva la imagen codificada, reemplaza la pista de sonido por la
mezcla de voz y música, y añade capítulos. La voz mono se duplica en los canales
izquierdo y derecho con ganancia unitaria. No se normaliza ni se comprime de nuevo
la voz. El AAC final tiene 256 kb/s.

HyperFrames se mantiene en la versión fijada por el proyecto: 0.8.173. En esta
sesión se ejecutó directamente el CLI ya instalado de esa versión porque `npx`
intentaba consultar la red. No se cambiaron las skills ni el CLI del repositorio.

## Evidencia de revisión

- `qa/check.json`: lint sin errores, ejecución, layout y contraste aprobados.
  Quedan advertencias de organización por densidad de pistas en capítulos largos.
- `qa/snapshots/`: diez fotogramas revisados, incluidos los cuatro keyframes.
- `qa/render.log`: registro de la exportación.
- `capitulos-youtube.txt`: capítulos listos para copiar a la descripción.

El MP4 se considera entregado únicamente después de verificar duración, resolución,
sonido y fotogramas del archivo exportado.

## Entrega verificada

MP4 final: `out/resumen-jsconfmx-2026.mp4`, 461,633333 s, 1920 × 1080,
30 fps, H.264 + AAC estéreo, nueve capítulos. Mezcla medida a −15,27 LUFS
y −1,77 dBTP antes de AAC. La comparación de audio en cinco puntos
(1, 100, 230, 350 y 457 s) confirmó desplazamiento de cero muestras
y correlación superior a 0,9998. Los hashes de la voz aprobada siguen intactos.

Se revisaron además cuatro fotogramas extraídos del MP4 final, guardados en
`qa/final/`. Evidencia técnica: `qa/exportacion-verificada.json`.
