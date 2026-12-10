# Brief — reel-como-se-entrena-un-llm

- **Estilo:** el-frontend  (ver `frame.md`)
- **Formato:** portrait (1080x1920) — Reel de Instagram
- **Duración objetivo:** ~60s (contenido + 4s de cierre de marca)
- **Idioma:** es
- **Voz en off:** la genera el usuario en ElevenLabs con el texto de `script.md` y la deja como `audio.mp3` en esta carpeta; las escenas se sincronizan al audio real.
- **Música:** la añade el usuario

## Idea
Cómo se entrena un LLM: las 3 fases (preentrenamiento → ajuste fino → RLHF). Secuela del reel "qué pasa cuando le escribes a un LLM".

## Audiencia y objetivo
Seguidores de El Frontend (devs y curiosos de la IA). Que entiendan de dónde sale un ChatGPT y sigan la cuenta.

## Mensaje clave
Un LLM se entrena en tres fases: leer (adivinar la siguiente palabra), imitar ejemplos humanos y recibir feedback.

## Hechos / datos verificados
- Pipeline canónico en 3 fases: preentrenamiento, ajuste fino supervisado (SFT) y alineamiento (RLHF). — Sebastian Raschka, *LLM Training: RLHF and Its Alternatives*.
- Preentrenamiento: texto masivo sin etiquetar (web, libros, código); tarea = predecir el siguiente token; la "etiqueta" es la propia palabra siguiente del texto (autosupervisado). Si falla, se ajustan los parámetros (pesos) y se repite.
- DeepSeek-V3: preentrenado con **14,8 billones de tokens** (14.8T) en **2.048 GPUs H800**, en **menos de dos meses**. — DeepSeek-V3 Technical Report.
- El resultado del preentrenamiento es un **modelo base**: continúa texto, no sigue instrucciones (ejemplo ilustrativo: ante una pregunta puede continuar con más preguntas).
- SFT: personas escriben pares instrucción → respuesta; mismo objetivo de siguiente token, ahora con el estilo de asistente.
- RLHF: el modelo genera varias respuestas, personas las ordenan, se entrena un modelo de recompensa y se optimiza el LLM para maximizarla.
- La mayor parte del cómputo es el preentrenamiento (en DeepSeek-V3 el post-entrenamiento fue ~0,2% de las horas GPU).

Barras de error, pesos y probabilidades que se muestren son **ilustrativos** y se rotulan como "ejemplo".

## Assets
Bloques de marca: bg-slants, logo-sting, cta-subscribe (assets/brand/blocks).

## Restricciones
- Safe area Instagram: nada importante en el 14% superior ni el 20% inferior.
- Cierre con la receta outro-shorts del estilo ("Sígueme" → "Siguiendo").
