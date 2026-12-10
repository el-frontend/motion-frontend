# Brief — reel-como-funciona-un-llm

- **Estilo:** el-frontend  (ver `frame.md`)
- **Formato:** portrait (1080x1920) — Reel de Instagram
- **Duración objetivo:** 54s (50s contenido + 4s cierre de marca)
- **Idioma:** es
- **Voz en off / sonido:** lo añade el usuario con su cuenta de ElevenLabs tras el render. El MP4 sale sin audio; script.md incluye VO sugerida cronometrada por escena.
- **Música:** la añade el usuario

## Idea
Qué pasa dentro de un LLM desde que pulsas "Enviar" hasta que recibes la respuesta, en 5 pasos.

## Audiencia y objetivo
Seguidores de El Frontend (devs y curiosos de la IA). Que entiendan el pipeline completo y se suscriban.

## Mensaje clave
Un LLM no "piensa": convierte tu texto en números y predice la siguiente palabra, token a token.

## Hechos / datos verificados
Solo del texto aportado por el usuario:
- El texto se divide en tokens (palabra completa, parte de palabra o signo de puntuación); cada token → un ID numérico de un diccionario.
- Tokens → vectores (embeddings) de cientos o miles de dimensiones; un "mapa de significados" donde perro≈gato y rey≈reina quedan cerca.
- Arquitectura Transformer; Self-Attention analiza todo el mensaje a la vez y pondera relaciones. Ejemplo: "El banco de la plaza estaba ocupado" → "plaza" indica que banco = asiento.
- Generación autorregresiva: probabilidades del siguiente token → selección (temperatura) → se añade y se repite.
- RLHF: personas evalúan y puntúan respuestas → seguir instrucciones, ser útil, tono conversacional, límites de seguridad.
- Resumen: Texto → Tokens → Vectores → Atención → Siguiente palabra.

Los IDs de token y las barras de probabilidad que se muestren son **ilustrativos** y se rotulan como "ejemplo".

## Assets
Bloques de marca: bg-slants, logo-sting, cta-subscribe (assets/brand/blocks).

## Restricciones
- Safe area Instagram: nada importante en el 14% superior ni el 20% inferior; margen derecho extra abajo (iconos).
- Cierre con la receta outro-shorts del estilo.
