# Guion — ¿Cómo se entrena un LLM?

VO del usuario (ElevenLabs). Las duraciones son estimadas a ~2.6 palabras/s; se reajustan al `audio.mp3` real.
Suelos alternos: night (#000) ↔ petrol (#002323). Transición entre escenas: slant wipe morado.

| # | Dur | En pantalla | Visual / movimiento |
|---|-----|-------------|---------------------|
| 1 | 4 | ¿Cómo aprende una IA a **escribir**? / *Jugando a adivinar* | HOOK. Ventana de chat: el texto se escribe solo, el cursor parpadea; un "?" gigante cae en la play-card y la tarjeta tiembla. |
| 2 | 3 | **3 fases** | Tres play-cards caen en diagonal escalonadas: 1 · Leer, 2 · Imitar, 3 · Feedback. |
| 3 | 5 | **1 · Preentrenamiento** / *Lee billones de palabras* | Una lluvia de documentos (web, libro, código — iconos) entra en diagonal y es absorbida por un bloque "LLM". |
| 4 | 9 | El juego: **adivina la siguiente palabra** | Frase `El gato se sentó en el ___`. Intento 1 "coche" ✗ (rojo no: slate tachado) → barra "error" alta → diales de "parámetros" giran → intento 2 "sofá" ✓ lilac, error baja. Etiqueta "ejemplo". Contador "× billones de veces". |
| 5 | 7 | **14,8 billones** de tokens · **2.048** GPUs · **< 2 meses** | Contadores que suben uno a uno en tarjetas inclinadas; pie: "DeepSeek-V3". |
| 6 | 8 | Resultado: un **modelo base** / *autocompleta, no conversa* | Chat: usuario "¿Capital de Francia?" → el modelo responde "¿Capital de Italia? ¿Capital de España?…" (en mist, se apilan). Sello "ejemplo". |
| 7 | 7 | **2 · Ajuste fino** / *aprende de ejemplos humanos* | Tarjetas pregunta → respuesta escritas por una persona (icono) entran en pila; el mismo chat ahora responde "París." con check lilac. |
| 8 | 8 | **3 · RLHF** / *personas eligen la mejor* | Tres respuestas A/B/C caen; una mano/cursor las reordena; la ganadora recibe 👍 (SVG) y una barra "recompensa" sube. |
| 9 | 5 | **Leer → Imitar → Feedback** | Cadena de 3 eslabones que se enciende; cierre en play-card: "Así se entrena un LLM." |
| 10 | 4 | (marca) Sígueme → Siguiendo | Receta outro-shorts: bg-slants + logo-sting + cta-subscribe. |

**Duración estimada: ~60s.**

## Beat sheet
- **0s** hook: pregunta + "jugando a adivinar" (curiosidad antes de 2s).
- **4s** promesa: "3 fases".
- **~7–21s** fase 1 + el juego de adivinar = corazón del video (escena más larga).
- **~21s** dato de escala (pico de "wow").
- **~28s** giro: el modelo base no sabe conversar (gancho para fases 2 y 3).
- **~43s** RLHF; **~51s** resumen; **~56s** CTA.

## Keyframes
1. **2s** — Night con paneles. Ventana de chat petrol con "¿Cómo aprende una IA a escribir?"; play-card morada con "?" gigante.
2. **14s** — Petrol. "El gato se sentó en el" + chip "coche" tachado, barra de error alta, chip "sofá" entrando en lilac.
3. **31s** — Night. Chat: "¿Capital de Francia?" y debajo tres preguntas apiladas en mist; sello "ejemplo".
4. **47s** — Petrol. Tres tarjetas de respuesta, la del centro arriba con pulgar lilac y barra "recompensa" llena.

## VO para ElevenLabs (texto completo)

> ¿Cómo aprende una inteligencia artificial a escribir como un humano? Jugando a adivinar.
>
> Un LLM se entrena en tres fases.
>
> Primero, el preentrenamiento: lee billones de palabras de internet, libros y código.
>
> Y juega a un solo juego: tapa la siguiente palabra e intenta adivinarla. Si falla, ajusta sus parámetros. Y repite. Miles de millones de veces.
>
> Para que te hagas una idea: DeepSeek V3 leyó catorce coma ocho billones de tokens, en más de dos mil GPUs, durante casi dos meses.
>
> El resultado es un modelo base: autocompleta texto, pero no sabe conversar. Le preguntas la capital de Francia… y te responde con más preguntas.
>
> Segundo, el ajuste fino: personas escriben miles de ejemplos de pregunta y respuesta. Así aprende a comportarse como un asistente.
>
> Tercero, RLHF: el modelo da varias respuestas, personas eligen la mejor, y se premia lo que más nos gusta.
>
> Leer, imitar y recibir feedback. Así se entrena un LLM.
>
> Sígueme para más.

(~150 palabras ≈ 56–60s)
