#!/usr/bin/env python3
"""Genera el reel 'JSConf MX 2026 · Día 2' (estilo jsconfmx, 1080x1920, ~93s).
Capítulos en orden cronológico; cada uno dura lo que su frase de VO (assets/vo/NN.mp3) y sus
fronteras caen en el beat de musica.mp3 (130 BPM). Entre capítulos: iris neón (clip-path circular
+ anillo rosa). En cada capítulo se pegan stickers con la sesión y el ponente (agenda oficial).

Uso: python3 build.py   (escribe index.html y compositions/ junto a este archivo)"""
import json
import os
import subprocess

OUT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(OUT, "compositions"), exist_ok=True)
W, H = 1080, 1920
NIGHT, INK, BLUE, PINK, YELLOW = "#0B0F3A", "#101452", "#2630C3", "#FF2D95", "#F3BA20"
GOLD, RED, MAROON, ORANGE, WHITE = "#FFD700", "#F22727", "#AC1C1C", "#E1611A", "#FFFFFF"

LANDSCAPE = set("3663 3556 3561 3565 3569 3572 3601 3602 3606 3608 3609 3615 3621 3629 3636 3662 3670 3671".split())

# Chip: (texto, fondo, color de texto)
KEYNOTE = (MAROON, WHITE)
TALLER = (BLUE, WHITE)
CHARLA = (WHITE, INK)
EXTRA = (YELLOW, INK)

# Toma: ("v", id, entrada) | ("f", id)
# Sticker: (toma en la que se pega, chip, (fondo, texto), título, ponente) — ponente "" = sin línea
CHAPTERS = [
    ("hook", [("v", "3628", 3.0), ("v", "3611", 3.0), ("f", "3657"), ("f", "3663")], []),
    ("keynote-node", [("v", "3550", 2.0), ("f", "3554"), ("f", "3556"), ("f", "3561")],
     [(0, "KEYNOTE", KEYNOTE, "El nuevo modelo de releases de Node.js", "Estefany Aguilar · NodeSource")]),
    ("thor-prep", [("f", "3562"), ("v", "3564", 7.0)],
     [(0, "TALLER", TALLER, "Agentes multimodales con Gemini Live", "Thor Schaeff · Google DeepMind")]),
    ("dj-ia", [("f", "3565"), ("v", "3566", 0.3), ("v", "3567", 0.5)],
     [(0, "CHARLA", CHARLA, "Crea tu DJ con IA", "Hazel Saenz · AWS")]),
    ("google-adk", [("f", "3568"), ("f", "3569"), ("f", "3570"), ("f", "3572")],
     [(0, "TALLER", TALLER, "Agentes con ADK", "Sala Google Cloud")]),
    ("thor-taller", [("v", "3573", 0.2), ("f", "3574"), ("v", "3575", 0.3)],
     [(0, "TALLER", TALLER, "Gemini Live, manos al teclado", "Thor Schaeff · Google DeepMind")]),
    ("fotos", [("f", "3577"), ("f", "3579"), ("f", "3581"), ("f", "3586")],
     [(0, "PAUSA", EXTRA, "Hora de fotos", "con Erasmo Hernández · y en AWS")]),
    ("venue", [("v", "3588", 1.0), ("f", "3590"), ("f", "3591"), ("v", "3593", 0.0)],
     [(0, "EL VENUE", EXTRA, "Jardín Americana", "y otro taller de Google Cloud")]),
    ("tarde", [("v", "3597", 3.0), ("f", "3598"), ("f", "3601"), ("f", "3602"), ("f", "3606"), ("f", "3608")],
     [(0, "CHARLA", CHARLA, "Fun with Flags: el arte de enojar países con i18n", "Eva Ferreira · Mabl"),
      (2, "CHARLA", CHARLA, "Streaming Micro-Frontends con React 19", "Devlin Duldulao · SoftwareOne"),
      (4, "STAGE B", CHARLA, "Tu Organigrama es tu Arquitectura", "Alfredo Perez · Aiwyn")]),
    ("arriba", [("f", "3609"), ("v", "3611", 1.0), ("v", "3612", 5.0)],
     [(0, "DESDE ARRIBA", EXTRA, "Ni un hueco libre", "Jardín Americana · Guadalajara")]),
    ("sorteo", [("v", "3613", 2.0), ("f", "3615"), ("f", "3618"), ("f", "3619")],
     [(0, "SORTEO", EXTRA, "Pullovers, libros y gorras", "preguntas de los organizadores")]),
    ("erik-nicolas", [("v", "3620", 3.0), ("f", "3621"), ("v", "3622", 2.0), ("f", "3625")],
     [(0, "CHARLA", CHARLA, "Adiós a los loaders: Local-First", "Erik Porroa · UpLabs"),
      (2, "TALLER", TALLER, "Patrones de diseño y arquitectura de software", "Nicolas Schurmann · Hola Mundo")]),
    ("prompt-merge", [("v", "3627", 4.0), ("v", "3627", 14.0)],
     [(0, "CHARLA", CHARLA, "Del prompt al merge", "Juan Pablo Flores · CodeRabbit")]),
    ("keynote-cierre", [("v", "3628", 7.0), ("f", "3629"), ("f", "3636")],
     [(0, "KEYNOTE DE CIERRE", KEYNOTE, "Side projects que por fin hice deploy", "Ana Cunha · AWS")]),
    ("aws-lema", [("v", "3649", 2.0), ("f", "3647"), ("f", "3657"), ("v", "3654", 3.0)],
     [(0, "SORTEO", EXTRA, "AWS en el escenario", ""),
      (2, "BIG", None, "LESS HYPE, MORE JS", "")]),
    ("comunidad", [("f", "3660"), ("v", "3661", 3.0), ("f", "3662"), ("f", "3663")],
     [(0, "COMUNIDAD", EXTRA, "Con Nicolas Schurmann", ""),
      (1, "HAPPY HOUR", EXTRA, "Con la comunidad", ""),
      (2, "LA MESA", EXTRA, "Aurora Scharff · Daniel Roe · Devlin Duldulao · Jan Peer Stöcklmair", "")]),
    ("gdl", [("f", "3668"), ("f", "3670"), ("f", "3671")],
     [(0, "GUADALAJARA", EXTRA, "De noche", "hasta la próxima")]),
]

