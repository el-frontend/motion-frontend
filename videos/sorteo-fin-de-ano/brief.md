---
workflow: general-video
flow: companion
storyboard: yes
message: "Sorteo de fin de año para la comunidad de ElFrontend con siete premios y las instrucciones para participar."
destination: reels
aspect: 1080x1920
language: es
length: 51.417s
---

# Sorteo de fin de año

Toma propia en `~/Documents/youtube/Videos/sorteo fin de anno.mp4`. Vertical 720 × 1280, 60 fps,
Dolby Vision con base HLG, 51,4167 s. Mantener el archivo intacto, el orden del mensaje y el audio
hablado. Preparar una copia SDR para redes a 1080 × 1920 y 30 fps. La ampliación no añade detalle.
Estilo [Contraluz](frame.md). Una sola referencia, grabación de escritorio de la 1.06.56 PM,
[analizada por tramos](../../.agents/skills/reel-contraluz/references/lectura.md).

## Hechos verificados en la toma y por el autor

- El encuentro de desarrolladores cubanos duró más de cuatro horas. Ya se entregan los premios anteriores.
- Para fin de año se sortean $50 en QvaPay, $10 por ganador.
- Hay $200 en crédito de OpenAI. El autor confirmó que se reparten en dos premios de $100 cada uno.
- Siete premios en total. Para participar hay que seguir a ElFrontend, QvaPay y elTOQUE y dejar un comentario en esta publicación.
- Cierre con felicitaciones y buenos deseos para el próximo año. Sin fecha límite, usuarios con arroba ni condiciones añadidas.

## Tratamiento

Conservar la iluminación de la toma tras convertirla a SDR. El autor descartó los cambios de luz
y los destellos. Dar contraste solo a las letras. Seguir la costura de la gorra para recortar el
texto que queda detrás. Zoom por corte, salida suave, subtítulos por grupos y participación
en pantalla dividida. Mantener la continuidad labial.

Instrumental original de ElevenLabs a unos 105 pulsos por minuto. Alternar obturador, paso de
aire y acento tonal según la acción. Atenuar la música en las frecuencias de la voz cuando habla.
El reel de referencia solo se usa para el análisis de montaje.

## Archivos de marca

Fuentes en `~/Documents/projects/ElFrontend/encuentro-desarrolladores-2026/`.

- `src/brands/qvapay.png` aporta el símbolo violeta. Se acompaña del nombre como en el evento.
- `src/brands/eltoque.png` es el logotipo a color del carrusel de patrocinadores sobre blanco.
- `public/art/logo.svg` identifica a ElFrontend.

Las copias locales en `assets/marcas/` conservan los originales. El recorte de elTOQUE en CSS
solo quita el espacio blanco superior e inferior del archivo cuadrado.

## Volver a editar en motion-frontend

La composición se puede abrir directamente en HyperFrames. Conserva las carpetas locales
`assets/sonido/` y `assets/tomas/` de los dos proyectos junto al resto de los archivos.
No se incluyen en Git. La copia editable en ZIP sí las contiene.

- Ajusta los subtítulos en `palabras.json`. Las escenas y los movimientos de cámara están en
  `montar.mjs`. Desde la raíz del repositorio, `node videos/sorteo-fin-de-ano/montar.mjs`
  regenera los HTML del reel y de la muestra a partir de estos datos. Sobrescribe las
  intervenciones manuales en los HTML y conserva la automatización de música.
- La trayectoria en `assets/corona.json` ya está calculada. Para repetir el análisis sobre el
  original usa `python3 videos/sorteo-fin-de-ano/seguir-gorra.py` con NumPy, OpenCV y FFmpeg.
  La máscara recorta solo la tipografía, con una corrección manual de las poses del inicio.
- Si cambian los acentos sonoros del reel, edita sus tiempos en `efectos.mjs` y ejecútalo con
  Node. Si sustituyes la voz o la música, recalcula la ecualización con `carve.mjs` de
  hyperframes-audio, pistas `voz` y `musica`, intensidad 0,32. La muestra tiene su propia mezcla.
- Tras revisar el montaje, estos comandos producen una nueva entrega desde la raíz del proyecto.
  El último paso se aplica una sola vez a la salida directa de HyperFrames y copia la imagen
  sin recodificarla. Elige un nombre de destino nuevo si ya existe.

```bash
v=sorteo-fin-de-ano
npm run check -- "$v"
npm run snapshot -- "$v" --at 1.2,6.1,23.4,25.1,32.1,35.7,45.7,51.1
npm run render -- "$v" --quality delivery --workers 5 --strict --sdr --video-frame-format png
bash videos/sorteo-fin-de-ano/masterizar.sh "out/$v.mp4" "out/$v-master.mp4"
```
