# Guion — ¿Qué es un request HTTP?

Estado: guion y keyframes aprobados; composición, voz y render terminados y verificados. Duración final: 75,4 s. Los tiempos de la tabla son de planificación; `scene-plan.json` registra el montaje sincronizado.

Reel de Instagram · 1080 × 1920 · objetivo 70 s, ajustable a la voz real. Estilo `el-frontend`, según `frame.md`: negro/petróleo, morado de acción, labels lilac, Saira y paneles a 20°. Zona segura: y = 269–1536 px; margen horizontal de 80 px.

## Escenas y beat sheet

Tiempos orientativos, pendientes del audio aprobado. Cada escena tiene entrada, lectura y resolución. Hook visible antes de 1,2 s. Push diagonal entre pasos; slant wipe de 0,9 s al cambiar de sección, con el corte en su punto medio. Sin música de fondo por ahora: voz y efectos puntuales para mantener claros los términos.

| Tiempo | En pantalla | Visual / acción |
|---|---|---|
| 0–4 | Tu navegador envía un mensaje | Navegador, sobre morado y servidor; mensaje en movimiento antes de 1,2 s. |
| 4–9 | Request → response | Flechas de ida y vuelta; label «petición HTTP». |
| 9–14 | 1 · Método | Se escribe GET /usuarios HTTP/1.1. GET resaltado; label «ejemplo HTTP/1.1». |
| 14–19 | GET pedir · POST enviar | Métodos por turnos sobre el mismo recurso. |
| 19–23 | PUT reemplazar · DELETE borrar | Las acciones se sustituyen en el mismo panel, sin cuadrícula. |
| 23–28 | 2 · URL | https://api.example.com/usuarios: se destacan servidor y ruta. |
| 28–33 | 3 · Headers | Accept: application/json; nota «formato aceptado». |
| 33–38 | 4 · Body / opcional | Cambia a POST; Content-Type: application/json y body { "nombre": "Ana" }. |
| 38–42 | Petición enviada | Recorrido método → recurso → headers → body; el mensaje viaja al servidor. |
| 42–47 | Response / 200 OK | Respuesta ilustrativa a GET /usuarios; código y JSON legibles. Se identifica el GET para no vincular 200 al POST anterior. |
| 47–52 | 404 · 500 | Alternativas por turnos en el mismo renglón: no encontrado, error del servidor. |
| 52–57 | HTML · JSON · imágenes | Se muestran posibles tipos de contenido de respuesta. |
| 57–61 | HTTPS | El contenido del mensaje se envuelve con candado mientras viaja entre extremos. |
| 61–64 | Una web → muchos requests | Lista Network ilustrativa: documento, estilos, script e imagen; sin métricas. |
| 64–66 | Petición → respuesta | Vuelta al esquema navegador/servidor. |
| 66–70 | Sígueme para más | Medio segundo de respiro; outro existente de marca y CTA Sígueme → Siguiendo. |

## Cuatro keyframes para aprobar

1. **2 s** — Fondo negro, navegador a la izquierda y servidor a la derecha. Sobre morado entre ambos; titular «Tu navegador envía un mensaje». Contenido dentro de zona segura.
2. **31 s** — Panel petróleo con GET /usuarios HTTP/1.1, Host: api.example.com y Accept: application/json. Accept resaltado en lilac. Label «3 · Headers». GET sin body.
3. **45 s** — HTTP/1.1 200 OK y respuesta JSON. Label «Ejemplo GET /usuarios». 404 y 500 aparecerán después como alternativas en el mismo renglón.
4. **59 s** — Mensaje envuelto con candado durante el tránsito cliente/servidor. Titular «Contenido cifrado en tránsito». Sin prometer ocultar toda la metadata.

## Voz para grabar o generar en ElevenLabs

Tono conversacional, claro y curioso al inicio. Pausas breves entre conceptos. Leer solo el texto de abajo; versión limpia en `voz-para-grabar.txt`.

> Tu navegador envía un mensaje cada vez que pide una página. Se llama request HTTP.
>
> Es una petición al servidor, que contesta con una respuesta.
>
> Vamos por partes. El método dice qué quieres hacer: GET para pedir datos, POST para enviarlos, PUT para reemplazarlos y DELETE para borrarlos.
>
> La URL indica a qué recurso le hablas, por ejemplo, la lista de usuarios.
>
> Los headers llevan información extra, como el formato que aceptas.
>
> Y el body contiene los datos que envías, como un formulario. No todas las peticiones lo necesitan.
>
> El servidor responde con un código: doscientos, todo bien; cuatrocientos cuatro, no encontrado; quinientos, error del servidor.
>
> También puede devolver contenido: HTML, JSON o imágenes.
>
> Con HTTPS, el contenido viaja cifrado entre el cliente y el servidor.
>
> Una página puede necesitar muchos requests para cargar sus recursos.
>
> Petición y respuesta. Eso es HTTP.
>
> Sígueme para más.

## Revisión técnica y producción

El body es opcional; GET no lleva body en el ejemplo. PUT expresa reemplazo. HTTP/1.1 es la representación educativa del mensaje, no la codificación de HTTP/2 o HTTP/3. El ejemplo 200 se vincula a GET, no al POST anterior. HTTPS cifra el contenido en tránsito, sin ocultar toda la metadata. Pronunciación: HTTP «hache te te pe», HTTPS «hache te te pe ese», URL «u erre ele», JSON «yéison».

Fuentes de contraste: [MDN: visión general de HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview) y [mensajes HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Messages). Los conceptos de pantalla proceden del brief existente; no se incorporan estadísticas nuevas.

Voz final autorizada por el usuario: ElevenLabs MCP, voz Andrés en español latino. Narración en `assets/vo/narracion.mp3`; se ajustaron los cortes a sus tiempos de palabra. Check, snapshots y render verificados; procedencia en `assets/vo/procedencia.json`.
