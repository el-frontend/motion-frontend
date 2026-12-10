#!/usr/bin/env python3
"""Genera el reel 'JSConf MX 2026 · Día 1' (estilo el-frontend, 1080x1920).
Línea de tiempo del día: cada capítulo usa clips grabados a esa hora y el reloj rueda a la
siguiente hora en cada slant wipe. VO = toma A de ElevenLabs partida por frase (assets/vo/NN.mp3).

Uso: python3 build.py   (escribe index.html y compositions/ junto a este archivo)"""
import os

OUT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(OUT, "compositions"), exist_ok=True)

NIGHT, PETROL, PURPLE, LILAC, WHITE = "#000000", "#002323", "#9641fa", "#b98cff", "#ffffff"
W, H = 1080, 1920

# Fotos horizontales: se recortan a 9:16 con paneo lateral (object-position).
LANDSCAPE = {"3377", "3379", "3381", "3453", "3463", "3480", "3508"}

# Toma: ("v", id, entrada en el clip, duración) | ("f", id, duración)
# Capítulo: (id, archivo, hora o None, título, detalle, tomas)
CHAPTERS = [
    ("s1", "01-hook", None, "JSConf MX 2026", "Día 1 · 29 oct", [
        ("v", "3497", 10.0, 1.0), ("f", "3381", 1.0), ("v", "3491", 12.0, 1.0), ("v", "3512", 3.0, 1.0)]),
    ("s2", "02-llegada", "09:10", "Llegada", "la fila", [
        ("v", "3357", 7.0, 1.6), ("v", "3350", 9.0, 1.4), ("v", "3363", 2.0, 1.6), ("v", "3365", 1.5, 1.4)]),
    ("s3", "03-venue", "09:51", "El venue", "stands y papel picado", [
        ("f", "3377", 1.3), ("v", "3369", 5.0, 1.3), ("v", "3370", 3.0, 1.2), ("f", "3379", 1.2)]),
    ("s4", "04-arranca", "10:12", "Arranca", "la carpa se llena", [
        ("v", "3382", 0.0, 1.9), ("v", "3383", 2.0, 1.5), ("v", "3395", 5.0, 1.6), ("v", "3398", 10.0, 1.5),
        ("f", "3391", 1.5)]),
    ("s5", "05-charlas", "11:05", "Charlas", "toda la mañana", [
        ("v", "3419", 20.0, 1.5), ("v", "3426", 30.0, 1.4), ("f", "3414", 1.3), ("v", "3445", 5.0, 1.4),
        ("v", "3450", 2.0, 1.4)]),
    ("s6", "06-workshops", "12:19", "Workshops", "manos al teclado", [
        ("v", "3455", 2.0, 1.6), ("v", "3457", 1.0, 1.4), ("v", "3455", 5.5, 1.4), ("v", "3457", 5.5, 1.2), ("f", "3453", 1.4)]),
    ("s7", "07-pausa", "12:51", "Pausa", "café y stands", [
        ("f", "3462", 1.3), ("f", "3463", 1.4), ("f", "3466", 1.3), ("f", "3469", 1.5), ("f", "3480", 1.5)]),
    ("s8", "08-tarde", "17:24", "La tarde", "carpa a reventar", [
        ("v", "3491", 4.0, 2.0), ("v", "3497", 20.0, 1.5), ("v", "3500", 10.0, 1.5), ("v", "3506", 8.0, 1.5),
        ("f", "3508", 1.5)]),
    ("s9", "09-cierre", "18:29", "Cierre", "día 1 ✓", [
        ("v", "3512", 6.0, 2.2), ("f", "3511", 1.8)]),
]
VO = [3.09, 3.83, 2.89, 3.89, 2.75, 4.00, 6.35, 2.60, 3.50, 1.75]  # assets/vo/01..10.mp3

# Cortes en el beat: cada frontera de toma (y de capítulo) se lleva al beat más cercano de
# musica.mp3 (beats/musica.mp3.json, 130 BPM) y se recalculan las duraciones.
import json
_bp = os.path.join(OUT, "beats", "musica.mp3.json")
BEATS = json.load(open(_bp))["beats"] if os.path.exists(_bp) else None
if BEATS:
    BEATS = [b if isinstance(b, (int, float)) else b["time"] for b in BEATS]
    t, prev = 0.0, 0.0
    for ci, ch in enumerate(CHAPTERS):
        shots = ch[5]
        for k, sh in enumerate(shots):
            t += sh[-1]
            snapped = min(BEATS, key=lambda b: abs(b - t))
            if snapped - prev < 0.6:  # toma demasiado corta: siguiente beat
                snapped = min((b for b in BEATS if b - prev >= 0.6), key=lambda b: abs(b - t))
            shots[k] = sh[:-1] + (round(snapped - prev, 3),)
            prev = t = snapped

