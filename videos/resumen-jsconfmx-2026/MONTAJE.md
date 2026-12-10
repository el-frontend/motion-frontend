# Montaje V3 — inicio regrabado

El usuario sustituyó las tres primeras tomas con `2026-11-06_09-56-26.mov`.
La edición conserva su velocidad natural, elimina el primer cierre incompleto
«Esta vez decidí volver» y reduce únicamente las esperas largas. El usuario
confirmó el 27 de octubre; se recuperó esa frase de la toma V2, empalmada en
el silencio anterior a «Aeropuerto de La Habana».

El nuevo inicio dura 77,894 s. El capítulo siguiente comienza en 78,594 s,
con el separador de 0,7 s. Los capítulos 3–8 conservan sus archivos originales
y tiempos locales; se desplazan 0,672875 s en el video. Duración total:
462,281438 s. Composición horizontal 1920 × 1080 a 30 fps, estilo JSConf MX.

La música fue analizada y procesada otra vez contra la voz V3. Mezcla previa
al AAC: −15,28 LUFS y −1,89 dBTP. No se reaplica el carve a la cama final.

La V2 se conserva en `out/resumen-jsconfmx-2026-v2.mp4` y los datos anteriores
en `versiones/v2/`. La grabación nueva y las pistas aprobadas V2 siguen intactas.

## Reproducir

1. `python3 videos/resumen-jsconfmx-2026/scripts/editar-inicio-v3.py`
2. Activar `assets/vo/versiones/v3/timeline-audio-v3.json` como `timeline-audio.json`.
3. `node scripts/preparar-musica.mjs` desde la raíz del repositorio.
4. `python3 videos/resumen-jsconfmx-2026/scripts/componer.py`
5. Ejecutar check, snapshot, revisar imágenes y render con el CLI fijado 0.8.173.
6. `python3 videos/resumen-jsconfmx-2026/scripts/finalizar.py --render out/resumen-jsconfmx-2026.mp4 --music assets/music/bed-final.wav`

La finalización mantiene el video codificado, reemplaza el audio por la mezcla
sin normalización adicional y añade nueve capítulos. La voz mono se duplica a
estéreo con ganancia unitaria. El resultado se comprueba con
`scripts/verificar-exportacion.py` (requiere NumPy) contra `qa/mezcla-master.wav`.

## Evidencia

- `assets/vo/edicion-v3/edicion.json`: cortes, normalización y corrección de fecha.
- `audio-version-activa.json`: fuente y hashes de la nueva edición.
- `qa/check.json`: lint, ejecución, layout y contraste.
- `qa/snapshots/`: fotogramas de revisión.
- `qa/render.log`: exportación completa, 11 min 48 s, captura drawelement y GPU hardware.

## Subtítulos añadidos

94 frases de énfasis, sincronizadas desde la voz V3 con Whisper multilingüe y revisadas contra el guion. Nombres y errores de ASR corregidos en la selección editorial. `scripts/subtitulos.py` genera la selección; `scripts/componer.py` omite las coincidencias con títulos grandes. Evidencia: `qa/check-subtitulos.json` y `qa/subtitulos/`.

## Exportación verificada

MP4 final: `out/resumen-jsconfmx-2026.mp4`, 1920×1080, 30 fps, 462,3 s, nueve capítulos y audio AAC estéreo. `qa/exportacion-verificada.json` confirma los hashes de voz V2 y V3 intactos y desfase de cero muestras en cinco puntos de la mezcla. Fotogramas del propio MP4 revisados en `qa/final-v3/`.

### Primera mención de JSConf

Añadido «JSConf México» de 2,23 a 3,25 s. Apertura renderizada con HyperFrames hasta 6,3 s y empalmada en el keyframe existente, conservando el resto del video y todo el audio sin recodificar. Check limpio en `qa/check-jsconf.json`, render en `qa/render-jsconf.log`, fotograma final y comprobación del empalme en `qa/jsconf/`. La versión previa se conserva en `out/resumen-jsconfmx-2026-v3.mp4`.