IRIS = 0.35  # medio iris: el capítulo entrante empieza IRIS antes de su inicio nominal


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


VO = [round(dur(os.path.join(OUT, f"assets/vo/{k:02d}.mp3")), 2) for k in range(18)]
CLIPLEN = {}
for _, shots, _ in CHAPTERS:
    for s in shots:
        if s[0] == "v" and s[1] not in CLIPLEN:
            CLIPLEN[s[1]] = dur(os.path.join(OUT, f"assets/clips/c{s[1]}.mp4"))

BEATS = json.load(open(os.path.join(OUT, "beats", "musica.mp3.json")))["beats"]
BEATS = [b if isinstance(b, (int, float)) else b["time"] for b in BEATS]


def beat_at_or_after(t):
    return min((b for b in BEATS if b >= t), default=t)


def nearest_beat(t, lo):
    return min((b for b in BEATS if b >= lo), key=lambda b: abs(b - t), default=t)


# ── tiempos: cada capítulo dura su VO + aire, y su final cae en el siguiente beat ──
VO_OFF = [0.1] + [0.25] * 17
starts, t = [], 0.0
for i in range(len(CHAPTERS)):
    starts.append(round(t, 3))
    t = round(nearest_beat(t + VO_OFF[i] + VO[i] + 0.12, t + VO_OFF[i] + VO[i] - 0.05), 3)
OUTRO_START = t
OUTRO_DUR = round(VO_OFF[17] + VO[17] + 1.4, 3)
TOTAL = round(OUTRO_START + OUTRO_DUR, 3)
ENDS = starts[1:] + [OUTRO_START]