# Tiempos globales: cada capítulo dura la suma de sus tomas.
starts, t = [], 0.0
for ch in CHAPTERS:
    starts.append(round(t, 3))
    t += sum(s[-1] for s in ch[5])
OUTRO_START = round(t, 3)
TOTAL = round(OUTRO_START + 4.0, 3)

FONTS = """
@font-face { font-family: "Saira Semi Condensed"; font-weight: 700; src: url("assets/brand/fonts/SairaSemiCondensed-700.woff2") format("woff2"); }
@font-face { font-family: "Saira Semi Condensed"; font-weight: 800; src: url("assets/brand/fonts/SairaSemiCondensed-800.woff2") format("woff2"); }
@font-face { font-family: "Saira"; font-weight: 400 500; src: url("assets/brand/fonts/Saira-variable.woff2") format("woff2"); }
"""


def scene(idx, ch):
    sid, fname, hour, title, detail, shots = ch
    dur = sum(s[-1] for s in shots)
    media, js, lt = [], [], 0.0
    for k, s in enumerate(shots):
        eid = f"{sid}-m{k}"
        if s[0] == "v":
            _, n, mstart, d = s
            media.append(
                f'<video id="{eid}" class="clip shot" src="assets/clips/c{n}.mp4" data-start="{lt:.2f}" '
                f'data-duration="{d:.2f}" data-media-start="{mstart:.2f}" data-track-index="0" muted playsinline data-layout-allow-overflow></video>')
            js.append(f'  tl.fromTo("#{eid}", {{ scale: 1.0 }}, {{ scale: 1.07, duration: {d:.2f}, ease: "none" }}, {lt:.2f});')
        else:
            _, n, d = s
            media.append(
                f'<img id="{eid}" class="clip shot" src="assets/fotos/f{n}.jpg" data-start="{lt:.2f}" '
                f'data-duration="{d:.2f}" data-track-index="0" alt="" data-layout-allow-overflow />')
            if n in LANDSCAPE:
                # paneo lateral a lo largo del encuadre horizontal (alterna dirección)
                a, b = ("20%", "80%") if k % 2 == 0 else ("80%", "20%")
                js.append(f'  tl.fromTo("#{eid}", {{ objectPosition: "{a} 50%", scale: 1.04 }}, '
                          f'{{ objectPosition: "{b} 50%", scale: 1.04, duration: {d:.2f}, ease: "none" }}, {lt:.2f});')
            else:
                js.append(f'  tl.fromTo("#{eid}", {{ scale: 1.04 }}, {{ scale: 1.12, duration: {d:.2f}, ease: "none" }}, {lt:.2f});')
        lt += s[-1]

    if hour is None:  # hook: título grande centrado en el tercio inferior
        card = f"""
<div id="{sid}-card" class="hook" data-layout-allow-occlusion data-layout-allow-overflow>
  <div class="panel"></div>
  <div class="txt">
    <div class="lbl"><span class="ln"><span>{detail}</span></span></div>
    <div class="ttl"><span class="ln"><span>{title}</span></span></div>
  </div>
</div>"""
        cjs = f"""
  tl.fromTo("#{sid}-card .panel", {{ opacity: 0, x: 29, y: 80 }}, {{ opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }}, 0.05);
  tl.fromTo("#{sid}-card .ttl .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out" }}, 0.12);
  tl.fromTo("#{sid}-card .lbl .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out" }}, 0.3);"""
    else:  # capítulo: panel petróleo bajo el reloj
        card = f"""
<div id="{sid}-card" class="chap" data-layout-allow-occlusion data-layout-allow-overflow>
  <div class="panel"></div>
  <div class="txt">
    <div class="ttl"><span class="ln"><span>{title}</span></span></div>
    <div class="lbl"><span class="ln"><span>{detail}</span></span></div>
  </div>
</div>"""
        cjs = f"""
  tl.fromTo("#{sid}-card .panel", {{ opacity: 0, x: 29, y: 80 }}, {{ opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }}, 0.15);
  tl.fromTo("#{sid}-card .ttl .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out" }}, 0.25);
  tl.fromTo("#{sid}-card .lbl .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out" }}, 0.4);"""

    html = f"""<!doctype html>
<html lang="es">
  <head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>{FONTS}
#root {{ position: absolute; inset: 0; container-type: size; overflow: hidden; }}
#{sid} {{ position: absolute; inset: 0; background: {NIGHT}; overflow: hidden; }}
#{sid} .shot {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
#{sid} .ln {{ display: block; overflow: hidden; padding-bottom: 0.14em; margin-bottom: -0.14em; }}
#{sid} .ln > span {{ display: block; }}
#{sid} .panel {{ position: absolute; inset: 0; transform: skewX(20deg); }}
#{sid} .txt {{ position: relative; }}
#{sid} .lbl {{ font-family: "Saira Semi Condensed"; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; color: {LILAC}; }}
#{sid} .ttl {{ font-family: "Saira Semi Condensed"; font-weight: 800; line-height: 0.95; color: {WHITE}; white-space: nowrap; }}
#{sid} .hook {{ position: absolute; left: 7cqw; right: 7cqw; top: 62cqh; padding: 3.2cqw 3cqw 4cqw; text-align: center; }}
#{sid} .hook .panel, #{sid} .hook .ln > span {{ background: {NIGHT}; }}
#{sid} .hook .lbl {{ font-size: 4.2cqw; margin-bottom: 1.2cqw; }}
#{sid} .hook .ttl {{ font-size: 10.4cqw; }}
#{sid} .chap {{ position: absolute; left: 12cqw; top: 70.6cqh; padding: 2.2cqw 6cqw 2.6cqw 5cqw; }}
#{sid} .chap .panel, #{sid} .chap .ln > span {{ background: {PETROL}; }}
#{sid} .chap .ttl {{ font-size: 9.4cqw; text-transform: uppercase; }}
#{sid} .chap .lbl {{ font-size: 3.3cqw; margin-top: 0.8cqw; }}
      </style>
      <div id="root" data-composition-id="{sid}" data-duration="{dur:.2f}">
        <div id="{sid}">
          {chr(10).join('          ' + m for m in media).strip()}
          {card}
        </div>
      </div>
      <script>
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}{cjs}
  window.__timelines["{sid}"] = tl;
      </script>
    </template>
  </body>
</html>
"""
    open(os.path.join(OUT, "compositions", fname + ".html"), "w").write(html)
    return dur


