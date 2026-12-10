# Guion — ¿Cómo funciona internet?

Estado: guion y keyframes aprobados; composición, voz y render terminados y verificados. Duración final: 63,9 s. Los tiempos de la tabla son de planificación; `scene-plan.json` registra el montaje sincronizado.

Reel de Instagram · 1080 × 1920 · objetivo 66 s, ajustable a la voz real. Estilo `el-frontend`, según `frame.md`: negro/petróleo, morado de acción, labels lilac, Saira y paneles a 20°. Zona segura: y = 269–1536 px; margen horizontal de 80 px.

## Escenas y beat sheet

Tiempos orientativos, pendientes del audio aprobado. Cada escena tiene entrada, lectura y resolución. Hook visible antes de 1,2 s. Push diagonal entre pasos; slant wipe de 0,9 s al cambiar de sección, con el corte en su punto medio. Sin música de fondo por ahora: voz y efectos puntuales para mantener claros los términos.

| Tiempo | En pantalla | Visual / acción |
|---|---|---|
| 0–4 | ¿Cómo llega una web? | Navegador con elfrontend.com; Enter dispara una señal hacia la red. |
| 4–9 | Red de redes | Casa, móvil y servidor se conectan; se descubren más redes. |
| 9–14 | Cables · fibra · antenas | La señal recorre cada medio, con etiquetas breves. |
| 14–19 | 1 · IP | Dirección 203.0.113.7 sobre el dispositivo; rótulo «ejemplo». |
| 19–24 | 2 · DNS | elfrontend.com → IP ilustrativa; nota «no es la IP real del sitio». |
| 24–29 | 3 · Paquetes | Un mensaje se divide en seis piezas numeradas (ejemplo). |
| 29–34 | Origen → destino | Se despliega la etiqueta de un paquete. |
| 34–39 | 4 · Routers | Los routers pasan el paquete entre redes; se ilumina el siguiente enlace. |
| 39–44 | Las rutas pueden variar | Dos paquetes recorren caminos distintos del mismo esquema. |
| 44–49 | También bajo el mar | El mismo paquete cruza un cable de fibra bajo el océano; sin estadísticas. |
| 49–54 | 5 · TCP / ordenar | Llegan 3, 1, 5, 2, 6 y se ordenan; falta el 4. Label «ejemplo con TCP». |
| 54–59 | Falta una → reenviar | Aparece «¿4?»; llega la pieza y se completa el mensaje. |
| 59–62 | Nombre → IP → paquetes → destino | Se reconstruye la página en el navegador del inicio. |
| 62–66 | Sígueme para más | Medio segundo de respiro; outro existente de marca y CTA Sígueme → Siguiendo. |

## Cuatro keyframes para aprobar

1. **2 s** — Fondo negro, titular blanco «¿Cómo llega una web?», navegador petróleo y una única señal morada saliendo de Enter. Dominio legible. Sin intro de logo.
2. **22 s** — Dominio y dirección de ejemplo unidos por flecha lilac. Paso 2 en play-card morada con sombra dura. Nota de IP ilustrativa dentro de la zona segura.
3. **42 s** — Red blanca sobre petróleo; rutas morada y lilac, con paquetes numerados. Titular «Las rutas pueden variar». Sin velocidades ni mapas inventados.
4. **57 s** — Paquetes 1–6 ordenados; la pieza 4 entra y recompone el mensaje. Solo la pieza activa tiene protagonismo morado. Label «Ejemplo con TCP».

## Voz para grabar o generar en ElevenLabs

Tono conversacional, claro y curioso al inicio. Pausas breves entre conceptos. Leer solo el texto de abajo; versión limpia en `voz-para-grabar.txt`.

> Abres una web. ¿Cómo llegan sus datos hasta ti?
>
> Internet es una red de redes conectadas por cables, fibra y antenas.
>
> Para encontrar el destino necesitas una dirección: la IP.
>
> Tú escribes un nombre, como el frontend punto com. El DNS permite encontrar la dirección IP asociada a ese nombre.
>
> Los datos no viajan como un bloque gigante: se dividen en paquetes con información de origen y destino.
>
> Los routers los van pasando de una red a otra. Los paquetes pueden recorrer rutas distintas.
>
> Parte de ese recorrido puede cruzar océanos por cables de fibra bajo el mar.
>
> Cuando se usa TCP, este mantiene los datos en orden y permite recuperar los que no llegaron.
>
> Tu dispositivo recibe los datos y el navegador construye la página.
>
> Nombre, dirección, paquetes y rutas. Así funciona internet.
>
> Sígueme para más.

## Revisión técnica y producción

No prometer una latencia universal ni presentar TCP como obligatorio para todo el tráfico. IPs, rutas y números de paquetes son ilustrativos. Se retiran las cifras de cables y tráfico; se conserva el concepto de fibra submarina del brief. Pronunciación: IP «i pe», DNS «de ene ese», TCP «te ce pe».

Fuentes de contraste: [Cloudflare: cómo funciona internet](https://www.cloudflare.com/en-gb/learning/network-layer/how-does-the-internet-work/). Los conceptos de pantalla proceden del brief existente; no se incorporan estadísticas nuevas.

Voz final autorizada por el usuario: ElevenLabs MCP, voz Andrés en español latino. Narración en `assets/vo/narracion.mp3`; se ajustaron los cortes a sus tiempos de palabra. Check, snapshots y render verificados; procedencia en `assets/vo/procedencia.json`.