# ── tomas dentro de cada capítulo: reparto parejo, cortes llevados al beat ──
SHOTS = []  # por capítulo: [(tipo, id, entrada, t_ini_rel, dur)]
for i, (_, shots, _) in enumerate(CHAPTERS):
    a, b = starts[i], ENDS[i]
    n = len(shots)
    bounds = [a]
    for k in range(1, n):
        nominal = a + (b - a) * k / n
        bounds.append(nearest_beat(nominal, bounds[-1] + 0.6))
    bounds.append(b)
    row = []
    for k, s in enumerate(shots):
        t0, t1 = bounds[k], bounds[k + 1]
        if k == 0 and i > 0:
            t0 -= IRIS  # visible durante la apertura del iris
        if k == n - 1 and i < len(CHAPTERS):
            t1 += IRIS  # sigue debajo mientras se abre el siguiente
        mstart = s[2] if s[0] == "v" else 0.0
        if s[0] == "v":
            mstart = max(0.0, min(mstart, CLIPLEN[s[1]] - (t1 - t0) - 0.05))
        row.append((s[0], s[1], mstart, round(t0, 3), round(t1 - t0, 3)))
    SHOTS.append(row)

FONTS = """
@font-face { font-family: "Chango"; font-weight: 400; src: url("assets/brand/fonts/Chango-400.woff2") format("woff2"); }
@font-face { font-family: "Righteous"; font-weight: 400; src: url("assets/brand/fonts/Righteous-400.woff2") format("woff2"); }
@font-face { font-family: "Poppins"; font-weight: 500; src: url("assets/brand/fonts/Poppins-500.woff2") format("woff2"); }
@font-face { font-family: "Poppins"; font-weight: 700; src: url("assets/brand/fonts/Poppins-700.woff2") format("woff2"); }
"""

BANDS = "\n".join(
    f'<div class="band">{txt}</div>' for txt in [
        "JSCONF MX 2026 • GDL • OCT 29–30 • JSCONF MX 2026 • GDL • OCT 29–30 •",
        "GDL • OCT 29–30 • JSCONF MX 2026 • GDL • OCT 29–30 • JSCONF MX 2026 •",
        "OCT 29–30 • JSCONF MX 2026 • GDL • OCT 29–30 • JSCONF MX 2026 • GDL •",
        "JSCONF MX 2026 • GDL • OCT 29–30 • JSCONF MX 2026 • GDL • OCT 29–30 •"])
CONF = [(12, -4, PINK), (28, -9, YELLOW), (46, -6, BLUE), (63, -12, ORANGE), (79, -5, PINK), (90, -10, YELLOW),
        (20, -16, ORANGE), (55, -18, PINK), (72, -22, BLUE), (36, -24, YELLOW)]
CONF_HTML = "".join(f'<i class="conf" style="left:{x}cqw; top:{y}cqh; background:{c}"></i>' for x, y, c in CONF)
CONF_ROT = [220, -180, 300, -260, 200, -320, 260, -240, 180, -300]

BASE_CSS = f"""
#root {{ position: absolute; inset: 0; container-type: size; overflow: hidden; }}
.sc {{ position: absolute; inset: 0; background: {NIGHT}; overflow: hidden; }}
.shot {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.stk {{ position: absolute; left: 7cqw; right: 7cqw; top: 63cqh; }}
.stk .card {{ background: {WHITE}; border: 0.5cqw solid {INK}; border-radius: 3cqw; padding: 5.2cqw 5cqw 4cqw; }}
.stk .ttl {{ font-family: "Righteous"; font-size: 6.4cqw; line-height: 1.05; color: {INK}; }}
.stk .ttl.sm {{ font-size: 5cqw; line-height: 1.15; }}
.stk .spk {{ font-family: "Poppins"; font-weight: 700; font-size: 3.6cqw; line-height: 1.25; color: {MAROON}; margin-top: 1.6cqw; }}
.stk .chip {{ position: absolute; left: 5cqw; top: -4.4cqw; font-family: "Poppins"; font-weight: 700; font-size: 3.6cqw;
  letter-spacing: 0.1em; padding: 1.2cqw 3.6cqw; border: 0.4cqw solid {INK}; border-radius: 999px; white-space: nowrap; }}
.big {{ position: absolute; left: 6cqw; right: 6cqw; top: 58cqh; background: {RED}; border-radius: 4cqw; padding: 5cqw 4cqw;
  text-align: center; font-family: "Chango"; font-size: 10.5cqw; line-height: 1.05; color: {WHITE}; }}
.bands {{ position: absolute; left: -60cqw; top: -10cqh; width: 220cqw; transform: rotate(-8deg); }}
.band {{ font-family: "Chango"; font-size: 7cqw; letter-spacing: 0.18em; color: {YELLOW}; opacity: 0.22; white-space: nowrap; line-height: 1; margin-bottom: 10cqh; }}
.conf {{ position: absolute; width: 2.6cqw; height: 2.6cqw; border-radius: 0.4cqw; }}
"""