for i, ch in enumerate(CHAPTERS):
    scene(i, ch)

# ───────── reloj: un "rodillo" por dígito; solo rueda la columna que cambia ─────────
hours = [ch[2] for ch in CHAPTERS if ch[2]]
hour_starts = [starts[i] for i, ch in enumerate(CHAPTERS) if ch[2]]
cols, idx_per_hour = [], []
for p in range(5):
    seq = []
    for h in hours:
        if not seq or seq[-1] != h[p]:
            seq.append(h[p])
    cols.append(seq)
for h in hours:
    row, pos = [], [0] * 5
    idx_per_hour.append(row)
for p in range(5):
    k = 0
    for j, h in enumerate(hours):
        if j > 0 and h[p] != hours[j - 1][p]:
            k += 1
        idx_per_hour[j].append(k)

reel = "".join(
    f'<span class="dg"><span class="strip" id="dg{p}">' + "".join(f"<b>{c}</b>" for c in col) + "</span></span>"
    for p, col in enumerate(cols))

clock_js = []
CLOCK_IN = hour_starts[0]
clock_js.append(f'  tl.fromTo("#clock", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.7)" }}, {CLOCK_IN + 0.05:.2f});')
clock_js.append(f'  tl.fromTo("#clock-face", {{ boxShadow: "0px 0px 0px {PETROL}" }}, {{ boxShadow: "14px 14px 0px {PETROL}", duration: 0.2, ease: "power3.out" }}, {CLOCK_IN + 0.3:.2f});')
for j in range(1, len(hours)):
    for p in range(5):
        if idx_per_hour[j][p] != idx_per_hour[j - 1][p]:
            clock_js.append(
                f'  tl.to("#dg{p}", {{ yPercent: {-100 * idx_per_hour[j][p] / len(cols[p]):.4f}, duration: 0.55, '
                f'ease: "power4.inOut" }}, {hour_starts[j] + 0.05 + 0.04 * p:.2f});')
    # golpe: la tarjeta vuelve a caer con cada hora nueva
    clock_js.append(f'  tl.to("#clock", {{ scale: 1.08, duration: 0.12, ease: "power3.out", yoyo: true, repeat: 1 }}, {hour_starts[j] + 0.5:.2f});')

wipes = "\n".join(
    f'  tl.fromTo("#wipe", {{ xPercent: -100 }}, {{ xPercent: 100, duration: 0.9, ease: "power4.inOut", immediateRender: false }}, {s - 0.45:.2f});'
    for s in starts[1:] + [OUTRO_START])

hosts = "\n".join(
    f'      <div id="h-{ch[0]}" class="clip" data-composition-id="{ch[0]}" data-composition-src="compositions/{ch[1]}.html" '
    f'data-start="{starts[i]:.2f}" data-duration="{(starts[i + 1] if i + 1 < len(starts) else OUTRO_START) - starts[i]:.2f}" '
    f'data-track-index="1" data-width="{W}" data-height="{H}"></div>'
    for i, ch in enumerate(CHAPTERS))

