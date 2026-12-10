# Brief — IA al día · 16 de noviembre de 2026

Estado: dirección, guion y keyframes aprobados; composición y narración producidas, render verificado.

- **Solicitado:** plantilla reutilizable de noticias diarias de IA, 45–60 s y audio narrado con ElevenLabs, usando el resumen de Dottie como entrada.
- **Formato aprobado:** IA al día · El Frontend; portrait 1080×1920, 30 fps, 55 s, estilo el-frontend y voz Carlos Chao clonada, con dirección cubana aprobada.
- **Audiencia inferida:** desarrolladores y personas interesadas en herramientas de IA.
- **Música:** no en el primer piloto.
- **Aprobación de guion/keyframes:** confirmada por el usuario.
- **Aprobación de formato/estilo/voz:** formato y estilo confirmados; dirección cubana de voz confirmada tras prueba de audio.

## Material de entrada

Resumen aportado por el usuario para el 16 de noviembre: Qwen4-Max disponible por API con visión y contexto de un millón de tokens; futuros Qwen4 pequeños de pesos abiertos; llama.cpp y ggml 1.0; datasette-llm 0.1a11 con endpoints compatibles con OpenAI; retirada de modelos concretos de Workers AI el 20 de noviembre con error 410 Gone. Contexto adicional de principios de noviembre: Google Gen AI Python SDK 3.0 cambia a v1 por defecto en Gemini Developer API; algunos alias y previews requieren v1beta, sin cambiar Vertex AI.

## Hechos / datos verificados

Contrastados el 16 de noviembre de 2026. No añadir benchmarks, precios ni otros datos ajenos al resumen del usuario.

| ID | Hecho utilizable | Fuente primaria | Fecha original | Matiz obligatorio |
|---|---|---|---|---|
| N1 | Qwen4-Max disponible por API, visión nativa y contexto de un millón de tokens; modelos Qwen4 pequeños con pesos abiertos anunciados para más adelante. | [Alibaba Cloud](https://www.alibabacloud.com/en/press-room/alibaba-unveils-qwen4-max?_p_lc=1) | 16 nov 2026 | No describir Qwen4-Max como modelo de pesos abiertos. La apertura de las variantes pequeñas es un anuncio futuro. |
| N2 | llama.cpp y ggml publican bibliotecas 1.0; incompatibilidades de API/ABI se reflejarán en versiones mayores. | [ggml-org](https://huggingface.co/blog/ggml-org/llama-cpp-v1) | 13 nov 2026 | No afirmar que ya no habrá cambios incompatibles ni que se lanzó hoy. |
| N3 | datasette-llm 0.1a11 añade endpoints compatibles con OpenAI, incluidos servidores de modelos locales. | [Simon Willison](https://simonwillison.net/2026/Nov/14/datasette-llm/) | 14 nov 2026 | Versión preliminar; la compatibilidad corresponde al plugin, no a cualquier configuración de Datasette. |
| N4 | Cloudflare mueve la retirada de los modelos enumerados del 15 al 20 de noviembre; desde esa fecha devolverán HTTP 410 Gone. | [Cloudflare](https://developers.cloudflare.com/changelog/post/2026-11-05-planned-model-deprecations/) | Entrada del 5 nov 2026, actualizada | Afecta a una lista concreta de modelos, no a todo Workers AI. |
| N5 | Google Gen AI Python SDK 3.0 usa v1 por defecto en Gemini Developer API; algunos alias/previews requieren v1beta. Vertex AI no cambia por este ajuste. | [Release v3.0.0](https://github.com/googleapis/python-genai/releases/tag/v3.0.0) | Notas del 5 nov; publicada el 6 nov 2026 | Solo en texto de publicación; no presentarlo como novedad del día. |

## Selección editorial

Cuatro noticias en el video: N1, N2, N3 y N4. N1 abre por ser un lanzamiento del día. N4 cierra por su fecha límite cercana. N5 queda como adicional en la descripción para evitar cinco noticias apresuradas.

El resumen del usuario se adapta a lenguaje hablado. Se elimina el saludo privado y las referencias a conversaciones anteriores. El rótulo muestra la fecha de edición, no la de todos los acontecimientos.

## Dirección y producción previstas

Ver `templates/noticias-ia/README.md`. El formato 9:16 y la dirección cubana de la voz fueron confirmados por el usuario. Voz final: Carlos Chao clonada, `LqnEYgJLHSN1Z5tioaXr`, modelo `eleven_v4`, dirección `[strong Cuban accent] [conversational]`. El usuario aprobó esta dirección después de rechazar el acento de la prueba inicial. La versión profesional no pudo generarse por restricción del plan de ElevenLabs.

Scaffold creado con el CLI fijado del pipeline `/video`, conservando los documentos iniciales. Estilo copiado con pacing editorial aprobado; voz medida por escena, subtítulos sincronizados y master normalizado. Check estricto limpio y snapshots revisados; render final verificado.

## Texto de publicación propuesto

IA al día · 16 de noviembre de 2026. Cuatro novedades de IA y desarrollo: Qwen4-Max por API, llama.cpp y ggml 1.0, modelos locales en datasette-llm y la retirada de modelos concretos de Workers AI el 20 de noviembre.

Fuentes: N1–N4 en la tabla anterior; publicar sus URLs completas.

Contexto adicional de principios de noviembre: Google Gen AI Python SDK 3.0 usa v1 por defecto en Gemini Developer API. Algunos alias y modelos preview requieren v1beta; Vertex AI no cambia por este ajuste. Fuente: [notas de v3.0.0](https://github.com/googleapis/python-genai/releases/tag/v3.0.0).