def media_html(sid, row, chap_start_abs):
    html, js = [], []
    for k, (kind, n, mstart, t0, d) in enumerate(row):
        lt = round(t0 - chap_start_abs, 3)
        eid = f"{sid}-m{k}"
        if kind == "v":
            html.append(f'<video id="{eid}" class="clip shot" src="assets/clips/c{n}.mp4" data-start="{lt:.2f}" data-duration="{d:.2f}" '
                        f'data-media-start="{mstart:.2f}" data-track-index="0" muted playsinline data-layout-allow-overflow></video>')
            js.append(f'  tl.fromTo("#{eid}", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {d:.2f}, ease: "none" }}, {lt:.2f});')
        else:
            html.append(f'<img id="{eid}" class="clip shot" src="assets/fotos/f{n}.jpg" data-start="{lt:.2f}" data-duration="{d:.2f}" '
                        f'data-track-index="0" alt="" data-layout-allow-overflow />')
            if n in LANDSCAPE:
                a, b = ("25%", "75%") if k % 2 == 0 else ("75%", "25%")
                js.append(f'  tl.fromTo("#{eid}", {{ objectPosition: "{a} 50%", scale: 1.03 }}, {{ objectPosition: "{b} 50%", scale: 1.06, duration: {d:.2f}, ease: "none" }}, {lt:.2f});')
            else:
                js.append(f'  tl.fromTo("#{eid}", {{ scale: 1.03 }}, {{ scale: 1.1, duration: {d:.2f}, ease: "none" }}, {lt:.2f});')
    return html, js


def sticker_html(sid, j, st):
    _, chip, colors, title, speaker = st
    if chip == "BIG":
        return f'<div id="{sid}-st{j}" class="big" data-layout-allow-occlusion>{title}</div>'
    bg, fg = colors
    cls = "ttl sm" if len(title) > 44 else "ttl"
    spk = f'<div class="spk">{speaker}</div>' if speaker else ""
    return (f'<div id="{sid}-st{j}" class="stk" data-layout-allow-occlusion data-layout-allow-overflow>'
            f'<div class="card"><div class="{cls}">{title}</div>{spk}</div>'
            f'<div class="chip" style="background:{bg}; color:{fg}">{chip}</div></div>')


def sticker_js(sid, j, st, t_in, t_out, big=False):
    rot = -4 if j % 2 == 0 else 3
    sel = f"#{sid}-st{j}"
    shadow = GOLD if big else MAROON
    off = "14px 14px" if big else "11px 11px"
    lines = [
        f'  tl.fromTo("{sel}", {{ scale: 1.35, rotation: {rot * 2.5}, opacity: 0 }}, {{ scale: 1, rotation: {rot}, opacity: 1, duration: 0.9, ease: "elastic.out(1, 0.55)" }}, {t_in:.2f});',
    ]
    card = sel if big else f"{sel} .card"
    lines.append(f'  tl.fromTo("{card}", {{ boxShadow: "0px 0px 0px {shadow}" }}, {{ boxShadow: "{off} 0px {shadow}", duration: 0.25, ease: "power2.out" }}, {t_in + 0.1:.2f});')
    if not big:
        lines.append(f'  tl.fromTo("{sel} .chip", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, ease: "back.out(1.8)" }}, {t_in + 0.15:.2f});')
    lines.append(f'  tl.to("{sel}", {{ scale: 0.85, rotation: {rot + 6}, opacity: 0, duration: 0.3, ease: "power2.in" }}, {t_out:.2f});')
    return lines