vo_starts = [0.1] + [s + 0.25 for s in starts[1:]] + [OUTRO_START + 0.25]
vo = "\n".join(
    f'      <audio id="vo{k + 1:02d}" src="assets/vo/{k + 1:02d}.mp3" data-start="{vo_starts[k]:.2f}" data-duration="{VO[k]:.2f}" data-track-index="{10 + k % 2}" data-volume="1"></audio>'
    for k in range(len(VO)))
music = ""
if os.path.exists(os.path.join(OUT, "musica.mp3")):
    # ducking: 0.5 sin voz, 0.18 bajo cada frase (rampas de 0.15s), fade-out final de 1.2s
    HI, LO, R = 0.5, 0.18, 0.15
    pts = [(0.0, LO)]
    for k in range(len(VO)):
        a, b = vo_starts[k], vo_starts[k] + VO[k]
        pts += [(a - R, pts[-1][1] if pts[-1][0] >= a - R else HI), (a, LO), (b, LO), (b + R, HI)]
    pts += [(TOTAL - 1.2, HI), (TOTAL, 0.0)]
    clean = []
    for t_, v in pts:
        t_ = max(0.0, round(t_, 3))
        if clean and t_ <= clean[-1][0]:
            clean[-1] = (clean[-1][0], v) if t_ == clean[-1][0] else clean[-1]
            continue
        clean.append((t_, v))
    auto = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": t_, "v": v} for t_, v in clean]}]}, separators=(",", ":"))
    music = (f'      <audio id="music" src="musica.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="12" '
             f'data-volume="1" data-timeline-role="music" data-automation=\'{auto}\'></audio>')

clock_end = OUTRO_START
index = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>{FONTS}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {NIGHT}; }}
      #root {{ width: 100%; height: 100%; position: relative; background: {NIGHT}; container-type: size; overflow: hidden; }}
      /* reloj: play-card morada con sombra dura petróleo, sobre el panel de capítulo */
      #clock {{ position: absolute; left: 6cqw; top: 61.6cqh; width: 40cqw; height: 9cqh; z-index: 20; transform-origin: 30% 60%; }}
      #clock-face {{ position: absolute; inset: 0; background: {PURPLE}; border-radius: 1.4cqw; transform: skewX(20deg); }}
      #clock-txt {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
        font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 13cqw; line-height: 1; color: {WHITE}; letter-spacing: -0.01em; }}
      #clock .dg {{ display: inline-block; height: 1em; overflow: hidden; }}
      #clock .strip {{ display: block; }}
      #clock .strip b {{ display: block; height: 1em; font-weight: 800; text-align: center; background: {PURPLE}; }}
      /* slant wipe: cubre el frame entero en su punto medio */
      #wipe {{ position: absolute; top: -5cqh; height: 110cqh; left: -50cqw; width: 200cqw; background: {PURPLE}; transform: skewX(20deg); z-index: 50; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{hosts}
      <div id="clock" class="clip" data-start="{CLOCK_IN:.2f}" data-duration="{clock_end - CLOCK_IN:.2f}" data-track-index="5">
        <div id="clock-face"></div><div id="clock-txt" data-layout-allow-occlusion data-layout-allow-overflow>{reel}</div>
      </div>
      <div id="h-bg-out" class="clip" data-composition-id="ef-bg-slants" data-composition-src="assets/brand/blocks/bg-slants.html"
           data-start="{OUTRO_START}" data-duration="4.00" data-track-index="2" data-width="{W}" data-height="{H}"></div>
      <div id="h-logo" class="clip" data-composition-id="ef-logo-sting" data-composition-src="assets/brand/blocks/logo-sting.html"
           data-start="{OUTRO_START}" data-duration="4.00" data-track-index="3" data-width="{W}" data-height="{H}"></div>
      <div id="h-cta" class="clip" data-composition-id="ef-cta-subscribe" data-composition-src="assets/brand/blocks/cta-subscribe.html"
           data-variable-values='{{"label":"Sígueme","done":"Siguiendo"}}'
           data-start="{OUTRO_START + 0.8:.2f}" data-duration="3.20" data-track-index="4" data-width="{W}" data-height="{H}"></div>
      <div id="wipe" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="9" data-layout-allow-overflow></div>
{vo}
{music}
    </div>
    <script>
  const tl = gsap.timeline({{ paused: true }});
  gsap.set("#wipe", {{ xPercent: -100 }});
{wipes}
{chr(10).join(clock_js)}
  window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(OUT, "index.html"), "w").write(index)
print("capítulos:", list(zip([c[0] for c in CHAPTERS], starts)), "outro:", OUTRO_START, "total:", TOTAL)
