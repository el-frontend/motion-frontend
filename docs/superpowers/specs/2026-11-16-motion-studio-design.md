# Motion Studio — aplicación visual local

Estado: alcance y diseño aprobados por el usuario el 16 de noviembre de 2026. Los tres estilos están guardados y aceptados. Primera versión implementada y verificada; ejecución local en el Mac confirmada. Dirección corregida el17 de noviembre: editor acompañante de este mismo chat; ElevenLabs se usa desde el conector de la conversación, sin clave nueva en el editor. Véase 2026-11-17-motion-studio-companion-design.md.

## Objetivo

Hacer visual el flujo de este repositorio: resumen de Dottie → guion → selección de estilo → composición → voz y captions → revisión con chat → MP4. Reutilizar los videos, assets, estilos y motor HyperFrames existentes.

## Experiencia propuesta

Una aplicación web local que se abre en el navegador del Mac. Nombre provisional: Motion Studio. Interfaz en español, con superficies claras, tipografía de ElFrontend y coral para selección y acciones.

### Biblioteca

- Proyectos reales de `videos/`, con miniatura, título y estado de la última exportación.
- Botón «Nuevo video»: pegar el resumen de Dottie, elegir duración y estilo, preparar un borrador para revisar.
- Galería con Liquid Glass, ElFrontend Web y Moderno Editorial: muestra animada, nombre y descripción; los tres disponibles, sin elección predeterminada permanente.
- Cambiar de estilo conserva los textos, las noticias, el guion y los tiempos del proyecto.

### Editor

- Izquierda: biblioteca de estilos y acceso a proyectos.
- Centro: previsualización vertical con reproducción, pausa y búsqueda por segundo.
- Abajo: escenas en orden, selección de escena, duración y posición de reproducción.
- Derecha: pestañas «Editar» y «Chat».
- Barra superior: nombre del proyecto, estado de guardado, deshacer/rehacer, comprobar y exportar.
- Cambios guardados en disco, conservados al cerrar y reabrir el navegador.

### Textos

- Editar titular, dato principal, texto secundario, fuente y narración por escena.
- Separar el texto visual de la voz: cambiar un titular no obliga a regenerar la narración.
- Al cambiar la narración, marcar la voz como pendiente de actualización. La app no debe presentar el audio anterior como una toma nueva.
- Mostrar una advertencia específica cuando un texto no cabe o una escena excede el audio disponible; la exportación valida el resultado con HyperFrames.

### Captions

- Lista editable con inicio, fin y texto.
- Hacer clic en un caption lo selecciona y lleva el reproductor a ese momento.
- Editar, añadir, dividir o eliminar fragmentos.
- Validar tiempos positivos, orden, límites del video y solapamientos. Los cambios válidos actualizan la vista previa.
- No regenerar voz por cambios de ortografía o segmentación de captions.

### Voz

- Reutilizar la voz ya generada en los proyectos existentes.
- Guardar la preferencia cubana/latina aprobada; el cierre hablado desarrolla «Inteligencia artificial al día».
- Controles para escuchar la toma y reemplazar un archivo de audio.
- Integración de generación con ElevenLabs desde el servidor local. Cuando esa conexión necesite configuración, mostrar su estado real y una acción de conectar; no simular generaciones ni usar otra voz automáticamente.
- Ajustar escenas al audio medido. Si cambia la duración de una escena, actualizar de forma coherente sus captions y los inicios de las siguientes.

### Chat contextual

- Una conversación persistente por proyecto dentro del estudio.
- Cada mensaje puede incluir escena seleccionada, segundo actual, texto, estilo y cambios recientes; el usuario ve ese contexto adjunto.
- Ejemplos: «Haz este título más grande», «La transición es muy brusca», «Pronuncia inteligencia artificial completo», «Compara estos dos estilos».
- Respuesta en streaming, estado de trabajo y posibilidad de detener el turno.
- Conectar con Codex local mediante App Server y la sesión de ChatGPT disponible en el Mac. No requerir una clave de OpenAI para este modo.
- Mostrar y resolver las solicitudes de aprobación o aclaración del agente; no aprobarlas silenciosamente.
- Registrar las revisiones aplicadas y permitir volver al estado anterior.
- Tras cambios del agente, refrescar los archivos y la previsualización del proyecto. Conservar ediciones manuales mediante una revisión base y detectar si quedaron obsoletas antes de sobrescribir.