def write_comp(sid, body, css, js, d):
    html = f"""<!doctype html>
<html lang="es">
  <head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>{FONTS}{BASE_CSS}{css}
      </style>
      <div id="root" data-composition-id="{sid}" data-duration="{d:.2f}">
        <div id="{sid}" class="sc">
{body}
        </div>
      </div>
      <script>
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
  window.__timelines["{sid}"] = tl;
      </script>
    </template>
  </body>
</html>
"""
    open(os.path.join(OUT, "compositions", sid + ".html"), "w").write(html)


HOSTS = []  # (sid, start_abs, dur)
for i, (name, shots, stickers) in enumerate(CHAPTERS):
    sid = f"c{i:02d}-{name}"
    row = SHOTS[i]
    c_start = row[0][3]
    c_end = row[-1][3] + row[-1][4]
    d = round(c_end - c_start, 3)
    media, js = media_html(sid, row, c_start)
    body = [("          " + m) for m in media]
    css = ""
    lead = starts[i] - c_start
    chap_end_rel = ENDS[i] - c_start
    if i == 0:
        css = f"""
#{sid} .hook {{ position: absolute; left: 8cqw; right: 8cqw; top: 46cqh; background: {NIGHT}; border: 0.6cqw solid {PINK};
  border-radius: 4cqw; padding: 5cqw 4cqw 5.5cqw; text-align: center; }}
#{sid} .hook img {{ width: 58cqw; display: block; margin: 0 auto; }}
#{sid} .dia {{ font-family: "Chango"; font-size: 16cqw; line-height: 1; color: {WHITE}; white-space: nowrap; margin-top: 2cqw; }}
#{sid} .dia .ch {{ display: inline-block; overflow: hidden; vertical-align: top; padding: 0 0.02em 0.08em; }}
#{sid} .dia .ch > span {{ display: inline-block; }}
#{sid} .dia .two {{ color: {YELLOW}; }}
#{sid} .pill {{ display: inline-block; margin-top: 2.4cqw; padding: 2cqw 4.4cqw; background: {INK}; border: 0.5cqw solid {PINK};
  border-radius: 999px; font-family: "Chango"; font-size: 3.6cqw; color: {YELLOW}; white-space: nowrap; }}
"""
        body.append(f"""          <div id="{sid}-hook" class="hook" data-layout-allow-occlusion data-layout-allow-overflow>
            <img src="assets/brand/logo/logo-white.svg" alt="JSConf México" />
            <div class="dia"><span class="ch"><span>D</span></span><span class="ch"><span>Í</span></span><span class="ch"><span>A</span></span> <span class="ch two"><span>2</span></span></div>
            <div class="pill">30 OCT · JARDÍN AMERICANA</div>
          </div>""")
        js += [
            f'  tl.fromTo("#{sid}-hook", {{ scale: 1.35, rotation: -10, opacity: 0 }}, {{ scale: 1, rotation: -4, opacity: 1, duration: 0.9, ease: "elastic.out(1, 0.55)" }}, 0.1);',
            f'  tl.fromTo("#{sid}-hook", {{ boxShadow: "0px 0px 0px {BLUE}" }}, {{ boxShadow: "14px 14px 0px {BLUE}", duration: 0.25, ease: "power2.out" }}, 0.2);',
            f'  tl.fromTo("#{sid} .dia .ch > span", {{ yPercent: 100 }}, {{ yPercent: 0, duration: 0.5, ease: "back.out(1.8)", stagger: 0.07 }}, 0.35);',
            f'  tl.fromTo("#{sid} .pill", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, ease: "back.out(1.8)" }}, 0.75);',
            f'  tl.to("#{sid}-hook", {{ scale: 0.85, rotation: 2, opacity: 0, duration: 0.3, ease: "power2.in" }}, {chap_end_rel - 0.35:.2f});',
        ]
    for j, st in enumerate(stickers):
        shot_k = st[0]
        t_shot = row[shot_k][3] - c_start
        t_in = lead + 0.3 if shot_k == 0 else t_shot + 0.1
        if j + 1 < len(stickers):
            nk = stickers[j + 1][0]
            t_out = row[nk][3] - c_start - 0.2
        else:
            t_out = chap_end_rel - 0.35
        body.append("          " + sticker_html(sid, j, st))
        js += sticker_js(sid, j, st, t_in, t_out, big=(st[1] == "BIG"))
    write_comp(sid, "\n".join(body), css, js, d)
    HOSTS.append((sid, round(c_start, 3), d))

