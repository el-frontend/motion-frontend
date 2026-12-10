# Guion — ¿Qué pasa cuando le escribes a una IA?

Sin voz en off: el texto en pantalla ES el guion. Máx. ~7 palabras por golpe de texto.
Suelos alternos: night (#000) ↔ petrol (#002323). Transición entre pasos: slant wipe morado.

| # | Dur | Tiempo | En pantalla | Visual / movimiento | Transición |
|---|-----|--------|-------------|---------------------|------------|
| 1 | 3.5 | 0–3.5 | **"Hola, ¿cómo estás?"** → *¿Qué pasa cuando pulsas* **ENVIAR**? | HOOK. Burbuja de chat (petrol) con el mensaje ya escrito. El cursor entra en diagonal y hace clic en un botón Enviar morado (pop). La burbuja se ESTRELLA y se parte en trozos. El titular sube por máscara. | hard cut (hook) |
| 2 | 3 | 3.5–6.5 | Dentro de un LLM / **5 pasos** | La play-card cae con un **5** gigante; "Dentro de un LLM" encima en label lilac; sombra dura que se despega. | slant wipe |
| 3 | 7 | 6.5–13.5 | **1 · Tokenización** / *No lee palabras. Lee números.* | "Hola, ¿cómo estás?" se PARTE en chips de token: `Hola` `,` `¿` `cómo` `estás` `?`. Cada chip se VOLTEA y muestra un número (rotulado "ejemplo"). Label: "token = palabra, trozo o signo". | slant wipe |
| 4 | 7 | 13.5–20.5 | **2 · Embeddings** / *Cada token, un punto en un mapa de significados* | Mapa 2D con rejilla tenue. Los puntos CAEN en su sitio: `perro` y `gato` se ATRAEN y quedan juntos; `rey` y `reina` también, en otra zona. Un halo morado agrupa cada par. Label: "vectores de cientos o miles de dimensiones". | slant wipe |
| 5 | 8 | 20.5–28.5 | **3 · Atención** / *Lee todo tu mensaje a la vez* | Frase en chips: "El banco de la plaza estaba ocupado". Desde `banco` se DIBUJAN líneas a todas las palabras; la de `plaza` ENGORDA y se vuelve morada. Debajo, `banco =` → chip "asiento" ✓ (lilac) y "entidad financiera" ✗ tachado. | slant wipe |
| 6 | 9 | 28.5–37.5 | **4 · Predicción** / *Elige la siguiente palabra… y repite* | Ventana de código: `El banco de la plaza estaba ▌`. Barras de probabilidad (rotuladas "ejemplo") CRECEN: `ocupado` la más larga, `vacío`, `lleno`. Chip "temperatura" a un lado. `ocupado` SALTA a la frase; una flecha de bucle ↻ "token a token". | slant wipe |
| 7 | 6 | 37.5–43.5 | **5 · RLHF** / *Personas puntúan sus respuestas* | Dos tarjetas de respuesta caen; sobre una STAMPA un pulgar arriba (lilac), sobre la otra un pulgar abajo. Tres chips aparecen escalonados: "útil" · "sigue instrucciones" · "seguro". | slant wipe |
| 8 | 6.5 | 43.5–50 | **En resumen** | Cadena vertical que se ENCIENDE de arriba abajo: Tu texto → Tokens → Vectores → Atención → Siguiente palabra. Cierre: *No piensa: predice.* en la play-card. | corte en wipe |
| 9 | 4 | 50–54 | (marca) Suscríbete → ✓ Suscrito | Receta outro-shorts: bg-slants + logo-sting + cta-subscribe. | fin |

**Duración total: 54s** (50s de contenido + 4s de cierre).

## Beat sheet

- **0.0s** hook visual: clic en Enviar + la burbuja se estrella (antes de 1.5s ya hay movimiento fuerte).
- **3.5s** promesa: "5 pasos" (el espectador sabe cuánto dura).
- **6.5 / 13.5 / 20.5 / 28.5 / 37.5s** un paso cada 6–9s; cada uno abre con su número en lilac.
- **28.5s** pico: la predicción es el "ajá" del video (escena más larga).
- **43.5s** resolución: la cadena completa + "No piensa: predice."
- **50s** CTA de marca.

## Keyframes

1. **0.9s** — Suelo night con paneles inclinados. Burbuja petrol con "Hola, ¿cómo estás?" en blanco; botón morado ENVIAR inclinado a la derecha con el cursor encima, hundido por el clic.
2. **10s** — Suelo petrol. Arriba "1 · Tokenización" (label lilac + display blanco). Seis chips en dos filas, cuatro ya volteados mostrando números en JetBrains Mono; etiqueta pequeña "ejemplo".
3. **24s** — Suelo night. Frase en chips en tres líneas; `banco` en la play-card morada; líneas finas blancas a cada palabra y una gruesa morada hacia `plaza`. Abajo, "asiento ✓" iluminado.
4. **46s** — Suelo petrol. Cadena vertical de 5 eslabones inclinados, los 5 encendidos; play-card abajo con "No piensa: predice."

## VO sugerida (para ElevenLabs)

El render sale **sin audio**. Si narras, usa estos textos: caben en cada escena a ~2.5 palabras/s.
Si tu locución queda más larga o corta, pásame las duraciones reales y reajusto los tiempos de escena.

| # | Entra en | Texto | Palabras / máx |
|---|----------|-------|----------------|
| 1 | 0.0s | ¿Qué pasa realmente cuando le das a enviar? | 8 / 8 |
| 2 | 3.5s | Dentro de un LLM ocurren cinco pasos. | 7 / 7 |
| 3 | 6.5s | Primero, tokenización: tu texto se parte en tokens, y cada token se convierte en un número. | 16 / 17 |
| 4 | 13.5s | Luego, embeddings: cada token es un vector, un punto en un mapa de significados. | 14 / 17 |
| 5 | 20.5s | Tercero, atención: el modelo lee todo tu mensaje a la vez. Por eso sabe que este banco es un asiento. | 20 / 20 |
| 6 | 28.5s | Cuarto, predicción: calcula qué palabra es más probable, la elige, la añade y repite. Token a token. | 17 / 22 |
| 7 | 37.5s | Y quinto: personas puntúan sus respuestas para que sea útil y seguro. | 12 / 15 |
| 8 | 43.5s | En resumen: un LLM no piensa. Predice. | 7 / 16 |
| 9 | 50.0s | Sígueme para más. | 3 / 10 |
