# Brief — reel-que-es-un-request-http

- **Estilo:** el-frontend · **Formato:** portrait 1080x1920 (Reel) · **Duración:** objetivo 70s (se ajusta al audio) · **Idioma:** es
- **Voz en off:** ElevenLabs MCP · Andrés (español latino), modelo eleven_v4 · `assets/vo/narracion.mp3`.
- **Tono:** educativo (anatomía del mensaje, ejemplos de código reales y legibles).

## Idea
Qué es un request HTTP y cómo funciona: petición (método, URL, headers, body) → respuesta (código de estado, contenido) y HTTPS.

## Mensaje clave
HTTP es una conversación de pregunta y respuesta entre navegador y servidor.

## Hechos / datos verificados (RFC 9110 / MDN)
- HTTP es el protocolo de comunicación cliente ↔ servidor de la web; modelo petición/respuesta.
- Request: método (GET leer, POST crear/enviar, PUT reemplazar/actualizar, DELETE borrar), URL/ruta, headers (p. ej. `Accept`, `User-Agent`, `Authorization`), body opcional (p. ej. JSON de un formulario).
- Response: código de estado (2xx éxito — 200 OK; 4xx error del cliente — 404 Not Found; 5xx error del servidor — 500), headers (`Content-Type`), body (HTML, JSON, imagen…).
- HTTPS = HTTP sobre TLS: el contenido viaja cifrado.
- Una página carga muchos recursos, cada uno con su propio request.

Dominios de ejemplo: `example.com` / `api.example.com` (reservados para documentación).

## Restricciones
Safe area Instagram. Cierre outro-shorts "Sígueme" → "Siguiendo".

## Estado de producción — 12 de noviembre de 2026
Guion y keyframes aprobados por el usuario. Composición terminada; narración de ElevenLabs MCP, voz Andrés en español latino. Montaje sincronizado con tiempos de palabra de ElevenLabs Scribe. Duración final: 75,4 s. Check sin errores ni advertencias, snapshots revisados y render 1080 × 1920, 30 fps, H.264/AAC. Texto de publicación en `caption-instagram.txt`; tiempos reales en `scene-plan.json` y procedencia de voz en `assets/vo/procedencia.json`.
