# Motion Studio Implementation Plan

> For agentic workers: execute the independently owned modules using subagent-driven-development, with spec review followed by quality review and integration tests. The shared contracts below are fixed across modules.

**Goal:** Aplicación local real para elegir estilos, editar episodios y captions, dar feedback a Codex con contexto y exportar MP4 con HyperFrames.

**Architecture:** React/TypeScript en `studio/src/`, módulos ESM de servidor en `studio/server/` y un renderizador puro compartido en `studio/shared/render.mjs`. El servidor Node sirve Vite y API en loopback. Persistencia en los archivos del proyecto y revisiones locales; Codex App Server para chat; ElevenLabs HTTP en el backend con configuración local.

**Tech Stack:** Node 24 instalado, React, TypeScript, Vite, APIs nativas HTTP/JSON-RPC/SSE, HyperFrames fijado y ffmpeg. Sin alojamiento cloud ni base de datos remota.

## Contrato de datos

Proyecto: `{id,title,editable,styleId,episode,captions,revision,updatedAt,mediaUrl,thumbnailUrl,lastExport}`. `episode` conserva la estructura real de `episode.json`; cada escena puede añadir `design: {headlineScale:number}`. Captions: `{text,start,end}` en tiempo global. Los IDs son slugs; las rutas se resuelven dentro del repo. La revisión es un hash del estado editable.

Estilo: `{id,name,description,previewUrl,posterUrl,colors}`. Los tres IDs de noticias son los packs ya guardados. El proyecto antiguo puede usar `el-frontend` y se conserva su representación.

GET `/api/projects` → `{projects}`; GET `/api/styles` → `{styles}`; GET `/api/projects/:id` → proyecto; PUT mismo endpoint con `{baseRevision,episode,captions,styleId,title}` → proyecto o 409 con revisión actual. POST `/api/projects` recibe `{title,brief,styleId,duration}` y crea borrador.

GET `/api/projects/:id/preview` → HTML de vista previa. La app envía `{type:'studio:seek',time}` con postMessage al iframe; el iframe avisa `{type:'studio:ready'}`. El HTML de exportación no incorpora el puente interactivo.

POST `/api/projects/:id/jobs` con `{type:'check'|'render'|'snapshot'|'voice',sceneIndex?}` → trabajo. GET `/api/jobs/:id` → trabajo. POST `/api/jobs/:id/cancel` → trabajo. Trabajo: `{id,projectId,type,status,progress,logs,result,error,createdAt}`.

GET `/api/projects/:id/history` → `{versions}`; POST `/api/projects/:id/history/:versionId/restore` con `{baseRevision}` → proyecto. POST `/api/projects/:id/audio` con `{sceneIndex,filename,base64}` → proyecto actualizado.

GET `/api/projects/:id/chat` → `{messages,running,pendingRequests}`; POST mismo endpoint con `{message,context:{sceneIndex,time,captionIndex?,baseRevision}}` inicia turno. POST `/chat/interrupt` detiene; POST `/chat/respond` con `{requestId,response}` resuelve solicitudes del agente.

GET `/api/events` emite SSE `data` JSON con `{type:'job',job}`, `{type:'chat',projectId,...}` o `{type:'project',projectId}`. GET `/api/status`, GET/PUT `/api/settings` exponen estado real sin secretos. Archivos: `/files/videos/:id/...`, `/files/styles/:id/...`, `/files/out/:filename`, con Range HTTP y validación de rutas.

## Task 1 — Modelos y repositorio de proyectos

Files: `studio/server/store.mjs`, `studio/server/jobs.mjs`, `studio/server/store.test.mjs`, `studio/server/jobs.test.mjs`.

- [x] Escribir pruebas con `node:test` para guardar/recargar, conflicto de revisión, restauración y rutas inválidas; observar fallo antes de implementar.
- [x] Implementar `createStore(root)` con `listProjects()`, `getProject(id)`, `saveProject(id,input)`, `listStyles()`, `createProject(input)`, `history(id)`, `restore(id,versionId,baseRevision)`, `replaceAudio(id,input)`. Escrituras atómicas y revisiones en `.studio/`.
- [x] Implementar `createJobs({root,store,prepareProject,onEvent,generateVoice})`: `start(projectId,type,options)`, `get(id)`, `cancel(id)`. Ejecutar comandos reales sin shell, capturar progreso y resultados; render exige check limpio y snapshots.
- [x] Validar que los cambios de narración marquen la voz pendiente y que los tiempos de captions sean válidos.
- [x] Reejecutar las pruebas y revisar la especificación antes de integrar.

