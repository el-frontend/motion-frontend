# IA al día — plantilla editorial

Estado: formato aprobado y piloto producido. Generadores, audio y composición disponibles; ver instrucciones de reutilización al final.

## Objetivo

Convertir el resumen diario de Dot (Dottie) en un boletín informativo de IA y desarrollo de 45–60 segundos, narrado con ElevenLabs. Cada noticia explica qué cambió y por qué le importa a quien desarrolla software. Nombre aprobado: **IA al día · El Frontend**.

## Dirección aprobada

- Base: identidad `el-frontend`; negro #000000, petróleo #002323, morado #9641FA, lilac #B98CFF y blanco #FFFFFF; Saira Semi Condensed, Saira y JetBrains Mono. Reutilizar los assets locales y el bloque de logo existente.
- Formato aprobado: vertical 1080×1920, 30 fps, pensado para Shorts/Reels.
- Composición: fecha y marca arriba dentro de zona segura; titular anclado a la izquierda; dato o diagrama central; fuente y subtítulos abajo dentro de zona segura. Contenido importante entre y=270 e y=1536, con márgenes laterales de 80 px.
- Titulares de 3–7 palabras; un dato protagonista; índice de noticia `01 / 04`. La numeración indica orden editorial, nunca una clasificación de calidad.
- Cada noticia tiene dos golpes: titular/hecho → consecuencia o acción. Mantener la información legible mientras habla la voz.
- Subtítulos completos sincronizados con el audio real, máximo dos líneas, divididos por sentido. No repetir el titular junto a un subtítulo idéntico.
- Fuente breve visible durante cada noticia. URLs completas, fechas originales y detalles adicionales en el texto de publicación.
- Firma de movimiento de marca: entrada diagonal de 20°, máscaras de titulares y slant wipe entre noticias. Sin movimiento continuo sobre texto que se está leyendo. Los cambios internos suceden en las pausas de la narración.
- Antes de componer, la copia de `frame.md` del episodio debe recoger el ritmo editorial aprobado: bloques de noticia de 10–13 s con dos momentos visuales de aproximadamente 4–6 s. No aplicar sin revisar el pacing de 2.5–5 s del estilo original ni modificar los videos existentes.

Alternativas consideradas: `swiss-kinetic` ofrece apariencia de periódico con papel claro y rojo; `neon-night` aporta más energía y efectos. Se recomienda `el-frontend` por continuidad con el canal y legibilidad informativa.

## Estructura reutilizable

| Bloque | Edición de 45 s | Edición de 55 s | Edición de 60 s |
|---|---:|---:|---:|
| Hook + fecha | 3 s | 3 s | 3 s |
| Noticia 1 | 12 s | 13 s | 13 s |
| Noticia 2 | 12 s | 12 s | 13 s |
| Noticia 3 | 13 s | 12 s | 13 s |
| Noticia 4 | — | 11 s | 13 s |
| Cierre | 5 s | 4 s | 5 s |
| Total | 45 s | 55 s | 60 s |

Seleccionar tres noticias para 45 s y cuatro para 55–60 s. Preferir una alerta con fecha límite cuando sea útil a la audiencia. Las noticias restantes pasan al texto de publicación; no apilarlas en una ráfaga ilegible.

Objetivo orientativo: 100–135 palabras en 55 s, dejando pausas. La duración final se mide con ElevenLabs; estas tablas son presupuestos editoriales. Si se superan 60 s, recortar el guion o reducir a tres noticias y regenerar los fragmentos afectados. No acelerar toda la voz ni truncar frases para cumplir el límite.

## Entrada diaria de Dottie

Guardar el resumen original en el brief y registrar por noticia: título, hecho, implicación, enlace primario, fecha del anuncio, fecha de consulta y matices. Verificar enlaces antes de narrar. El resumen es materia prima para adaptar, no un texto que deba leerse completo ni con el saludo privado a Carlos.

No llamar «lanzado hoy» a un anuncio anterior. No convertir afirmaciones de fabricantes en resultados comprobados. Distinguir disponibilidad por API, preview y pesos abiertos. Si una fuente no confirma un dato, omitirlo o mantener el episodio en borrador con la discrepancia documentada.

## Voz y mezcla

- Proveedor obligatorio: ElevenLabs. No sustituir por Kokoro u otra voz sin petición del usuario.
- Voz aprobada: **Carlos Chao · clonada**, `LqnEYgJLHSN1Z5tioaXr`, ElevenLabs v4. Usar `[strong Cuban accent] [conversational]` por escena. El usuario aprobó esta dirección cubana tras rechazar el acento inicial. La versión profesional no está disponible con el plan conectado.
- Dirección: conversación clara en español, cercana y segura, con pausas breves entre noticias. Pronunciar siglas y nombres técnicos de forma comprensible. La prueba cubana fue escuchada y aprobada por el usuario.
- Consultar los modelos disponibles y su esquema antes de fijar parámetros. Registrar modelo, voz y parámetros usados junto al audio para reproducir la siguiente edición.
- Generar un archivo por escena en `assets/vo/`, manteniendo la misma voz y dirección; aportar contexto previo/siguiente cuando el modelo lo permita. Medir todos los archivos y ajustar el montaje antes de animar.
- Música: ninguna en el primer piloto, para evaluar claridad y voz. Una cama instrumental discreta es opcional para una revisión posterior. No es necesaria para cumplir el formato con audio.
- Mezcla objetivo: alrededor de −16 LUFS integrados y pico real ≤ −1 dBTP. Comprobar ausencia de clipping, palabras cortadas y cambios perceptibles de volumen entre noticias.

