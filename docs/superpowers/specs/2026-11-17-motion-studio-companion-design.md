# Motion Studio — editor visual de este chat

Dirección confirmada por Carlos el17 de noviembre: editor como complemento de esta conversación, con feedback enviado directamente a este mismo chat. La conexión de ElevenLabs pertenece al chat; no se pide otra clave en el editor.

El editor conserva biblioteca, tres estilos, escenas, captions, historial y exportación. Los archivos compartidos siguen en el repositorio. La selección guardada se sincroniza sin iniciar mensajes; feedback y petición de voz son acciones explícitas del usuario.

El servidor usa el comando oficial `codex queue --thread <id> --message <texto> --resume` y la conversación existente. El destino se toma de CODEX_THREAD_ID al arrancar desde Codex y queda en .studio/companion/binding.json para próximos arranques en terminal. Un nuevo CODEX_THREAD_ID explícito reemplaza un vínculo anterior. El navegador no puede elegir otros chats ni enviar argumentos arbitrarios al ejecutable.

El feedback incluye proyecto, revisión, escena, segundo y caption. Se conserva un recibo de envío; las respuestas y aprobaciones se leen en este chat. No se presenta una respuesta local de otro agente como si procediera de esta conversación. Las solicitudes de voz llegan aquí, donde se usa ElevenLabs conectado y se guarda el audio real mediante la API del editor.

Los guardados desde chat y navegador pasan por el mismo servidor HTTP con baseRevision: evita dos instancias de persistencia escribiendo en paralelo. El editor detecta las revisiones guardadas y las incorpora con deshacer o muestra conflicto si hay ediciones manuales pendientes. La finalización del feedback se notifica a su recibo mediante la API del servidor.

Verificación: probar envío real a este chat; guardar/recargar y recibir cambios desde la API; estados de entrega y error; dirección del chat fijo; ausencia de claves en el flujo principal; preservar callbacks que terminan durante la entrega; build y pruebas de servidor.
