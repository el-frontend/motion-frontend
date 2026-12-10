# Guion — JSConf MX 2026 · Día 1 en 60 segundos

Línea de tiempo real del día: cada capítulo usa clips grabados a esa hora y la **hora va en
pantalla**. Footage a sangre completa (9:16) con overlays de marca encima.

**Sistema visual (fijo en todo el reel)**
- **Reloj**: play-card morada inclinada con la hora (`09:10`) en Saira 800, abajo-izquierda
  justo encima de la zona segura inferior (y ≈ 1380–1520px). En cada cambio de capítulo los
  dígitos ruedan (roll vertical por máscara) hasta la nueva hora: es el hilo del video.
- **Capítulo**: slant-panel petróleo pegado al reloj con el nombre (`LLEGADA`) en headline blanco
  + label lilac con el detalle.
- **Cambio de capítulo**: slant wipe morado (0.9s); el corte de footage va en el punto medio.
- **Dentro de un capítulo**: cortes secos entre clips cada ~1.3–2s, con un leve push-in (scale
  1.0 → 1.06) en cada clip y Ken Burns en las fotos.
- Audio original silenciado. VO + música (ducking de la música bajo la voz).

| # | Dur | Tiempo | Reloj / En pantalla | Clips (en orden) | VO | Transición |
|---|-----|--------|---------------------|------------------|----|------------|
| 1 | 4 | 0–4 | **JSConf MX 2026** / label `DÍA 1 · 29 OCT` | HOOK: 4 cortes de 1s de los planos más llenos — 3497 (carpa a reventar con luces), 3381 (carpa llena desde atrás), 3480 (fila para foto en AWS), 3512 (cierre en escenario). El título sube por máscara en el primer segundo. | Así se vivió el día uno de JSConf México. | slant wipe |
| 2 | 6 | 4–10 | `09:10` **LLEGADA** / la fila | 3357 (fila en la banqueta) → 3350 (caminando hacia la entrada) → 3363 (entrando a la carpa) → 3365 (el gafete) | Nueve de la mañana: fila en la calle y gafete en mano. | slant wipe |
| 3 | 5 | 10–15 | `09:51` **EL VENUE** / stands y papel picado | 3377 foto (papel picado) → 3369 (pasillo AWS) → 3370 (mesas bajo el papel picado) → 3379 foto (carpa vacía, lista) | Papel picado, los stands y la carpa esperando. | slant wipe |
| 4 | 8 | 15–23 | `10:12` **ARRANCA** / keynote de apertura | 3382 (carpa llena, wide) → 3383 (escenario, push-in) → 3395 (ponente en escena) → 3398 → 3391 foto (slide "Hidratación · Google") | A las diez, la carpa se llena y arranca la conferencia. | slant wipe |
| 5 | 7 | 23–30 | `11:05` **CHARLAS** / mañana | 3419 (charla, wide) → 3426 → 3414 foto (selfie en el público) → 3445 → 3450 (dos ponentes en escena) | Charla tras charla, todo sobre JavaScript. | slant wipe |
| 6 | 7 | 30–37 | `12:19` **WORKSHOPS** / manos al teclado | 3455 (sala con laptops) → 3457 → 3459 foto (código en la laptop) → 3460 foto → 3453 foto (pantalla AWS "Sign up") | Al mediodía, workshops: laptop abierta y a programar. | slant wipe |
| 7 | 7 | 37–44 | `12:51` **PAUSA** / café y stands | 3462 foto (café Capital One) → 3463 foto (selfie en AWS) → 3466 foto (logo AWS) → 3469 foto (Google Cloud) → 3480 foto (fila para la foto en AWS) | Café, stands de AWS, Google Cloud y Capital One… y fotos con todo el mundo. | slant wipe |
| 8 | 8 | 44–52 | `17:24` **LA TARDE** / carpa a reventar | 3491 (wide, carpa llena con luces) → 3497 → 3500 (ponente) → 3506 → 3508 foto (asistente parada viendo la charla) | En la tarde ya no cabía nadie. | slant wipe |
| 9 | 4 | 52–56 | `18:29` **CIERRE** / día 1 ✓ | 3512 (dos personas en el escenario, slide morada) → 3511 foto. El reloj hace un último roll y la play-card "cae" (pop) con su sombra. | Y así cerró el día uno. Mañana, más. | corte en wipe |
| 10 | 4 | 56–60 | (marca) Sígueme → ✓ Siguiendo | Receta outro-shorts: bg-slants + logo-sting + cta-subscribe. | Sígueme para ver el día dos. | fin |

**Duración total: 60s** (56s de contenido + 4s de cierre).

## Beat sheet

- **0.0s** hook: planos más llenos del día en cortes de 1s + título por máscara (<1.5s).
- **4s** arranca la línea de tiempo: el reloj aparece en `09:10` con pop.
- **4 → 52s** siete capítulos; en cada slant wipe los dígitos ruedan a la siguiente hora.
- **15s** primer pico: la carpa llena a las 10:12.
- **44s** pico final: la tarde, el plano más lleno.
- **52s** resolución: `18:29` + "día 1 ✓".
- **56s** CTA de marca.

## Keyframes

1. **0.8s** — Footage 3497 a sangre (carpa llena, luces de escenario). Centrado en el tercio
   inferior: label lilac `DÍA 1 · 29 OCT` sobre "JSConf MX 2026" en display blanco, en un
   slant-panel night al 80%.
2. **18s** — Footage 3395 (ponente en escena, público de espaldas). Abajo-izquierda: play-card
   morada con `10:12` y sombra petróleo; a su derecha slant-panel petróleo con "ARRANCA" + label
   "keynote de apertura".
3. **34s** — Foto 3459 (código en la laptop) con Ken Burns lento. Reloj `12:19` + "WORKSHOPS".
4. **54s** — Footage 3512 (escenario, slide morada). Reloj `18:29`; la play-card recién caída
   con "día 1 ✓".

## VO para ElevenLabs

Graba **una sola toma** con todas las líneas en orden, dejando ~0.4s de silencio entre ellas,
y guárdala como `videos/reel-jsconfmx-2026-dia-1/audio.mp3`. Yo detecto las pausas y ajusto
cada capítulo al arranque de su frase. Música aparte en `musica.mp3`.

| # | Entra en | Texto | Palabras / máx (~2.5 pal/s) |
|---|----------|-------|------------------------------|
| 1 | 0.0s | Así se vivió el día uno de JSConf México. | 8 / 10 |
| 2 | 4s | Nueve de la mañana: fila en la calle y gafete en mano. | 11 / 15 |
| 3 | 10s | Papel picado, los stands y la carpa esperando. | 8 / 12 |
| 4 | 15s | A las diez, la carpa se llena y arranca la conferencia. | 11 / 20 |
| 5 | 23s | Charla tras charla, todo sobre JavaScript. | 6 / 17 |
| 6 | 30s | Al mediodía, workshops: laptop abierta y a programar. | 8 / 17 |
| 7 | 37s | Café, stands de AWS, Google Cloud y Capital One… y fotos con todo el mundo. | 14 / 17 |
| 8 | 44s | En la tarde ya no cabía nadie. | 7 / 20 |
| 9 | 52s | Y así cerró el día uno. Mañana, más. | 8 / 10 |
| 10 | 56s | Sígueme para ver el día dos. | 6 / 10 |
