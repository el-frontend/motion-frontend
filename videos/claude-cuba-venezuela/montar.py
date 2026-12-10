"""Genera la línea de tiempo HyperFrames y el SRT desde las marcas de cámara."""
from html import escape
import json
from pathlib import Path
from voz import mezclar_voz

RAIZ = Path(__file__).resolve().parent
FPS = 30
ENTRADA_FIJA = 40
BROLL = "ElFrontend-Claude-Cuba-Venezuela/01-Reel-9x16/B-roll/MP4"
RECORTES = "ElFrontend-Claude-Cuba-Venezuela/03-Fuentes/recortes-del-PDF"
DOCUMENTO = "ElFrontend-Claude-Cuba-Venezuela/01-Reel-9x16/B-roll/PNG/R07-papel.png"

# Marcas en segundos de los archivos de cámara. Los intervalos entre
# selecciones se eliminan, manteniendo imagen y audio en sincronía.
ESCENAS = [
    ("gancho", "15-59-50", [(5.00, 9.50)], []),
    ("licini", "16-11-33", [(0.96, 7.14), (7.49, 14.30), (14.60, 16.55), (16.89, 18.17), (18.55, 22.87)], [
        (1.03, 3.76, "Un desarrollador venezolano llamado Antonio,"),
        (3.76, 5.43, "Marco Antonio Licini,"),
        (5.43, 7.11, "cuenta que publicó un video"),
        (7.52, 9.98, "diciendo que aún usaba Claude en Venezuela."),
        (9.98, 11.88, "Al enterarse de este fenómeno…"),
        (12.29, 14.25, "Y quince minutos después"),
        (14.66, 16.55, "le llegó el aviso de verificación."),
        (16.95, 18.13, "Dice que la completó,"),
        (18.64, 20.15, "subió su identidad"),
        (20.53, 22.84, "y le cerraron la cuenta completamente."),
    ]),
    ("persona", "16-03-46", [(0.91, 7.73), (8.10, 13.17), (13.55, 19.15)], [
        (1.01, 3.20, "Anthropic explica cómo"),
        (3.20, 4.81, "verificar la identidad."),
        (4.91, 7.68, "Para eso utilizan el servicio de Persona."),
        (8.16, 9.77, "Persona puede pedirte"),
        (9.77, 11.37, "un documento físico con foto,"),
        (11.58, 13.14, "una selfie en vivo."),
        (13.60, 16.23, "Y su política de este 12 de noviembre"),
        (16.23, 19.09, "deja fuera a Cuba y a Venezuela."),
    ]),
    ("cuba", "16-11-33", [(23.89, 37.04)], [
        (23.94, 26.43, "Aquí en Cuba también tengo amistades"),
        (26.43, 28.62, "que incluso hoy mismo me escribieron"),
        (29.01, 31.08, "preguntándome sobre este fenómeno"),
        (31.08, 34.14, "porque les están pidiendo identificar su cuenta,"),
        (34.17, 37.00, "incluso con VPN puesta."),
    ]),
    ("consejos", "16-14-08", [(14.13, 17.44), (17.67, 21.78), (22.27, 26.46), (29.51, 33.64), (36.59, 43.98)], [
        (14.20, 15.93, "Te sugiero entrar con VPN,"),
        (15.93, 17.43, "que ya debes estar usando."),
        (17.76, 19.48, "Evita buscar sobre Cuba"),
        (19.48, 21.69, "o te identifiques como que estás en Cuba."),
        (22.32, 24.12, "Tratar de tener la cuenta"),
        (24.12, 30.51, "a nombre de un familiar en el exterior,"),
        (30.51, 33.59, "con el que puedas hacer la verificación."),
        (36.84, 39.43, "Siempre tratar de hacer una copia local"),
        (39.43, 41.56, "de toda la información tuya"),
        (41.87, 43.89, "que quieras estar salvando en Claude."),
    ]),
    ("alternativas", "16-15-09", [(13.22, 18.67), (19.56, 22.64), (22.95, 31.85)], [
        (13.27, 16.84, "Pudieras estar probando otras herramientas."),
        (16.84, 18.66, "Tenemos Codex,"),
        (19.68, 20.48, "tenemos Devin,"),
        (20.66, 22.56, "tenemos GitHub Copilot"),
        (23.01, 25.43, "y tenemos también Antigravity."),
        (25.43, 28.98, "Muchas de esas herramientas tienen el mismo problema,"),
        (29.01, 31.82, "tienen todos estos problemas de restricciones."),
    ]),
    ("cierre", "16-17-02", [(6.22, 19.49)], [
        (6.32, 7.80, "Que eso no te detenga."),
        (8.00, 9.73, "Sigue utilizando herramientas"),
        (9.98, 11.16, "de desarrollo con IA."),
        (11.58, 13.50, "Puedes usar modelos locales"),
        (13.50, 15.53, "o modelos un poco más potentes"),
        (15.53, 17.55, "utilizando otras herramientas"),
        (17.55, 19.36, "como las que ya hablamos acá."),
    ]),
]

