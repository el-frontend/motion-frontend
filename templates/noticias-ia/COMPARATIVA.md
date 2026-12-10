# Tres estilos para escoger

El usuario solicitó tres ejemplos antes de elegir el estilo definitivo de la serie. Las propuestas se comparan con la misma noticia de Qwen4-Max, voz cubana previamente aprobada, subtítulos y duración de 12.4 s. El boletín completo anterior se conserva y no se ha aplicado ninguna de estas opciones a sus 55 s.

| Opción | Estilo | Dirección | Movimiento |
|---|---|---|---|
| 1 | `noticias-liquid-glass` | Vidrio translúcido, reflejos, azul suave y formas desenfocadas detrás del panel. | Panel que flota y se asienta; capas de fondo derivan con suavidad. |
| 2 | `noticias-elfrontend-web` | Identidad actual de [elfrontend.com](https://www.elfrontend.com/): marfil, coral, tarjetas bento, Bricolage Grotesque y Geist. | Las tarjetas encajan con un pequeño escalonado y conservan su geometría durante la lectura. |
| 3 | `noticias-modern-editorial` | Negro tinta y lima, titulares monumentales y tipografía editorial asimétrica. | Máscaras rápidas y barridos limpios, con un anillo técnico lento como contrapunto. |

Referencia web consultada el 16 de noviembre de 2026. Los colores se extrajeron de los tokens CSS `.v4`; fuentes y captura de referencia guardadas en `styles/noticias-elfrontend-web/`. Se adapta la identidad a un video vertical; no se reproduce una captura de pantalla como composición.

## Proyectos y salidas

- `videos/muestra-noticias-liquid-glass/` → `out/muestra-noticias-liquid-glass.mp4`.
- `videos/muestra-noticias-elfrontend-web/` → `out/muestra-noticias-elfrontend-web.mp4`.
- `videos/muestra-noticias-modern-editorial/` → `out/muestra-noticias-modern-editorial.mp4`.
- Comparación simultánea: `out/noticias-ia-comparativa-estilos.mp4`.

Los tres estilos se guardan en `styles/<id>/frame.md` y sus assets son locales. El generador de las muestras es `scripts/build-news-style-options.py`. Cada proyecto incluye guion, brief, check, snapshots y render.

La igualdad del audio fuente está comprobada por SHA-256 en `comparativa-estilos.json`. Se reutilizó la voz existente; no se realizaron nuevas generaciones en ElevenLabs para esta comparación.

## Estilos aceptados

El usuario aceptó los tres estilos el 16 de noviembre de 2026 y pidió conservarlos para seleccionarlos
visualmente desde una aplicación local. Los tres están disponibles como packs independientes en
`styles/`, con sus fuentes y lenguaje de movimiento. Cada video puede escoger uno sin modificar
los otros ni los videos ya creados.
