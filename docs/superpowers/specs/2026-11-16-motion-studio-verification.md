# Motion Studio — verificación de la primera versión

Sustituida la conexión independiente por el modo acompañante el17 de noviembre: véase 2026-11-17-motion-studio-companion-verification.md.

Fecha: 16 de noviembre de 2026. Alcance aprobado en `2026-11-16-motion-studio-design.md`.

## Resultado

Aplicación local implementada en `studio/`; inicio con `npm run studio`, interfaz en http://127.0.0.1:5173 y API en loopback4310. Los tres packs aceptados están disponibles. El piloto original conserva sus archivos; las pruebas de interacción y exportación se hicieron en la copia independiente `studio-demo-noticias` («Noticias IA · Estudio»).

## Evidencia

- 72 pruebas de Node pasan: persistencia, revisiones, conflictos, rutas/symlinks, trabajos/procesos/cancelación, render compartido, HTTP/Range, JSON-RPC y generación de voz con proveedor simulado.
- TypeScript y build Vite pasan con dependencias fijadas en package-lock.json.
- Revisión de cumplimiento y revisión de calidad: corregidos validación de propuestas, temporales inseguros, concurrencia de chat, cancelación inicial, respuestas de permisos, reanudación de conversaciones, exportaciones obsoletas, runtime de previews nuevos y cierre de grupos de procesos.
- Codex App Server real: autenticación ChatGPT confirmada; dos turnos reales de chat contextual desde el navegador aplicaron escala108 % y107 % al titular, conservando texto y narración. Una prueba adicional en proyecto temporal verificó respuesta y edición visual.
- Recorrido real en Chrome: abrir proyecto, seleccionar ElFrontend Web, editar titular y caption, guardar, enviar feedback contextual, deshacer la revisión del agente y recargar. La URL recuerda el proyecto y los cambios persisten.
- Cambiar estilo no reemplaza el guion ni los captions. El renderizador cubre seis tipos de escenas; checks de los tres estilos y del estilo original revisados durante su desarrollo.
- Prueba negativa real: un titular demasiado largo al108 % produjo solapamiento; la exportación se detuvo con el diagnóstico de HyperFrames y no promovió un MP4 inválido.
- Prueba positiva real desde «Exportar video»: check estricto limpio, snapshots de las seis escenas revisados y render completado. Resultado `out/studio-demo-noticias.mp4`:55s,1080×1920, pista de video y audio. Los frames decodificados a2s y18.6s se revisaron, además del contacto de snapshots.
- El badge muestra «MP4 anterior» tras una revisión nueva y «MP4 actualizado» al deshacer hacia la revisión exportada.

## Conexión pendiente del usuario

ElevenLabs aparece «Pendiente de configuración». ID de voz aprobada `LqnEYgJLHSN1Z5tioaXr`, modelo `eleven_v4` y dirección cubana/latina conservados. Los audios existentes se reproducen y exportan. No se ejecutaron llamadas pagadas para probar la integración nueva: generación y transcripción se probaron con HTTP simulado y ffprobe real. Una toma nueva requiere una clave válida y acceso a la voz/modelo en esa cuenta; la app permite introducirla en «Estudio local».

## Archivos de referencia

- Guía de uso: `studio/README.md`.
- Exportación de prueba: `out/studio-demo-noticias.mp4`.
- Frames decodificados: `out/studio-qa/render-2s.png` y `render-18s.png`.
- Snapshots: `videos/studio-demo-noticias/.hyperframes/artifacts/snapshots/`.
- Revisiones y conversación: `.studio/projects/studio-demo-noticias/` (ignorado por Git).