# Cada ventana parte de una marca en la toma de cámara. Se convierte a
# tiempo de reel con los mismos cortes que la voz y los subtítulos.
INSERTOS = {
    "licini": [(10.066667, 13.50, "R01-tiempo", 0.25)],
    "persona": [(13.55, 19.15, "R02-mapa", 0.72)],
    "consejos": [(38.13, 43.98, "R06-copia", 0.12)],
    "cierre": [(11.43, 16.80, "R08-local", 0.46)],
}

ROTULOS = {
    "licini": ("Marco Antonio Licini · Testimonio", 0.45, 7.12),
    "cuba": ("Relatos", 23.89, 37.04),
    "consejos": ("Consejos", 14.13, 36.80),
    "alternativas": ("Revisa la disponibilidad en tu región", 13.22, 31.85),
}

HERRAMIENTAS = [
    (17.12, 18.67, "Codex"),
    (19.56, 20.67, "Devin"),
    (20.67, 22.64, "GitHub Copilot"),
    (23.45, 25.75, "Antigravity"),
]

PASOS_PERSONA = [
    (5.30, 8.10, "Verificación de identidad", "seleccion", "Selección de un documento de identidad"),
    (8.10, 11.55, "Documento con foto", "captura", "Ejemplo de captura del documento"),
    (11.55, 13.55, "Selfie en vivo", "selfie", "Instrucciones y pantalla de captura de selfie"),
]

EFECTOS = [
    ("riser", "riser-gancho.wav", 0, 0.86, 0.57, 6),
    ("faaa", "faaa.wav", 0.10, 2.06, 0.87, 7),
    ("candado", "candado.wav", 0.66, 0.42, 0.24, 8),
    ("regiones", "documento.wav", 17.84, 0.40, 0.26, 6),
    ("persona", "documento.wav", 33.00, 0.40, 0.23, 6),
]


def cuadro(segundos):
    return round(segundos * FPS)


def segundos(fotogramas):
    return f"{fotogramas / FPS:.6f}".rstrip("0").rstrip(".")


def clip(inicio, fin, pista, encadena=False):
    assert fin > inicio, (inicio, fin, pista)
    duracion = segundos(fin - inicio)
    if encadena:
        # Cierra la ventana antes del siguiente inicio al serializar tercios de cuadro.
        duracion = f"{float(segundos(fin)) - float(segundos(inicio)) - 0.000001:.6f}"
    return f'data-start="{segundos(inicio)}" data-duration="{duracion}" data-track-index="{pista}"'


def trasladar(marca, ventanas):
    marca = cuadro(marca)
    inicio = 0
    for desde, hasta in ventanas:
        if marca <= hasta:
            return inicio + max(0, marca - desde)
        inicio += hasta - desde
    return inicio