### Comprobación y exportación

- Comprobar: ejecutar el pipeline real de lint/runtime/layout/contraste y presentar el resultado.
- Exportar: guardar la revisión, generar la composición y renderizar con el CLI fijado en el repositorio.
- Mostrar progreso real, errores legibles, detener un trabajo y descargar o abrir el MP4 terminado.
- Diferenciar «vista previa con cambios» de «último MP4 exportado» para no mostrar un archivo viejo como si incluyera los últimos ajustes.
- Mantener el criterio de terminado: check limpio, snapshots revisables y render verificado.

## Arquitectura propuesta

Aplicación local en `studio/`, con cliente React + TypeScript y servidor Node. El backend sirve únicamente en loopback, lee el catálogo de estilos y los proyectos, guarda archivos y lanza los comandos existentes. Un solo comando desde la raíz: `npm run studio`.

Componentes con responsabilidades separadas:

| Unidad | Responsabilidad |
|---|---|
| Biblioteca de proyectos | Descubrir proyectos, abrirlos y crear borradores. |
| Catálogo de estilos | Leer `frame.md`, fuentes y muestras reales. |
| Modelo de episodio | Textos, estilos, escenas, captions, voz y revisiones. |
| Previsualización | Representar el estado editable y su posición temporal. |
| Adaptadores HyperFrames | Generar HTML, comprobar, capturar y renderizar. |
| Trabajos | Progreso, cancelación y resultado de check/render/voz. |
| Puente Codex | Autenticación disponible, conversación y eventos del agente. |
| Persistencia | Escrituras atómicas, historial y detección de conflictos. |

Los JSON estructurados del boletín son el primer formato editable completo. Los videos anteriores sin modelo estructurado siguen apareciendo en la biblioteca con su exportación y archivos disponibles; la interfaz debe indicar qué edición admite cada formato. El render existente no se sustituye por capturas del editor.

## Datos existentes que se reutilizan

- `styles/noticias-liquid-glass/frame.md` y assets.
- `styles/noticias-elfrontend-web/frame.md` y assets.
- `styles/noticias-modern-editorial/frame.md` y assets.
- `videos/noticias-ia-2026-11-16/episode.json`, `captions.json`, `timeline.json` y assets.
- Las tres muestras renderizadas y su comparación.
- Scripts de scaffold, verificación, snapshots y exportación fijados en el proyecto.

El adaptador de los nuevos estilos debe cubrir todas las escenas del boletín, no solo las muestras de Qwen. Estilo y contenido se almacenan por separado; los generadores actuales de muestra sirven como referencia visual.

## Validación de la primera versión

1. Abrir el proyecto del 16 de noviembre y ver sus datos reales.
2. Elegir cualquiera de los tres estilos sin perder guion o captions.
3. Modificar un titular y un caption, guardar, recargar y comprobar que persisten.
4. Elegir una escena y enviar feedback con su contexto al chat del estudio.
5. Aplicar un cambio, ver su revisión y deshacerlo.
6. Ejecutar check y render desde la aplicación, mostrando progreso real.
7. Obtener un MP4 que incluya el estilo y las modificaciones guardadas.
8. Mostrar claramente cualquier conexión pendiente de configuración.

## Decisiones adoptadas y alternativas

Confirmado por el usuario: ejecución local en su Mac y conservación de los tres estilos. Se recomienda empezar como web local para integrarse con los archivos y herramientas actuales. Un contenedor de escritorio puede añadirse después; no es necesario para el editor. Una versión alojada requeriría resolver almacenamiento y trabajos de render remotos, y no es el destino solicitado.

No se añade publicación en redes, programación diaria, colaboración multiusuario ni edición de video general: el primer producto se concentra en crear y revisar estos boletines.

## Referencia técnica consultada

[Codex App Server — documentación oficial](https://learn.chatgpt.com/docs/app-server). El Mac tiene Codex instalado y una sesión de ChatGPT iniciada; la compatibilidad de las operaciones usadas se comprobará contra el protocolo de la versión instalada durante la implementación.
