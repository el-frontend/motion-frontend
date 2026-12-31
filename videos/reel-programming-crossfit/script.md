# Programming x Crossfit

Reel de 22 segundos. Voz y ejercicios a velocidad natural. Los tiempos de las tomas de cámara se refieren a los vídeos originales. La música y la animación final proceden de `ElFrontend-Vertical.mp4`.

| Reel (s) | Origen y tramo (s) | En pantalla | Voz y acción |
|---|---|---|---|
| 0–3,6 | oficina.mov · 46,20–49,80 | Estoy orgulloso de poder trabajar como<br>Ingeniero de Software | Lectura del titular. Teclas suaves, acercamiento y mirada a cámara. |
| 3,6–6 | Negro | Pero también estoy<br>orgulloso de hacer | La línea naranja entra al decir «orgulloso». |
| 6–8 | hand_stand_walk.MOV · 9,60–11,60 | HANDSTAND WALK | «Esta cosa». Avanzar sobre las manos. |
| 8–10 | handstand_push_up.MOV · 4,90–6,90 | HANDSTAND PUSH-UP | «Esta otra cosa». Pasar de un apoyo invertido al siguiente. |
| 10–12 | pistols.MOV · 5,63–7,63 | PISTOLS | «Esta otra cosa». Sentadilla a una pierna y subida. |
| 12–14 | pull_ups_butterfly.mp4 · 11,50–13,50 | BUTTERFLY PULL-UPS | «Esta otra cosa». Dos tracciones rápidas. |
| 14–16 | muscle_up.mp4 · 4,27–6,27 | MUSCLE-UP | «Esta otra cosa». Del balanceo al apoyo en extensión. |
| 16–18,5 | rign_muscle_up.MOV · 12,92–15,42 | RING MUSCLE-UP | «Y esta… otra cosa». Reservar medio segundo extra para el remate sobre las anillas. |
| 18,5–20 | Carbón y símbolo al 9,5 % | Programming<br>x<br>Crossfit | Tres líneas con la x naranja, acompañadas por el teclado. |
| 20–22 | ElFrontend-Vertical.mp4 · inicio hasta el fotograma 108 | ElFrontend | La animación dibuja el símbolo y revela el nombre del canal. Mantener el nombre hasta el corte. |

## Ritmo y sonido

- 0–6 s. Teclado y voz. La mirada y el corte a negro preparan el chiste.
- 6–16 s. La música entra con el primer apoyo. Un plano cada cuatro pulsos a 120 pulsos por minuto. Las placas entran al decir «cosa».
- 16–18,5 s. Mantener la pausa interna de la última toma. Reservar cinco pulsos para la extensión final.
- 18,5–22 s. Tres pulsos para «Programming x Crossfit» y cuatro para la firma animada. El último acorde coincide con su entrada.

Los cortes de la grabación `audio_programing_crossfit.mp4` se definen en `preparar_voz.py`. Las entradas de la pista de voz son 0,10, 3,60, 6, 8, 10, 12, 14,08 y 16 segundos. Repetir la segunda de las cinco frases cortas para el movimiento en barra. En la pista de música, bajar el volumen durante las frases y recuperar presencia en los huecos y el cierre. La copia con voz y teclas conserva los mismos tiempos y omite la pista de música.

## Fotogramas de referencia

1. 3,15 s. Mirada a cámara y profesión visible, sin la segunda persona en la parte alta.
2. 5,00 s. Frase blanca y naranja centrada sobre negro.
3. 17,52 s. Anillas, cuerpo en tracción, rótulo bajo la cara después de la pausa.
4. 21,95 s. Isotipo y nombre de ElFrontend sobre el fondo de la animación original.

[Ver los diez encuadres](../../out/reel-programming-crossfit/guion-visual.jpg).