def tc(fotogramas):
    ms = round(1000 * fotogramas / FPS)
    sec, ms = divmod(ms, 1000)
    mins, sec = divmod(sec, 60)
    horas, mins = divmod(mins, 60)
    return f"{horas:02}:{mins:02}:{sec:02},{ms:03}"


def pistas_audio(duracion):
    final = duracion / FPS
    niveles = [
        (0, 0), (0.8, 0.34), (2.1, 0.40), (2.8, 0.66), (5.40, 0.76), (6.1, 0.60),
        (17.65, 0.59), (18.20, 0.69), (26.27, 0.69), (26.78, 0.61),
        (43.73, 0.61), (44.25, 0.56), (56.78, 0.56), (57.38, 0.62),
        (79.31, 0.62), (80.33, 0.72), (final - 2.6, 0.72), (final, 0),
    ]
    volumen = json.dumps({
        "version": 1,
        "lanes": [{"target": "volume", "points": [{"t": t, "v": v} for t, v in niveles]}],
    }, separators=(",", ":"))
    entrada_voz = '{"version":1,"lanes":[{"target":"volume","points":[{"t":0,"v":0},{"t":0.72,"v":0},{"t":0.8,"v":1}]}]}'
    audio = [
        f'    <audio id="voz-continua" src="assets/voz.wav" {clip(ENTRADA_FIJA, duracion, 4)} data-volume="0.9"'
        f" data-automation='{entrada_voz}'></audio>",
        f'    <audio id="musica-fondo" src="assets/sonido/fondo-suspenso.wav" {clip(0, duracion, 5)}'
        f" data-automation='{volumen}'></audio>",
    ]
    for nombre, archivo, inicio, largo, ganancia, pista in EFECTOS:
        desde = cuadro(inicio)
        hasta = desde + cuadro(largo)
        audio.append(
            f'    <audio id="efecto-{nombre}" src="assets/sonido/{archivo}" {clip(desde, hasta, pista)}'
            f' data-volume="{ganancia}"></audio>'
        )
    return audio


def escena_html(nombre, graficos):
    animacion = ""
    if nombre == "gancho":
        animacion = """
      tl.fromTo("#mapa-bloqueo", { opacity: 0, y: -180, scale: 1.62, rotateX: 23 },
        { opacity: 1, y: 0, scale: 1, rotateX: 0, duration: 0.82, ease: "power2.out" }, 0.05);
      tl.fromTo("#candado-cuba", { opacity: 0, scale: 1.26, y: -18 },
        { opacity: 1, scale: 1, y: 0, duration: 0.36, ease: "power2.out" }, 0.66);
      tl.fromTo("#onda-cuba", { opacity: 0.8, scale: 0.56 },
        { opacity: 0, scale: 1.24, duration: 0.72, ease: "power2.out" }, 0.72);
      tl.fromTo("#texto-cuba", { opacity: 0, y: 22 },
        { opacity: 1, y: 0, duration: 0.36, ease: "power2.out" }, 0.76);
"""
    return f'''<template>
  <div id="escena-{nombre}" class="capa" data-composition-id="{nombre}" data-width="1080" data-height="1920">
{chr(10).join(graficos)}
  </div>
  <script>
    (() => {{
      const tl = gsap.timeline({{ paused: true }});
      document.querySelectorAll("#escena-{nombre} .entrada").forEach(elemento => {{
        const inicio = Number(elemento.parentElement.dataset.start);
        tl.fromTo(elemento, {{ opacity: 0, y: 22 }}, {{ opacity: 1, y: 0, duration: 0.36, ease: "power2.out" }}, inicio);
      }});
{animacion}
      window.__timelines["{nombre}"] = tl;
    }})();
  </script>
</template>
'''