## Uso dentro del pipeline existente

1. Crear la carpeta con `/video` y el scaffold existente una vez aprobados formato y estilo: `npm run new -- noticias-ia-AAAA-MM-DD --style el-frontend --format portrait --duration 55`.
2. Copiar los documentos de esta carpeta al nuevo episodio y rellenarlos. Esta plantilla editorial todavía no añade un flag ni un comando a `npm run new`.
3. Presentar guion, tabla de escenas y cuatro keyframes para aprobación, conforme a `AGENTS.md` y `.agents/skills/video/SKILL.md`.
4. Generar narración con ElevenLabs, medir duración y sincronizar subtítulos. Ajustar el guion si no cabe en 45–60 s.
5. Componer con HyperFrames: timeline raíz, una subcomposición por escena, assets locales y movimiento determinista. Reutilizar el logo-sting existente en el cierre de 4 s.
6. Ejecutar `npm run check -- <slug>`, `npm run snapshot -- <slug>`, abrir los PNG y corregir; después `npm run render -- <slug>`.
7. Verificar resolución, duración, pista de audio, sincronía y mezcla en el MP4. Guardar el texto de publicación con todas las fuentes. Solo entonces marcar el episodio como terminado.

## Implementación y reutilización

El piloto está en `videos/noticias-ia-2026-11-16/`. Dirección visual, guion, keyframes y dirección cubana de voz aprobados. El cierre hablado usa «Inteligencia artificial al día» para evitar unir las letras de IA; la marca escrita conserva «IA AL DÍA». Aplicar este criterio también a futuras siglas ambiguas en la locución.


### Archivos reutilizables

- `frame.md`: contrato visual editorial aprobado, con ritmo de noticias y zona segura vertical.
- `episode.example.json`: ejemplo completo del piloto. Cambiar fecha, titulares, fuentes, tipos de visual y tiempos para cada edición.
- `captions.py`: genera `captions.json` desde las palabras de Scribe en `qa/transcripts.json`, en orden de escenas. Cada palabra lleva `text`, `start`, `end`, relativos a su audio. Elimina los tags de dirección y normaliza nombres técnicos.
- `mix.py`: coloca las voces por escena y crea `assets/vo/narracion.wav`, con normalización de dos pasadas y sin cambiar la velocidad.
- `build.py`: genera `index.html`, una subcomposición por escena y `timeline.json` desde `episode.json` y `captions.json`.

Después del scaffold del pipeline `/video`, copiar `frame.md` desde esta carpeta al episodio; conservar los assets de El Frontend en `assets/brand/`, una copia local de GSAP 3.14.2 en `assets/vendor/gsap.min.js` y las tomas finales de ElevenLabs en `assets/vo/`. Los tipos visuales disponibles son `intro`, `metric`, `equation`, `diagram`, `alert` y `outro`. La fecha y los contenidos se toman de `episode.json`.

Comandos desde la raíz, después de aprobar guion/keyframes, generar la voz y medir sus duraciones:

```bash
python3 templates/noticias-ia/captions.py videos/noticias-ia-AAAA-MM-DD
python3 templates/noticias-ia/mix.py videos/noticias-ia-AAAA-MM-DD
python3 templates/noticias-ia/build.py videos/noticias-ia-AAAA-MM-DD
npm run check -- noticias-ia-AAAA-MM-DD --strict
npm run snapshot -- noticias-ia-AAAA-MM-DD --at <momentos-de-ambas-fases-y-cierre>
npm run render -- noticias-ia-AAAA-MM-DD --quality delivery --fps 30
```

Requisitos: Python 3 (biblioteca estándar), Node 22+, ffmpeg y ffprobe. Los generadores operan sobre archivos locales. `build.py` sobrescribe los HTML generados: los cambios concretos del episodio van en `episode.json`, y los cambios del formato van en el generador y `frame.md`. La generación de voz y la verificación editorial siguen en el pipeline `/video`; no se programó una automatización diaria.

## Piloto verificado

MP4: `out/noticias-ia-2026-11-16.mp4`, 55 s, 1080×1920, 30 fps, voz cubana aprobada y cierre «Inteligencia artificial al día». Check estricto sin errores ni advertencias; snapshots y frames del MP4 revisados. Medición final de audio y hash en `videos/noticias-ia-2026-11-16/qa/exportacion-verificada.json`. HyperFrames puede normalizar de nuevo el audio al exportar: medir el MP4 y, si hace falta, compensar su ganancia con ffmpeg conservando el video con `-c:v copy`.
