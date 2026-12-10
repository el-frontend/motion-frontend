# Verificación del piloto IA al día

- MP4: `/Users/chao/Documents/projects/motion-frontend/out/noticias-ia-2026-11-16.mp4`.
- Duración: 55 s; resolución: 1080×1920; 30 fps; video H.264, audio AAC a 48 kHz.
- Check estricto limpio: lint, runtime, layout y contraste sin errores ni advertencias; navegador ejecutado.
- Snapshots revisados: apertura, dos fases de cada noticia y cierre; además, límites de cambios de subtítulo.
- Frames decodificados del MP4 revisados: 8, 30, 51 y 53 s.
- Audio final: -16.01 LUFS integrados, pico real -3.68 dBTP.
- Voz: ElevenLabs v4, Carlos Chao clonada; dirección cubana aprobada. Sin modificación de velocidad.
- Corrección solicitada: el cierre pronuncia «Inteligencia artificial al día»; en pantalla conserva «IA AL DÍA».
- 19 subtítulos completos, sin tags de dirección ni solapamientos.
- Evidencia: `qa/check.json`, `qa/ffprobe.json`, `qa/audio-final.json`, `qa/exportacion-verificada.json`, `qa/render.log`.
- Próxima iteración posible: afinar la pausa entre noticias tras revisar el ritmo del piloto.