# ── cierre: suelo night con bandas y confeti, logo, gracias y botón Sígueme ──
sid = "c17-cierre"
o_start = OUTRO_START - IRIS
d = round(OUTRO_DUR + IRIS, 3)
css = f"""
#{sid} .logo {{ position: absolute; left: 14cqw; width: 72cqw; top: 24cqh; }}
#{sid} .thanks {{ position: absolute; left: 10cqw; right: 10cqw; top: 40cqh; background: {WHITE}; border: 0.5cqw solid {INK};
  border-radius: 3cqw; padding: 5cqw 5cqw; text-align: center; font-family: "Chango"; font-size: 8.4cqw; line-height: 1.1; color: {INK}; }}
#{sid} .thanks b {{ font-weight: 400; color: {MAROON}; }}
#{sid} .btn {{ position: absolute; left: 22cqw; right: 22cqw; top: 66cqh; height: 15cqw; background: {RED}; border-radius: 999px; }}
#{sid} .btn span {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
  font-family: "Poppins"; font-weight: 700; font-size: 6.4cqw; color: {WHITE}; }}
#{sid} .btn .b {{ opacity: 0; }}
"""
body = f"""          <div class="bands" data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion aria-hidden="true">{BANDS}</div>
          {CONF_HTML}
          <img class="logo" src="assets/brand/logo/logo-white.svg" alt="JSConf México" />
          <div class="thanks">¡Gracias,<br /><b>JSConf MX 2026!</b></div>
          <div class="btn" data-layout-allow-overlap><span class="a">Sígueme</span><span class="b">Siguiendo ✓</span></div>"""
js = [
    f'  tl.fromTo("#{sid} .bands", {{ x: 0 }}, {{ x: -220, duration: {d:.2f}, ease: "none" }}, 0);',
    f'  tl.fromTo("#{sid} .conf", {{ y: 0, rotation: 0 }}, {{ y: 2300, rotation: (i) => {CONF_ROT}[i], duration: 3.6, ease: "none", stagger: 0.14 }}, 0.2);',
    f'  tl.fromTo("#{sid} .logo", {{ scale: 1.35, rotation: -10, opacity: 0 }}, {{ scale: 1, rotation: -4, opacity: 1, duration: 0.9, ease: "elastic.out(1, 0.55)" }}, {IRIS + 0.05:.2f});',
    f'  tl.fromTo("#{sid} .thanks", {{ scale: 1.35, rotation: 10, opacity: 0 }}, {{ scale: 1, rotation: 3, opacity: 1, duration: 0.9, ease: "elastic.out(1, 0.55)" }}, {IRIS + 0.35:.2f});',
    f'  tl.fromTo("#{sid} .thanks", {{ boxShadow: "0px 0px 0px {MAROON}" }}, {{ boxShadow: "11px 11px 0px {MAROON}", duration: 0.25, ease: "power2.out" }}, {IRIS + 0.45:.2f});',
    f'  tl.fromTo("#{sid} .btn", {{ y: 60, opacity: 0, rotation: -6 }}, {{ y: 0, opacity: 1, rotation: -3, duration: 0.5, ease: "back.out(1.8)" }}, {IRIS + 0.8:.2f});',
    f'  tl.fromTo("#{sid} .btn", {{ boxShadow: "0px 0px 0px {GOLD}" }}, {{ boxShadow: "9px 9px 0px {GOLD}", duration: 0.25, ease: "power2.out" }}, {IRIS + 0.95:.2f});',
    f'  tl.to("#{sid} .btn", {{ scale: 0.9, duration: 0.12, ease: "power2.out", yoyo: true, repeat: 1 }}, {IRIS + 2.0:.2f});',
    f'  tl.to("#{sid} .btn .a", {{ opacity: 0, duration: 0.15, ease: "none" }}, {IRIS + 2.1:.2f});',
    f'  tl.to("#{sid} .btn .b", {{ opacity: 1, duration: 0.15, ease: "none" }}, {IRIS + 2.1:.2f});',
]
write_comp(sid, body, css, js, d)
HOSTS.append((sid, round(o_start, 3), d))