def montar():
    cursor = ENTRADA_FIJA
    videos = [
        f'    <img id="plano-inicial" class="clip toma" {clip(0, ENTRADA_FIJA, 0)}'
        ' src="assets/gancho-fijo.png" alt="Presentador a cámara">',
    ]
    insertos, hosts, srt, transiciones = [], [], [], []
    cortes_voz = []
    for nombre, toma, selecciones, frases in ESCENAS:
        ventanas = [(cuadro(a), cuadro(b)) for a, b in selecciones]
        duracion = sum(hasta - desde for desde, hasta in ventanas)
        ruta = f"bloqueo claude/2026-12-08 {toma}-vertical.mov"
        assert (RAIZ / ruta).is_file()
        inicio = cursor
        for i, (desde, hasta) in enumerate(ventanas, 1):
            salida = inicio + hasta - desde
            videos.append(
                f'    <video id="toma-{nombre}-{i}" class="clip toma" {clip(inicio, salida, 0, encadena=True)}'
                f' data-media-start="{segundos(desde)}"'
                f' src="{escape(ruta)}" muted playsinline></video>'
            )
            cortes_voz.append((RAIZ / ruta, desde, hasta))
            inicio = salida

        for i, (desde, hasta, recurso, recorte) in enumerate(INSERTOS.get(nombre, []), 1):
            inicio = cursor + trasladar(desde, ventanas)
            salida = cursor + trasladar(hasta, ventanas)
            id_inserto = f"inserto-{nombre}-{i}"
            assert (RAIZ / BROLL / f"{recurso}.mp4").is_file()
            assert salida - inicio + cuadro(recorte) <= cuadro(10)
            insertos.append(
                f'    <video id="{id_inserto}" class="clip inserto" {clip(inicio, salida, 1)}'
                f' data-media-start="{segundos(cuadro(recorte))}" src="{BROLL}/{recurso}.mp4" muted playsinline></video>'
            )
            transiciones.append(inicio)

        graficos = []
        for a, b, texto in frases:
            inicio = cursor + trasladar(a, ventanas)
            salida = cursor + trasladar(b, ventanas)
            if srt:
                inicio = max(inicio, srt[-1][1])
            assert salida > inicio, (nombre, texto)
            srt.append((inicio, salida, texto))
            graficos.append(
                f'    <p id="cc-{len(srt):02}" class="clip caption subtitulo" {clip(inicio - cursor, salida - cursor, 2)}>'
                f'<span>{escape(texto)}</span></p>'
            )

        if nombre == "gancho":
            graficos.append(
                f'    <div id="titular-gancho" class="clip ventana-gancho" {clip(0, cursor + duracion, 0)}>'
                '<div id="mapa-bloqueo" class="gancho"><div class="mapa-marco">'
                '<img src="assets/cuba.png" alt="Silueta de Cuba">'
                '<span id="onda-cuba" class="onda" aria-hidden="true"></span>'
                '<span id="candado-cuba" class="candado" aria-hidden="true"><i></i></span>'
                '</div><div id="texto-cuba" class="texto-mapa"><p>Claude</p><h1>Cuba · Acceso restringido</h1>'
                '</div></div></div>'
            )
        if nombre == "licini":
            desde_documento = cuadro(18) - cursor
            desde_lista = cuadro(21.15) - cursor
            graficos.extend([
                f'    <img id="politica-papel" class="clip inserto" {clip(desde_documento, desde_lista, 1)}'
                f' src="{DOCUMENTO}" alt="Política de regiones de Anthropic">',
                f'    <section id="politica-letras" class="clip evidencia" {clip(desde_lista, duracion, 1)}>'
                '<p class="fuente">Anthropic · Política oficial</p><h2>Cuba y Venezuela no figuran en la lista</h2>'
                '<div class="extractos">'
                f'<figure><figcaption>Letra C</figcaption><img src="{RECORTES}/letra-C.png" alt="Croacia y Chipre son regiones admitidas"></figure>'
                f'<figure><figcaption>Letra V</figcaption><img src="{RECORTES}/letra-V.png" alt="Ciudad del Vaticano y Vietnam son regiones admitidas"></figure>'
                '</div><p class="fuente-pie">Extractos del documento oficial</p></section>',
            ])
        if nombre == "persona":
            for i, (a, b, texto, archivo, descripcion) in enumerate(PASOS_PERSONA, 1):
                graficos.append(
                    f'    <section id="persona-paso-{i}" class="clip evidencia" {clip(trasladar(a, ventanas), trasladar(b, ventanas), 1)}>'
                    f'<p class="fuente">Persona · Ejemplo de verificación</p><h2>{escape(texto)}</h2>'
                    f'<img class="persona-pantallas" src="assets/persona/{archivo}.png" alt="{escape(descripcion)}">'
                    '<p class="fuente-pie">Centro de ayuda de Persona · Microsoft Entra ID</p></section>'
                )
        if nombre in ROTULOS:
            texto, a, b = ROTULOS[nombre]
            graficos.append(
                f'    <div id="rotulo-{nombre}" class="clip" {clip(trasladar(a, ventanas), trasladar(b, ventanas), 0)}>'
                f'<p class="rotulo entrada">{escape(texto)}</p></div>'
            )
        if nombre == "alternativas":
            for i, (a, b, texto) in enumerate(HERRAMIENTAS, 1):
                pista = 1 if i <= 2 else 3
                graficos.append(
                    f'    <div id="herramienta-{i}" class="clip" {clip(trasladar(a, ventanas), trasladar(b, ventanas), pista)}>'
                    f'<div class="herramienta entrada"><p>Asistentes de código</p><strong>{escape(texto)}</strong></div></div>'
                )
        if graficos:
            archivo = f"compositions/{nombre}.html"
            (RAIZ / archivo).write_text(escena_html(nombre, graficos), encoding="utf-8")
            inicio_escena = 0 if nombre == "gancho" else cursor
            hosts.append(
                f'    <div id="slot-{nombre}" class="clip escena" data-composition-id="{nombre}"'
                f' data-composition-src="{archivo}" data-width="1080" data-height="1920" {clip(inicio_escena, cursor + duracion, 3)}></div>'
            )

        print(f"{nombre:14} {tc(inicio_escena)} → {tc(cursor + duracion)}")
        cursor += duracion

    # Disolución marfil de 0.36 s centrada en la entrada del B-roll.
    fundidos = [
        f'    tl.to("#disolucion", {{ opacity: 1, duration: 0.18, ease: "power2.in" }}, {float(segundos(t)) - 0.18:.6f})'
        f'.to("#disolucion", {{ opacity: 0, duration: 0.18, ease: "power2.out" }});'
        for t in transiciones
    ]
    contenido = "\n".join(
        videos + insertos + ['    <div id="disolucion" class="fondo-disolucion"></div>'] + hosts + pistas_audio(cursor)
    )
    index = f'''<!doctype html>
<html lang="es" data-resolution="portrait">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=1080, height=1920">
  <title>Claude en Cuba y Venezuela · ElFrontend</title>
  <link rel="stylesheet" href="assets/reel.css">
  <script src="assets/vendor/gsap.min.js"></script>
</head>
<body>
  <div id="reel" data-composition-id="reel" data-width="1080" data-height="1920" data-start="0" data-duration="{segundos(cursor)}" data-fps="30">
{contenido}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(fundidos)}
    window.__timelines.reel = tl;
  </script>
</body>
</html>
'''
    (RAIZ / "index.html").write_text(index, encoding="utf-8")
    (RAIZ / "subtitulos.srt").write_text(
        "\n\n".join(f"{i}\n{tc(a)} --> {tc(b)}\n{texto}" for i, (a, b, texto) in enumerate(srt, 1)) + "\n",
        encoding="utf-8",
    )
    mezclar_voz(cortes_voz, FPS, RAIZ / "assets/voz.wav")


if __name__ == "__main__":
    montar()
