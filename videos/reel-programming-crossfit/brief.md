# Programming x Crossfit

- Identidad de ElFrontend según `el-frontend-v2`. Inter, blanco, carbón y naranja `#FC5F01`. Usar placas claras para los rótulos sobre vídeo.
- Reel vertical de 1080 × 1920 px a 30 fps. Duración de 22 segundos. Cortar al pulso de la música y conservar la velocidad real de las repeticiones.
- Texto en español y nombres de ejercicios en inglés.
- Voz original en español y pulsaciones del teclado de la misma grabación. Añadir la música de la animación vertical desde el primer ejercicio. Conservar también una copia con voz y teclas para musicalizar en Instagram.

## Idea

El orgullo de ser ingeniero de software y el de dominar seis movimientos de CrossFit. Pasar de escribir en el teclado a caminar con las manos. Terminar con la extensión de brazos sobre las anillas.

## Hechos verificados y textos

- «Estoy orgulloso de poder trabajar como» y debajo, más grande, «Ingeniero de Software».
- «Pero también estoy orgulloso de hacer».
- Los seis ejercicios toman el nombre del archivo de origen. Normalizar guiones, espacios y orden de las palabras. Corregir «rign» a «Ring».
- Cierre en tres renglones con «Programming», «x», «Crossfit».

## Material y límites

Manual de identidad, archivos tipográficos y logotipo en `~/Documents/youtube/Archivos ElFrontend/nueva identidad/`. La copia del estilo en `frame.md` describe la tipografía, los colores y los movimientos de los rótulos.

Originales en `~/Documents/youtube/Videos/gym programing/`. Ver la selección en `script.md`. Preparar copias locales con `python3 preparar.py`. El argumento `--origen` permite indicar otra carpeta. Las tomas HLG pasan a Rec.709 antes de la edición. Conservar la velocidad de los ejercicios y reducir las altas luces. El vídeo de dominadas mide 360 × 640 px en origen. Evitar recortarlo.

En la oficina, conservar la escritura y la mirada a cámara entre los segundos 46 y 50. Recortar desde el primer fotograma para dejar fuera a la persona de arriba. Acercar la imagen suavemente mientras el rótulo permanece fijo. La opción `--solo-oficina` permite preparar de nuevo esta toma.

Mantener despejado el rostro. Reservar un 14 % superior y un 20 % inferior para la interfaz de Reels. En el cierre, usar el nuevo símbolo de ElFrontend en segundo plano, apenas visible. Terminar con la animación vertical oficial.

## Tratamiento de imagen

Se compararon muestras antes y después de comprimir altas luces en Handstand Walk, Pistols y Muscle-Up. Los tres originales HLG se convierten en luz lineal con una curva Mobius y salida SDR Rec.709. Los parámetros por archivo están en `preparar.py`. Los reflejos grabados sobre el objetivo siguen siendo visibles.

En Handstand Push-Up se levantan ligeramente las sombras y se atenúa la pared blanca. En Butterfly Pull-Ups se reducen los blancos y el resplandor del foco. Estos dos ajustes de HyperFrames se pueden editar en `index.html`.

## Voz y ritmo de comedia

La grabación original está en `~/Movies/audio_programing_crossfit.mp4`. Ejecutar `python3 preparar_voz.py` en esta carpeta para preparar los WAV locales. Es posible indicar un archivo alternativo con `--origen`. Los vídeos de las cámaras permanecen silenciados.

En la pista de voz se conservan la velocidad, el tono y la pausa de «Y esta… otra cosa». La lectura tiene cinco remates para seis movimientos. Repetir la segunda toma para el muscle-up en barra. Acompañar la aparición de los rótulos con la palabra «cosa» y reservar la pausa más larga para las anillas. Usar los toques del teclado en la oficina y, algo más altos, en el cierre.

Limpiar el ruido de fondo a partir de una muestra de la habitación. Nivelar cada intervención por separado y atenuar la bocina que coincide con el final de la cuarta toma. Aplicar fundidos cortos en los cortes y conservar el silencio durante el resto de cada movimiento.

## Identidad en movimiento

Ejecutar `python3 preparar_marca.py` para extraer la firma y su música desde `nueva identidad/intros/ElFrontend-Vertical.mp4`. Se condensa el inicio de la animación en dos segundos y se sostiene el logotipo completo antes del lema. Repetir un compás de la música a 120 pulsos por minuto para que el último acorde caiga en la firma. Los ajustes de volumen de la música están en la pista de audio de `index.html`.
