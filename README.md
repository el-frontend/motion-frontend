# motion-frontend

Idea o guion → video MP4, escrito por Claude (Opus 5.5) como HTML + GSAP y renderizado de forma
determinista con [HyperFrames](https://github.com/heygen-com/hyperframes).

## Uso (desde Claude Code en esta carpeta)

```
/video Un reel de 20s explicando por qué el café de especialidad es más caro. Estilo neon-night.
/video <pega aquí tu guion>            # respeta tu guion, decide lo visual
/nuevo-estilo algo como los títulos de Apple TV, mucho blur y calma
```

Claude escribe el guion y los keyframes, **para a que los apruebes**, compone, verifica con
`check` + snapshots, y renderiza a `out/<slug>.mp4`.

## Cola de reels en Codex

Abre la nota `ELFrontend/Reels/Cola de reels` en la bóveda `elfrontend`. Pega un enlace por
línea bajo **Cola**. Para personalizar un reel puedes escribir
`- [ ] URL | idea | ruta de una carpeta o video`. Por defecto busca tomas en
`~/Documents/youtube/Videos/Yo Oficina`.

- `$make-video-clon 2` toma los dos próximos pendientes en orden y prepara una revisión conjunta.
- `$make-video-clon lista` consulta la cola sin modificarla.
- `$make-video-clon continuar` retoma los trabajos abiertos. Añade un ID para elegir uno.

El enlace de estado de la nota lleva al historial del reel, el MP4 y la descripción sugerida
para Instagram. La publicación es manual. Para cambiar las carpetas, configura `REELS_DIR`
(carpeta que contiene la nota) o `REELS_MEDIA` (material predeterminado) en el entorno de Codex.

## Estilos

```bash
npm run styles
```

| id | look |
|----|------|
| `swiss-kinetic` | Tipografía suiza, un rojo, grid, cortes secos. Explicadores y datos. |
| `neon-night` | Nocturno 9:16, cian/magenta con glow, cortes en el beat. Reels/TikTok. |
| `warm-film` | Documental cálido, serif, grano, disoluciones lentas. Historias. |
| `el-frontend-v2` | Identidad actual de ElFrontend para reels. Naranja #FC5F01, blanco, carbón, Inter y placas de vidrio claro. |
| `el-frontend` | Identidad anterior en morado y Saira, conservada para las plantillas clásicas de Studio. |
| `noticias-liquid-glass` | Vidrio translúcido, reflejos, tonos suaves y paneles flotantes. |
| `noticias-elfrontend-web` | Identidad actual de elfrontend.com: marfil, coral, tarjetas bento y Bricolage Grotesque. |
| `noticias-modern-editorial` | Negro y lima, titulares monumentales y movimiento editorial rápido. |
| `claude-closed` | Reencuadres de una misma toma, papel de cuaderno, notas manuscritas y capturas superpuestas. |

Cada estilo es `styles/<id>/frame.md`: tokens de marca (formato design-spec de HyperFrames) + un
bloque `motion` con eases, tiempos, transiciones y pacing.

Los tres estilos de noticias están guardados con fuentes locales y muestras renderizadas. Se pueden
reutilizar con `npm run new -- <slug> --style <id> --format portrait --duration 55`.
La comparación y los archivos de ejemplo están documentados en
`templates/noticias-ia/COMPARATIVA.md`. Los tres estilos están aceptados; la elección para cada video
es independiente y no cambia videos anteriores.

## Comandos

### Motion Studio local

`npm run studio` abre el editor visual en **http://127.0.0.1:5173**: estilos, escenas, captions,
chat con Codex, versiones, voz de ElevenLabs y exportación MP4. La primera vez instala sus
dependencias con `npm --prefix studio ci`. Consulta [la guía de Studio](studio/README.md) para
conectar ElevenLabs y trabajar con nuevos boletines.

```bash
npm run new -- <slug> --style <id> [--format landscape|portrait|square] [--duration 30]
npm run check -- <slug>
npm run snapshot -- <slug> [--at 1,2.5,4]
npm run preview -- <slug> --background
npm run render -- <slug>
npm run doctor
```

Requisitos: Node ≥ 22, ffmpeg. Chrome headless lo descarga HyperFrames.
Opcional para voz/música local: `npm run doctor` indica qué instalar (whisper-cpp, Kokoro).

## Medios locales

Los montajes que usan grabaciones de producción requieren sus archivos originales en las rutas
indicadas por cada proyecto. Las referencias de video, los clips de producción y las exportaciones
se guardan localmente. `videos/demo-swiss` es un ejemplo autocontenido hecho por código.

Las licencias de recursos de terceros están en [`licenses/`](licenses/).