# ── raíz ──
hosts_html = "\n".join(
    f'      <div id="h-{s}" class="clip host" data-composition-id="{s}" data-composition-src="compositions/{s}.html" '
    f'data-start="{a:.2f}" data-duration="{dd:.2f}" data-track-index="{1 + k % 2}" data-width="{W}" data-height="{H}" '
    f'style="z-index:{k + 1}" data-layout-allow-occlusion></div>'
    for k, (s, a, dd) in enumerate(HOSTS))
iris_starts = [h[1] for h in HOSTS[1:]]
iris_js = []
for k, (s, a, _) in enumerate(HOSTS[1:], start=1):
    iris_js.append(f'  tl.fromTo("#h-{s}", {{ clipPath: "circle(0% at 50% 50%)" }}, {{ clipPath: "circle(75% at 50% 50%)", duration: {2 * IRIS:.2f}, ease: "power3.inOut", immediateRender: false }}, {a:.2f});')
    iris_js.append(f'  tl.fromTo("#ring", {{ width: 0, height: 0, opacity: 1 }}, {{ width: 2400, height: 2400, opacity: 1, duration: {2 * IRIS:.2f}, ease: "power3.inOut", immediateRender: false }}, {a:.2f});')
    iris_js.append(f'  tl.set("#ring", {{ opacity: 0 }}, {a + 2 * IRIS:.2f});')

vo_starts = [starts[i] + VO_OFF[i] for i in range(17)] + [OUTRO_START + VO_OFF[17]]
vo = "\n".join(
    f'      <audio id="vo{k:02d}" src="assets/vo/{k:02d}.mp3" data-start="{vo_starts[k]:.2f}" data-duration="{VO[k]:.2f}" data-track-index="{10 + k % 2}" data-volume="1"></audio>'
    for k in range(18))
HI, LO, R = 0.5, 0.16, 0.15
pts = [(0.0, LO)]
for k in range(18):
    a, b = vo_starts[k], vo_starts[k] + VO[k]
    pts += [(a - R, pts[-1][1] if pts[-1][0] >= a - R else HI), (a, LO), (b, LO), (b + R, HI)]
pts += [(TOTAL - 1.2, HI), (TOTAL, 0.0)]
clean = []
for t_, v in pts:
    t_ = max(0.0, round(t_, 3))
    if clean and t_ <= clean[-1][0]:
        continue
    clean.append((t_, v))
auto = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": t_, "v": v} for t_, v in clean]}]}, separators=(",", ":"))
music = (f'      <audio id="music" src="musica.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="12" '
         f'data-volume="1" data-timeline-role="music" data-automation=\'{auto}\'></audio>')

index = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {NIGHT}; }}
      #root {{ width: 100%; height: 100%; position: relative; background: {NIGHT}; container-type: size; overflow: hidden; }}
      .host {{ position: absolute; inset: 0; }}
      #ring {{ position: absolute; left: 50%; top: 50%; width: 0; height: 0; border: 1.2cqw solid {PINK}; border-radius: 50%;
        transform: translate(-50%, -50%); z-index: 60; opacity: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{hosts_html}
      <div id="ring" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="9" data-layout-allow-overflow data-layout-allow-occlusion></div>
{vo}
{music}
    </div>
    <script>
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(iris_js)}
  window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(OUT, "index.html"), "w").write(index)
print("capítulos:", [(c[0], s) for c, s in zip(CHAPTERS, starts)])
print("outro:", OUTRO_START, "total:", TOTAL)
