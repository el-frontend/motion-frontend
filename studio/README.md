# Motion Studio · editor de este chat

Motion Studio es el editor visual del proyecto que trabajamos en esta conversación: eliges estilos, ajustas escenas/textos/captions y guardas. El botón **Este chat** envía tu feedback directamente a la conversación de Codex vinculada, con la escena, segundo, caption y revisión seleccionados. Las respuestas, aclaraciones y aprobaciones aparecen aquí en Codex.

```bash
npm --prefix studio ci
npm run studio
```

Abre **http://127.0.0.1:5173**. Node24, Chrome y ffmpeg/ffprobe deben estar instalados. La API solo escucha en127.0.0.1:4310; la interfaz usa5173. Ctrl+C detiene el estudio y sus trabajos de render.

## Un proyecto compartido

Los tres estilos —Liquid Glass, ElFrontend Web y Moderno Editorial— están guardados en `styles/`. Los proyectos están en `videos/`; los videos antiguos sin modelo estructurado se identifican como archivos originales. El editor guarda los cambios válidos automáticamente, conserva revisiones y permite deshacer/rehacer. Titular y narración son campos distintos; cambiar la voz deja la toma pendiente hasta actualizarla.

La selección se sincroniza al guardar sin enviar mensajes. Cuando sigas conversando aquí, el contexto seleccionado está disponible en `/api/companion/context`. Al pulsar **Enviar feedback a este chat**, se utiliza el comando oficial de Codex `queue` con el ID de esta conversación. El editor muestra un recibo de entrega; la respuesta se lee en este chat. Si Codex tiene una respuesta en curso, puede procesar el feedback después de ella. Si una interrupción pausa la cola, continúa la conversación en Codex.

El vínculo se establece al arrancar desde esta conversación mediante `CODEX_THREAD_ID` y se conserva en `.studio/companion/binding.json` para siguientes arranques desde terminal. Un ID explícito de otra conversación al arrancar actualiza el vínculo a esa conversación. El navegador no puede cambiar el destino de un envío. Se requiere la instalación local de Codex compatible con `codex queue`.

## ElevenLabs del chat

**No necesitas introducir otra clave API en el editor.** La acción **Pedir voz en este chat** envía una solicitud aquí; el asistente utiliza el conector ElevenLabs que ya está disponible en la conversación. Conserva la voz aprobada, la dirección cubana/latina y el cierre pronunciado «Inteligencia artificial al día».

Enviar la solicitud no significa que ya se haya generado el audio. Aquí se realiza la generación real, se revisa la toma y se guarda en el proyecto junto con los captions medidos. ElevenLabs consume la cuota de la cuenta conectada cuando se genera audio. Los audios anteriores se pueden escuchar y exportar sin regenerarlos. El editor también permite subir un archivo de voz.

## Exportación

**Comprobar** ejecuta las verificaciones reales de HyperFrames. **Exportar video** guarda, compone, comprueba en modo estricto, produce snapshots y renderiza el MP4. Hay progreso, registro y cancelación. El enlace distingue el MP4 de la revisión actual de una exportación anterior. Los archivos finales quedan en `out/`; chat/recibos/revisiones locales quedan en `.studio/`, ignorado por Git.

## Guardar desde esta conversación

Para evitar que chat y editor sobrescriban cambios simultáneos, todas las ediciones del modelo deben pasar por **la misma API del servidor**:

- `GET /api/projects/:id`: leer la revisión actual.
- `PUT /api/projects/:id`: JSON con `baseRevision`, campos del episodio, captions, estilo y título. Un conflicto devuelve409 y conserva la edición actual.
- `POST /api/projects/:id/audio`: `baseRevision`, `sceneIndex`, `filename`, `base64` y opcionalmente `sceneCaptions` con tiempos locales al audio, sin offset. La API mide la toma y guarda una revisión coherente.
- `POST /api/projects/:id/companion/requests/:requestId`: `{status:'completed'|'failed',note:'resultado'}` para mostrar el resultado real de una petición.

No crear otra instancia de `createStore` ni escribir directamente los JSON desde el chat mientras el editor esté abierto. La vista se refresca al detectar una revisión guardada y conserva ediciones manuales pendientes mediante resolución de conflictos.

```bash
npm run studio:test
npm run studio:build
```