## Task 2 — Renderizador de los tres estilos

Files: `studio/shared/render.mjs`, `studio/shared/render.test.mjs`.

- [x] Escribir pruebas que verifican contenido escapado, estilos diferentes, captions/timing y representación de todas las escenas del episodio.
- [x] Exportar `createPreviewHtml({episode,captions,styleId,projectId})` y `writeComposition({root,projectDir,episode,captions,styleId})`. La primera devuelve HTML autocontenido de preview usando assets locales y puente de seek; la segunda escribe HTML HyperFrames y subcomposiciones, copia assets del pack y devuelve datos de duración.
- [x] Reutilizar paletas, fuentes y lenguaje de movimiento de las muestras. Soportar intro, metric, equation, diagram, alert y outro; encabezado y fuente en zona segura, `headlineScale` con límites.
- [x] Mantener el render determinista y el audio bajo control de HyperFrames.
- [x] Verificar el HTML generado con el CLI real y comparar snapshots con las muestras aceptadas.

## Task 3 — Interfaz del estudio

Files: `studio/index.html`, `studio/src/**`, `studio/tsconfig.json`, `studio/vite.config.ts`.

- [x] Construir un editor editorial claro/coral, usando Bricolage + Geist locales. Biblioteca y tres estilos a la izquierda; preview en el centro; escenas abajo; inspector y chat a la derecha.
- [x] Implementar selección de proyecto y estilo, cambios de texto, captions con seek, guardado por revisión, deshacer/rehacer y versiones. Distinguir preview editable de MP4 exportado.
- [x] Implementar chat contextual real, streaming por SSE, interrupción y solicitudes del agente; no simular respuestas.
- [x] Implementar nuevo proyecto desde resumen, carga de audio y conexión de ElevenLabs sin exponer la clave.
- [x] Implementar controles de check/render con progreso, cancelar, errores y descarga del resultado.
- [x] Validar con build TypeScript y recorridos completos en navegador.

## Task 4 — Servidor HTTP y conexiones

Files: `studio/server/index.mjs`, `studio/server/codex.mjs`, `studio/server/voice.mjs`, `studio/server/codex.test.mjs`, `studio/dev.mjs`, `studio/package.json`, `package.json`, `.gitignore`.

- [x] Probar transporte JSON-RPC, eventos y cancelación con un servidor simulado controlado; probar rechazo de rutas y revisiones obsoletas.
- [x] Implementar loopback HTTP, archivos con Range, límites de cuerpo y origen, API y SSE. Vite comparte el servidor en desarrollo.
- [x] Conectar Codex App Server con initialize/initialized, autenticación, conversaciones persistentes por proyecto y streaming de turnos. Las respuestas estructuradas proponen cambios permitidos al modelo editable; el backend valida y aplica una revisión reversible. Conservar propuestas cuando haya un conflicto de revisión.
- [x] Implementar configuración local de ElevenLabs, estado real y generación de audio por escena con medición de duración; sin sustituciones automáticas de voz.
- [x] Añadir `npm run studio`, `npm run studio:build` y `npm run studio:test`; documentar configuración y conexión pendientes cuando existan.

## Task 5 — Revisión y entrega

- [x] Revisión de cumplimiento del diseño y, después, revisión de calidad y seguridad.
- [x] Tests de servidor y renderizador; build y typecheck.
- [x] Prueba real: abrir piloto, cambiar estilo/titular/caption, recargar, restaurar, feedback contextual y exportación.
- [x] Check limpio, snapshots y MP4 revisado de una revisión editada desde el estudio.
- [x] Arrancar el estudio local, verificar HTTP y entregar URL, comando y limitaciones reales de conexión.
