#!/usr/bin/env python3
"""Genera el reel 'cómo funciona un LLM' (estilo el-frontend, 1080x1920).
Tiempos de escena = arranques de frase detectados en audio.mp3 (silencedetect)."""
import sys, os, json

OUT = sys.argv[1]
os.makedirs(os.path.join(OUT, "compositions"), exist_ok=True)

NIGHT, PETROL, PURPLE, LILAC, WHITE, MIST = "#000000", "#002323", "#9641fa", "#b98cff", "#ffffff", "#8fa3a3"

# (id, archivo, inicio global, fin global, suelo, panel de fondo)
SCENES = [
    ("s1", "01-hook", 0.0, 4.35, NIGHT, PETROL),
    ("s2", "02-cinco-pasos", 4.35, 7.95, PETROL, NIGHT),
    ("s3", "03-tokenizacion", 7.95, 14.45, NIGHT, PETROL),
    ("s4", "04-embeddings", 14.45, 20.4, PETROL, NIGHT),
    ("s5", "05-atencion", 20.4, 27.85, NIGHT, PETROL),
    ("s6", "06-prediccion", 27.85, 36.1, PETROL, NIGHT),
    ("s7", "07-rlhf", 36.1, 40.9, NIGHT, PETROL),
    ("s8", "08-resumen", 40.9, 46.1, PETROL, NIGHT),
]
OUTRO_START, TOTAL = 46.1, 50.1

FONTS = """
@font-face { font-family: "Saira Semi Condensed"; font-weight: 700; src: url("assets/brand/fonts/SairaSemiCondensed-700.woff2") format("woff2"); }
@font-face { font-family: "Saira Semi Condensed"; font-weight: 800; src: url("assets/brand/fonts/SairaSemiCondensed-800.woff2") format("woff2"); }
@font-face { font-family: "Saira"; font-weight: 400 500; src: url("assets/brand/fonts/Saira-variable.woff2") format("woff2"); }
"""

def common_css(sid, ground, panel):
    return FONTS + f"""
#root {{ position: absolute; inset: 0; container-type: size; overflow: hidden; }}
#{sid} {{ position: absolute; inset: 0; background: {ground}; }}
#{sid} .bgsl {{ position: absolute; top: -10cqh; height: 120cqh; background: {panel}; transform: skewX(20deg); }}
#{sid} .hd {{ position: absolute; left: 6cqw; right: 6cqw; top: 15cqh; }}
#{sid} .lbl {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 3.4cqw; letter-spacing: 0.16em; text-transform: uppercase; color: {LILAC}; }}
#{sid} .ttl {{ font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 13cqw; line-height: 0.95; color: {WHITE}; margin-top: 1.2cqw; }}
#{sid} .sub {{ font-family: "Saira"; font-weight: 500; font-size: 5.4cqw; line-height: 1.2; color: {WHITE}; margin-top: 2.4cqw; }}
#{sid} .ln {{ display: block; overflow: hidden; padding-bottom: 0.14em; margin-bottom: -0.14em; }}
#{sid} .ln > span {{ display: block; }}
#{sid} .pos {{ position: absolute; transform: translate(-50%, -50%); }}
#{sid} .chip {{ position: relative; padding: 1.4cqw 3.2cqw; font-family: "JetBrains Mono"; font-size: 5.4cqw; color: {WHITE}; white-space: nowrap; }}
#{sid} .chip .cbg {{ position: absolute; inset: 0; background: {PETROL if ground == NIGHT else NIGHT}; border: 0.4cqw solid {LILAC}; border-radius: 1.2cqw; transform: skewX(20deg); }}
#{sid} .chip .ctx {{ position: relative; display: block; }}
#{sid} .tag {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 2.8cqw; letter-spacing: 0.14em; text-transform: uppercase; color: {MIST}; }}
"""

def header(label, title_lines, sub_lines):
    t = "".join(f'<span class="ln"><span>{l}</span></span>' for l in title_lines)
    s = "".join(f'<span class="ln"><span>{l}</span></span>' for l in sub_lines)
    return f'<div class="hd"><div class="lbl">{label}</div><h1 class="ttl">{t}</h1><p class="sub">{s}</p></div>'

def header_js(sid, t):
    return f"""
  tl.fromTo("#{sid} .lbl", {{ opacity: 0, x: 15, y: 40 }}, {{ opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }}, {t});
  tl.fromTo("#{sid} .ttl .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out", stagger: 0.05 }}, {t + 0.1:.2f});
  tl.fromTo("#{sid} .sub .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out", stagger: 0.05 }}, {t + 0.4:.2f});"""

def bg_js(sid):
    return f"""
  tl.fromTo("#{sid} .bgsl", {{ xPercent: 50, opacity: 0 }}, {{ xPercent: 0, opacity: (i) => [0.55, 0.35][i] ?? 0.4, duration: 0.8, ease: "power4.inOut", stagger: 0.08 }}, 0);"""

def chip(text, x, y, extra_cls="", inner_id=""):
    idattr = f' id="{inner_id}"' if inner_id else ""
    return (f'<div class="pos" style="left:{x}cqw; top:{y}cqh"><div class="chip {extra_cls}"{idattr}>'
            f'<i class="cbg"></i><span class="ctx">{text}</span></div></div>')

def write_scene(sid, fname, ground, panel, css, body, js, dur):
    html = f"""<!doctype html>
<html lang="es">
  <head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>{common_css(sid, ground, panel)}{css}
      </style>
      <div id="root" data-composition-id="{sid}" data-duration="{dur:.2f}">
        <div id="{sid}">
          <div class="bgsl" style="left:58cqw; width:46cqw" data-layout-allow-overflow></div>
          <div class="bgsl" style="left:-30cqw; width:18cqw" data-layout-allow-overflow></div>
          {body}
        </div>
      </div>
      <script>
  const tl = gsap.timeline({{ paused: true }});{bg_js(sid)}{js}
  window.__timelines["{sid}"] = tl;
      </script>
    </template>
  </body>
</html>
"""
    open(os.path.join(OUT, "compositions", fname + ".html"), "w").write(html)

DIAG = (29, 80)

# ───────────────────────── 1 · HOOK ─────────────────────────
s = "s1"
write_scene(s, "01-hook", NIGHT, PETROL, f"""
#s1 .hd {{ top: 16cqh; }}
#s1 .q1 {{ font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 11cqw; line-height: 0.95; color: {WHITE}; }}
#s1 .q2 {{ font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 24cqw; line-height: 0.9; color: {PURPLE}; letter-spacing: -0.01em; }}
#s1-bubble {{ position: absolute; left: 10cqw; top: 54cqh; width: 74cqw; padding: 4cqw 5cqw; background: {PETROL}; border-radius: 4cqw 4cqw 4cqw 0.8cqw; }}
#s1-msg {{ font-family: "Saira"; font-weight: 500; font-size: 7.4cqw; color: {WHITE}; white-space: nowrap; }}
#s1-msg .w {{ display: inline-block; }}
#s1-send {{ position: absolute; left: 50cqw; top: 66cqh; width: 36cqw; height: 6.4cqh; }}
#s1-send-face {{ position: absolute; inset: 0; background: {PURPLE}; border-radius: 1.4cqw; transform: skewX(20deg); box-shadow: 1.2cqw 1.2cqw 0 {PETROL}; }}
#s1-send-txt {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 5.6cqw; letter-spacing: 0.1em; color: {WHITE}; }}
#s1-cursor {{ position: absolute; left: 76cqw; top: 70cqh; width: 9cqw; }}
""", f"""
<div class="hd">
  <div class="q1"><span class="ln"><span>¿Qué pasa cuando</span></span><span class="ln"><span>pulsas</span></span></div>
  <div class="q2"><span class="ln"><span>ENVIAR?</span></span></div>
</div>
<div id="s1-bubble"><div id="s1-msg"><span class="w">Hola,</span> <span class="w">¿cómo</span> <span class="w">estás?</span></div></div>
<div id="s1-send"><div id="s1-send-face"></div><div id="s1-send-txt">ENVIAR</div></div>
<svg id="s1-cursor" viewBox="0 0 24 30"><path d="M2 2 L2 24 L8 18.5 L12.5 28 L16.5 26.2 L12 17 L20 17 Z" fill="#ffffff" stroke="#000000" stroke-width="1.6" stroke-linejoin="round" /></svg>
""", f"""
  // titular: arranca con la voz (0.0s)
  tl.fromTo("#s1 .q1 .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out", stagger: 0.06 }}, 0.1);
  // burbuja y botón
  tl.fromTo("#s1-bubble", {{ opacity: 0, x: {DIAG[0]}, y: {DIAG[1]} }}, {{ opacity: 1, x: 0, y: 0, duration: 0.8, ease: "expo.out" }}, 0.2);
  tl.fromTo("#s1-send", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.7)" }}, 0.6);
  // cursor por la diagonal → clic justo antes de "enviar" en la voz
  tl.fromTo("#s1-cursor", {{ opacity: 0, x: 120, y: 330 }}, {{ opacity: 1, x: 0, y: 0, duration: 0.8, ease: "expo.out" }}, 0.9);
  tl.to(["#s1-send", "#s1-cursor"], {{ scale: 0.9, duration: 0.15, ease: "power3.in" }}, 2.05);
  tl.to("#s1-send-face", {{ boxShadow: "0px 0px 0px #002323", duration: 0.15, ease: "power3.in" }}, 2.05);
  tl.to(["#s1-send", "#s1-cursor"], {{ scale: 1, duration: 0.3, ease: "back.out(1.7)" }}, 2.2);
  // la burbuja se estrella: las palabras salen disparadas (offsets fijos, deterministas)
  tl.to("#s1-bubble", {{ backgroundColor: "rgba(0,35,35,0)", duration: 0.2, ease: "power3.in" }}, 2.25);
  tl.to("#s1-msg .w", {{ x: (i) => [-140, 30, 190][i], y: (i) => [-260, 220, -120][i], rotation: (i) => [-18, 12, 24][i], opacity: 0, duration: 0.6, ease: "power3.in" }}, 2.25);
  tl.to("#s1-cursor", {{ x: 60, y: 165, opacity: 0, duration: 0.25, ease: "power3.in" }}, 2.5);
  // ENVIAR? golpea
  tl.fromTo("#s1 .q2 .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out" }}, 2.3);
  tl.fromTo("#s1 .q2", {{ scale: 1.15, transformOrigin: "0% 50%" }}, {{ scale: 1, duration: 0.4, ease: "back.out(1.7)" }}, 2.3);
""", 4.35)

# ───────────────────────── 2 · CINCO PASOS ─────────────────────────
write_scene("s2", "02-cinco-pasos", PETROL, NIGHT, f"""
#s2 .lbl {{ position: absolute; left: 0; right: 0; top: 24cqh; text-align: center; font-size: 4.6cqw; }}
#s2-card {{ position: absolute; left: 26cqw; top: 33cqh; width: 48cqw; height: 30cqh; }}
#s2-card-face {{ position: absolute; inset: 0; background: {PURPLE}; border-radius: 3cqw; transform: skewX(20deg); box-shadow: 0 0 0 {NIGHT}; }}
#s2-num {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 46cqw; line-height: 1; color: {WHITE}; }}
#s2 .big {{ position: absolute; left: 0; right: 0; top: 67cqh; text-align: center; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 17cqw; line-height: 0.95; color: {WHITE}; }}
""", f"""
<div class="lbl">Dentro de un LLM</div>
<div id="s2-card"><div id="s2-card-face"></div><div id="s2-num">5</div></div>
<div class="big"><span class="ln"><span>pasos</span></span></div>
""", f"""
  tl.fromTo("#s2 .lbl", {{ opacity: 0, x: 15, y: 40 }}, {{ opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }}, 0.15);
  // "cinco" en la voz ≈ 1.9s
  tl.fromTo("#s2-card", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.7)" }}, 1.55);
  tl.fromTo("#s2-card-face", {{ boxShadow: "0px 0px 0px #000000" }}, {{ boxShadow: "18px 18px 0px #000000", duration: 0.2, ease: "power3.out" }}, 1.8);
  tl.fromTo("#s2 .big .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out" }}, 2.05);
""", 3.6)

# ───────────────────────── 3 · TOKENIZACIÓN ─────────────────────────
tokens = [("Hola", "15496"), (",", "11"), ("¿", "1222"), ("cómo", "41233"), ("estás", "30422"), ("?", "30")]
grid = [(22, 56), (50, 56), (78, 56), (22, 66), (50, 66), (78, 66)]
chips3 = "".join(
    f'<div class="pos" style="left:{x}cqw; top:{y}cqh"><div class="chip tk">'
    f'<i class="cbg"></i><span class="ctx fa">{t}</span><span class="ctx fb">{n}</span></div></div>'
    for (t, n), (x, y) in zip(tokens, grid))
write_scene("s3", "03-tokenizacion", NIGHT, PETROL, f"""
#s3 .tk {{ min-width: 22cqw; text-align: center; }}
#s3 .tk .fb {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; color: {LILAC}; }}
#s3-sent {{ position: absolute; left: 0; right: 0; top: 58cqh; text-align: center; font-family: "Saira"; font-weight: 500; font-size: 8cqw; color: {WHITE}; }}
#s3-note {{ position: absolute; left: 6cqw; right: 6cqw; top: 73cqh; text-align: center; }}
#s3-ex {{ position: absolute; right: 6cqw; top: 49cqh; color: {LILAC}; }}
""", header("Paso 1 · 5", ["Tokenización"], ["No lee palabras.", "Lee números."]) + f"""
<div id="s3-sent">“Hola, ¿cómo estás?”</div>
{chips3}
<div id="s3-note" class="tag">token = palabra, trozo o signo</div>
<div id="s3-ex" class="tag">ejemplo</div>
""", header_js("s3", 0.1) + """
  tl.fromTo("#s3-sent", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 0.5);
  // "tu texto se parte en tokens" ≈ 0.9s
  tl.to("#s3-sent", { opacity: 0, scale: 0.9, duration: 0.25, ease: "power3.in" }, 1.0);
  tl.fromTo("#s3 .tk", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)", stagger: 0.08 }, 1.15);
  tl.fromTo("#s3-note", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 1.8);
  // "cada token se convierte en un número" ≈ 2.2s → cada chip se voltea
  tl.fromTo("#s3 .tk .fb", { rotationX: -90, opacity: 0 }, { rotationX: -90, opacity: 0, duration: 0.01 }, 0);
  tl.to("#s3 .tk .fa", { rotationX: 90, opacity: 0, duration: 0.15, ease: "power3.in", stagger: 0.22 }, 2.6);
  tl.to("#s3 .tk .fb", { rotationX: 0, opacity: 1, duration: 0.3, ease: "expo.out", stagger: 0.22 }, 2.75);
  tl.fromTo("#s3-ex", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power3.out" }, 3.2);
""", 6.5)

# ───────────────────────── 4 · EMBEDDINGS ─────────────────────────
dots = [  # (palabra, x0,y0 inicio disperso, x1,y1 tras atraerse) en cqw/cqh dentro del mapa
    ("perro", 16, 70, 26, 65), ("gato", 46, 73, 36, 70),
    ("rey", 50, 50, 62, 53), ("reina", 84, 60, 74, 57),
]
dots_html = "".join(
    f'<div class="dot" id="s4-d{i}" style="left:{x0}cqw; top:{y0}cqh"><i></i><span>{w}</span></div>' for i, (w, x0, y0, _, _) in enumerate(dots))
decor = [(14, 52), (30, 58), (66, 72), (86, 71), (40, 62), (58, 66), (88, 49)]
decor_html = "".join(f'<i class="dec" style="left:{x}cqw; top:{y}cqh"></i>' for x, y in decor)
write_scene("s4", "04-embeddings", PETROL, NIGHT, f"""
#s4-map {{ position: absolute; left: 6cqw; right: 6cqw; top: 45cqh; height: 31cqh; border: 0.3cqw solid rgba(185,140,255,0.35);
  background-image: linear-gradient(rgba(143,163,163,0.12) 1px, transparent 1px), linear-gradient(90deg, rgba(143,163,163,0.12) 1px, transparent 1px);
  background-size: 8cqw 8cqw; }}
#s4 .dot {{ position: absolute; width: 0; height: 0; }}
#s4 .dot i {{ position: absolute; left: -1.6cqw; top: -1.6cqw; width: 3.2cqw; height: 3.2cqw; border-radius: 50%; background: {WHITE}; }}
#s4 .dot span {{ position: absolute; left: 2.6cqw; top: -2.6cqw; font-family: "JetBrains Mono"; font-size: 4.4cqw; color: {WHITE}; white-space: nowrap; }}
#s4 .dec {{ position: absolute; width: 1.6cqw; height: 1.6cqw; margin: -0.8cqw; border-radius: 50%; background: {MIST}; opacity: 0.5; }}
#s4 .halo {{ position: absolute; border: 0.5cqw solid {PURPLE}; border-radius: 2cqw; transform: skewX(20deg); }}
#s4-h1 {{ left: 18cqw; top: 61.5cqh; width: 36cqw; height: 11.5cqh; }}
#s4-h2 {{ left: 55cqw; top: 49.5cqh; width: 38cqw; height: 10cqh; }}
#s4-note {{ position: absolute; left: 6cqw; right: 6cqw; top: 78cqh; text-align: center; }}
""", header("Paso 2 · 5", ["Embeddings"], ["Un punto en un mapa", "de significados"]) + f"""
<div id="s4-map"></div>
{decor_html}
<div id="s4-h1" class="halo"></div><div id="s4-h2" class="halo"></div>
{dots_html}
<div id="s4-note" class="tag">vectores de cientos o miles de dimensiones</div>
""", header_js("s4", 0.1) + f"""
  tl.fromTo("#s4-map", {{ opacity: 0, scale: 0.96 }}, {{ opacity: 1, scale: 1, duration: 0.8, ease: "expo.out" }}, 0.7);
  tl.fromTo("#s4 .dec", {{ opacity: 0, scale: 0 }}, {{ opacity: 0.5, scale: 1, duration: 0.4, ease: "back.out(1.7)", stagger: 0.05 }}, 1.2);
  // "cada token es un vector" ≈ 1.8s → los puntos caen
  tl.fromTo("#s4 .dot", {{ opacity: 0, scale: 0 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)", stagger: 0.12 }}, 1.85);
  // "mapa de significados" ≈ 3.6s → los pares se atraen
  {"".join(f'tl.to("#s4-d{i}", {{ x: {(x1-x0)*10.8:.0f}, y: {(y1-y0)*19.2:.0f}, duration: 0.8, ease: "power4.inOut" }}, 3.0);' for i, (_, x0, y0, x1, y1) in enumerate(dots))}
  tl.fromTo("#s4 .halo", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)", stagger: 0.15 }}, 3.8);
  tl.fromTo("#s4-note", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, 4.3);
""", 5.95)

# ───────────────────────── 5 · ATENCIÓN ─────────────────────────
words = [("El", 18, 44), ("banco", 50, 44), ("de", 82, 44), ("la", 34, 52), ("plaza", 72, 52), ("estaba", 18.5, 60), ("ocupado", 51, 60)]
W, H = 1080, 1920
bx, by = 50 * W / 100, 44 * H / 100
lines = []
for i, (w, x, y) in enumerate(words):
    if w == "banco":
        continue
    px, py = x * W / 100, y * H / 100
    lines.append(f'<line class="att{" att-plaza" if w == "plaza" else ""}" x1="{bx:.0f}" y1="{by:.0f}" x2="{px:.0f}" y2="{py:.0f}" />')
# "por qué": de plaza a la tarjeta del banco de parque
lines.append(f'<line id="s5-why" x1="{72*W/100:.0f}" y1="{54.6*H/100:.0f}" x2="{73*W/100:.0f}" y2="{67*H/100:.0f}" />')
ICON_DIR = os.path.join(OUT, "assets", "icons")
def icon(name, cls):
    svg = open(os.path.join(ICON_DIR, name + ".svg")).read()
    return svg.replace('<svg ', f'<svg class="ico {cls}" ', 1).replace('width="1em" height="1em" ', "")
CHECK = f'<svg viewBox="0 0 24 24"><path d="M4 12.5 L9.5 18 L20 6" fill="none" stroke="{WHITE}" stroke-width="3.6" stroke-linecap="square" /></svg>'
CROSS = f'<svg viewBox="0 0 24 24"><path d="M5 5 L19 19 M19 5 L5 19" fill="none" stroke="{WHITE}" stroke-width="3.6" stroke-linecap="square" /></svg>'
chips5 = "".join(chip(w, x, y, "wk" + (" key" if w == "banco" else "") + (" plz" if w == "plaza" else "")) for w, x, y in words)
write_scene("s5", "05-atencion", NIGHT, PETROL, f"""
#s5-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
#s5 .att {{ stroke: rgba(255,255,255,0.45); stroke-width: 4; }}
#s5-why {{ stroke: {LILAC}; stroke-width: 6; }}
#s5 .key .cbg {{ background: {PURPLE}; border-color: {PURPLE}; box-shadow: 1cqw 1cqw 0 {PETROL}; }}
#s5 .opt {{ position: absolute; top: 67cqh; width: 38cqw; height: 13cqh; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 0.6cqh; }}
#s5 .opt .obg {{ position: absolute; inset: 0; background: {PETROL}; border: 0.45cqw solid rgba(255,255,255,0.35); border-radius: 2cqw; transform: skewX(20deg); }}
#s5 .ico {{ position: relative; width: 15cqw; height: 15cqw; color: {WHITE}; }}
#s5 .olbl {{ position: relative; font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 4.6cqw; line-height: 1.05; color: {WHITE}; text-align: center; }}
#s5-bank {{ left: 7cqw; }}
#s5-bank .olbl {{ font-size: 3.8cqw; }}
#s5-bench {{ left: 53cqw; }}
#s5 .badge {{ position: absolute; top: -2cqh; right: 0cqw; width: 9cqw; height: 9cqw; display: flex; align-items: center; justify-content: center; border-radius: 1.4cqw; }}
#s5 .badge svg {{ width: 6cqw; height: 6cqw; }}
#s5-yes {{ background: {PURPLE}; }}
#s5-no {{ background: #5e6b6b; }}
""", header("Paso 3 · 5", ["Atención"], ["Lee todo tu mensaje", "a la vez"]) + f"""
<svg id="s5-svg" viewBox="0 0 {W} {H}" preserveAspectRatio="none">{"".join(lines)}</svg>
{chips5}
<div id="s5-bank" class="opt"><i class="obg"></i>{icon("bank", "bank")}<span class="olbl">entidad<br/>financiera</span><span id="s5-no" class="badge">{CROSS}</span></div>
<div id="s5-bench" class="opt"><i class="obg"></i>{icon("bench", "bench")}<span class="olbl">asiento</span><span id="s5-yes" class="badge">{CHECK}</span></div>
""", header_js("s5", 0.1) + """
  tl.fromTo("#s5 .wk", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out", stagger: 0.06 }, 0.9);
  // "lee todo tu mensaje a la vez" ≈ 1.9s → líneas desde banco a TODAS las palabras a la vez
  document.querySelectorAll("#s5 .att, #s5-why").forEach((l) => {
    const len = Math.hypot(l.x2.baseVal.value - l.x1.baseVal.value, l.y2.baseVal.value - l.y1.baseVal.value);
    l.setAttribute("stroke-dasharray", len.toFixed(1));
    l.setAttribute("stroke-dashoffset", len.toFixed(1));
    if (l.id !== "s5-why") tl.fromTo(l, { attr: { "stroke-dashoffset": len } }, { attr: { "stroke-dashoffset": 0 }, duration: 0.8, ease: "power4.inOut" }, 1.95);
  });
  // "Por eso sabe que este banco…" ≈ 4.6s → plaza pesa más
  tl.to("#s5 .att:not(.att-plaza)", { attr: { stroke: "rgba(255,255,255,0.15)" }, duration: 0.4, ease: "power3.out" }, 4.6);
  tl.to("#s5 .att-plaza", { attr: { "stroke-width": 14, stroke: "#9641fa" }, duration: 0.4, ease: "expo.out" }, 4.6);
  tl.fromTo("#s5 .plz .cbg", { borderColor: "#b98cff" }, { borderColor: "#9641fa", backgroundColor: "#9641fa", duration: 0.3, ease: "power3.out" }, 4.75);
  // ¿qué banco? — aparecen las dos opciones
  tl.fromTo("#s5 .opt", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out", stagger: 0.12 }, 4.9);
  tl.fromTo("#s5 .badge", { opacity: 0, scale: 0 }, { opacity: 0, scale: 0, duration: 0.01 }, 0);
  // se descarta la entidad financiera
  tl.to("#s5-bank", { opacity: 0.4, duration: 0.3, ease: "power3.out" }, 5.75);
  tl.to("#s5-no", { opacity: 1, scale: 1, rotation: -8, duration: 0.4, ease: "back.out(1.7)" }, 5.75);
  // plaza → asiento (≈ 6.3s "asiento")
  tl.to("#s5-why", { attr: { "stroke-dashoffset": 0 }, duration: 0.4, ease: "power4.out" }, 5.95);
  tl.to("#s5-bench", { scale: 1.06, duration: 0.4, ease: "back.out(1.7)" }, 6.2);
  tl.to("#s5-bench .obg", { borderColor: "#9641fa", boxShadow: "12px 12px 0px #002323", duration: 0.2, ease: "power3.out" }, 6.2);
  tl.to("#s5-bench .ico", { color: "#b98cff", duration: 0.2, ease: "power3.out" }, 6.2);
  tl.to("#s5-yes", { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)" }, 6.3);
""", 7.45)

# ───────────────────────── 6 · PREDICCIÓN ─────────────────────────
bars = [("ocupado", 78), ("vacío", 14), ("lleno", 8)]
bars_html = "".join(
    f'<div class="row{" top" if i == 0 else ""}"><span class="bw">{w}</span><span class="track"><i class="fill" style="width:{p}%"></i></span></div>'
    for i, (w, p) in enumerate(bars))
write_scene("s6", "06-prediccion", PETROL, NIGHT, f"""
#s6-code {{ position: absolute; left: 6cqw; right: 6cqw; top: 44cqh; padding: 4cqw 5cqw; background: {NIGHT}; border-radius: 2cqw;
  font-family: "JetBrains Mono"; font-size: 5.6cqw; line-height: 1.5; color: {WHITE}; }}
#s6-next {{ color: {LILAC}; }}
#s6-cur {{ display: inline-block; width: 0.6em; height: 1.1em; background: {PURPLE}; vertical-align: -0.2em; margin-left: 0.1em; }}
#s6-bars {{ position: absolute; left: 6cqw; right: 6cqw; top: 62.4cqh; display: flex; flex-direction: column; gap: 0.8cqh; }}
#s6 .row {{ display: flex; align-items: center; gap: 3cqw; }}
#s6 .bw {{ width: 26cqw; font-family: "JetBrains Mono"; font-size: 4.4cqw; line-height: 3cqh; color: {WHITE}; }}
#s6 .track {{ position: relative; flex: 1; height: 3cqh; }}
#s6 .fill {{ position: absolute; left: 0; top: 0; bottom: 0; background: rgba(255,255,255,0.3); transform-origin: left; border-radius: 0.6cqw; }}
#s6 .top .fill {{ background: {PURPLE}; }}
#s6 .top .bw {{ color: {LILAC}; }}
#s6-ex {{ position: absolute; left: 6cqw; top: 59.4cqh; color: {LILAC}; }}
#s6-temp {{ position: absolute; right: 6cqw; top: 59cqh; padding: 0.6cqw 2.6cqw; }}
#s6-temp i {{ position: absolute; inset: 0; border: 0.35cqw solid {WHITE}; transform: skewX(20deg); }}
#s6-temp span {{ position: relative; color: {WHITE}; }}
#s6-loop {{ position: absolute; left: 6cqw; right: 6cqw; top: 75.6cqh; display: flex; align-items: center; justify-content: center; gap: 3cqw;
  font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 7cqw; color: {WHITE}; }}
#s6-loop svg {{ width: 8cqw; height: 8cqw; }}
""", header("Paso 4 · 5", ["Predicción"], ["Elige la siguiente palabra…", "y repite"]) + f"""
<div id="s6-code">El banco de la plaza estaba <span id="s6-next"></span><i id="s6-cur"></i></div>
<div id="s6-ex" class="tag">ejemplo</div>
<div id="s6-temp" class="tag"><i></i><span>temperatura</span></div>
<div id="s6-bars">{bars_html}</div>
<div id="s6-loop"><svg viewBox="0 0 48 48"><path d="M40 24a16 16 0 1 1-4.7-11.3" fill="none" stroke="{PURPLE}" stroke-width="5" stroke-linecap="square" /><path d="M38 4 L38 15 L27 15" fill="none" stroke="{PURPLE}" stroke-width="5" stroke-linecap="square" /></svg><span>token a token</span></div>
""", header_js("s6", 0.1) + """
  tl.fromTo("#s6-code", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.8, ease: "expo.out" }, 0.8);
  tl.fromTo("#s6-cur", { opacity: 1 }, { opacity: 0, duration: 0.5, ease: "steps(1)", repeat: 7, yoyo: true }, 1.0);
  // "calcula qué palabra es más probable" ≈ 1.9s → crecen las barras
  tl.fromTo("#s6 .row", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out", stagger: 0.1 }, 1.9);
  tl.fromTo("#s6 .fill", { scaleX: 0 }, { scaleX: 1, duration: 0.8, ease: "power4.out", stagger: 0.1 }, 2.1);
  tl.fromTo("#s6-ex", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power3.out" }, 2.4);
  tl.fromTo("#s6-temp", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)" }, 2.8);
  // "la elige" ≈ 3.9s
  tl.fromTo("#s6 .top", { scale: 1 }, { scale: 1.06, transformOrigin: "0% 50%", duration: 0.2, ease: "power3.out", yoyo: true, repeat: 1 }, 3.9);
  // "la añade" ≈ 4.7s → se escribe en la frase
  const next = document.getElementById("s6-next"); const word = "ocupado"; const st = { n: 0 };
  tl.fromTo(st, { n: 0 }, { n: word.length, duration: word.length * 0.04, ease: "none",
    onUpdate: () => { next.textContent = word.slice(0, Math.round(st.n)); } }, 4.7);
  // "token a token" ≈ 6.8s
  tl.fromTo("#s6-loop", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 6.7);
  tl.fromTo("#s6-loop svg", { rotation: -200 }, { rotation: 0, transformOrigin: "50% 50%", duration: 0.8, ease: "power4.out" }, 6.7);
""", 8.25)

# ───────────────────────── 7 · RLHF ─────────────────────────
THUMB = "M2 21h4V9H2v12zm20-11c0-1.1-.9-2-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6C6.2 7.9 6 8.4 6 9v10c0 1.1.9 2 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2z"
cards = "".join(
    f'<div class="card" style="left:{x}cqw"><i class="cbg2"></i><b style="width:80%"></b><b style="width:62%"></b><b style="width:72%"></b>'
    f'<svg class="th {cls}" viewBox="0 0 24 24"><path d="{THUMB}" /></svg></div>'
    for x, cls in [(9, "up"), (53, "down")])
chips7 = "".join(chip(t, x, 68.5, "ok") for i, (t, x) in enumerate([("útil", 20), ("seguro", 76)])) + chip("sigue instrucciones", 50, 77, "ok")
write_scene("s7", "07-rlhf", NIGHT, PETROL, f"""
#s7 .card {{ position: absolute; top: 44cqh; width: 40cqw; height: 18cqh; padding: 4cqw 5cqw; display: flex; flex-direction: column; gap: 1.6cqh; }}
#s7 .card .cbg2 {{ position: absolute; inset: 0; background: {PETROL}; border-radius: 2cqw; transform: skewX(20deg); }}
#s7 .card b {{ position: relative; display: block; height: 1.6cqh; background: rgba(255,255,255,0.35); border-radius: 0.6cqw; }}
#s7 .th {{ position: absolute; right: -2cqw; bottom: -3cqh; width: 16cqw; height: 16cqw; }}
#s7 .th.up path {{ fill: {LILAC}; }}
#s7 .th.down path {{ fill: {MIST}; }}
#s7 .ok .ctx {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 5.6cqw; }}
""", header("Paso 5 · 5", ["RLHF"], ["Personas puntúan", "sus respuestas"]) + cards + chips7, header_js("s7", 0.1) + """
  tl.fromTo("#s7 .card", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out", stagger: 0.1 }, 0.9);
  // "personas puntúan" ≈ 1.1s → los pulgares estampan
  tl.fromTo("#s7 .th.up", { scale: 1.8, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.7)" }, 1.5);
  tl.fromTo("#s7 .th.down", { scale: 1.8, opacity: 0, rotation: 180 }, { scale: 1, opacity: 1, rotation: 180, duration: 0.4, ease: "back.out(1.7)" }, 1.8);
  // "útil y seguro" ≈ 3.3s
  tl.fromTo("#s7 .ok", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)", stagger: 0.18 }, 2.7);
""", 4.8)

# ───────────────────────── 8 · RESUMEN ─────────────────────────
chain = ["Tu texto", "Tokens", "Vectores", "Atención", "Siguiente palabra"]
links = "".join(
    f'<div class="lk{" last" if i == len(chain) - 1 else ""}" style="top:{21 + i * 8.6}cqh"><i class="lbg"></i><span>{t}</span></div>'
    + (f'<div class="ar" style="top:{21 + i * 8.6 + 6.0}cqh">↓</div>' if i < len(chain) - 1 else "")
    for i, t in enumerate(chain))
write_scene("s8", "08-resumen", PETROL, NIGHT, f"""
#s8 .lbl {{ position: absolute; left: 6cqw; top: 15cqh; }}
#s8 .lk {{ position: absolute; left: 14cqw; right: 14cqw; height: 5.6cqh; display: flex; align-items: center; justify-content: center;
  font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 6cqw; color: {WHITE}; }}
#s8 .lk .lbg {{ position: absolute; inset: 0; border: 0.4cqw solid rgba(255,255,255,0.4); border-radius: 1.2cqw; transform: skewX(20deg); }}
#s8 .lk span {{ position: relative; }}
#s8 .ar {{ position: absolute; left: 0; right: 0; height: 2.6cqh; text-align: center; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 5cqw; line-height: 2.6cqh; color: {LILAC}; }}
#s8-np {{ position: absolute; left: 0; right: 0; top: 64cqh; text-align: center; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 11cqw; color: {WHITE}; }}
#s8-card {{ position: absolute; left: 18cqw; right: 18cqw; top: 72cqh; height: 9cqh; }}
#s8-card-face {{ position: absolute; inset: 0; background: {PURPLE}; border-radius: 2.4cqw; transform: skewX(20deg); box-shadow: 0 0 0 {NIGHT}; }}
#s8-card-txt {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 12cqw; color: {WHITE}; }}
""", f"""
<div class="lbl">En resumen</div>
{links}
<div id="s8-np"><span class="ln"><span>No piensa.</span></span></div>
<div id="s8-card"><div id="s8-card-face"></div><div id="s8-card-txt">Predice.</div></div>
""", """
  tl.fromTo("#s8 .lbl", { opacity: 0, x: 15, y: 40 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }, 0.1);
  tl.fromTo("#s8 .lk", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out", stagger: 0.2 }, 0.3);
  tl.fromTo("#s8 .ar", { opacity: 0 }, { opacity: 1, duration: 0.2, ease: "power3.out", stagger: 0.2 }, 0.5);
  // se encienden de arriba abajo
  tl.to("#s8 .lk .lbg", { borderColor: "#b98cff", duration: 0.2, ease: "power3.out", stagger: 0.2 }, 0.6);
  tl.to("#s8 .lk.last .lbg", { backgroundColor: "#9641fa", borderColor: "#9641fa", duration: 0.3, ease: "power3.out" }, 1.5);
  // "un LLM no piensa" ≈ 1.85s
  tl.fromTo("#s8-np .ln > span", { yPercent: 120 }, { yPercent: 0, duration: 0.4, ease: "expo.out" }, 1.9);
  // "Predice." ≈ 4.1s
  tl.fromTo("#s8-card", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.7)" }, 4.0);
  tl.fromTo("#s8-card-face", { boxShadow: "0px 0px 0px #000000" }, { boxShadow: "16px 16px 0px #000000", duration: 0.2, ease: "power3.out" }, 4.25);
""", 5.2)

# ───────────────────────── index.html ─────────────────────────
hosts = "\n".join(
    f'      <div id="h-{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{f}.html" '
    f'data-start="{a}" data-duration="{b - a:.2f}" data-track-index="1" data-width="1080" data-height="1920"></div>'
    for sid, f, a, b, _, _ in SCENES)
cuts = [b for _, _, _, b, _, _ in SCENES]  # cortes en 4.35 … 46.1 (el último entra en el cierre)
wipes = "\n".join(
    f'  tl.fromTo("#wipe", {{ xPercent: -100 }}, {{ xPercent: 100, duration: 0.9, ease: "power4.inOut", immediateRender: false }}, {c - 0.45:.2f});'
    for c in cuts)
index = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>{FONTS}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; overflow: hidden; background: #000000; }}
      #root {{ width: 100%; height: 100%; position: relative; background: #000000; container-type: size; overflow: hidden; }}
      /* slant wipe: cubre el frame entero en su punto medio (x=0) */
      #wipe {{ position: absolute; top: -5cqh; height: 110cqh; left: -50cqw; width: 200cqw; background: {PURPLE}; transform: skewX(20deg); z-index: 50; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{hosts}
      <div id="h-bg-out" class="clip" data-composition-id="ef-bg-slants" data-composition-src="assets/brand/blocks/bg-slants.html"
           data-start="{OUTRO_START}" data-duration="{TOTAL - OUTRO_START:.2f}" data-track-index="2" data-width="1080" data-height="1920"></div>
      <div id="h-logo" class="clip" data-composition-id="ef-logo-sting" data-composition-src="assets/brand/blocks/logo-sting.html"
           data-start="{OUTRO_START}" data-duration="{TOTAL - OUTRO_START:.2f}" data-track-index="3" data-width="1080" data-height="1920"></div>
      <div id="h-cta" class="clip" data-composition-id="ef-cta-subscribe" data-composition-src="assets/brand/blocks/cta-subscribe.html"
           data-variable-values='{{"label":"Sígueme","done":"Siguiendo"}}'
           data-start="{OUTRO_START + 0.8:.2f}" data-duration="{TOTAL - OUTRO_START - 0.8:.2f}" data-track-index="4" data-width="1080" data-height="1920"></div>
      <div id="wipe" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="9" data-layout-allow-overflow></div>
      <audio id="vo" src="audio.mp3" data-start="0" data-duration="47.38" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
  const tl = gsap.timeline({{ paused: true }});
  gsap.set("#wipe", {{ xPercent: -100 }});
{wipes}
  window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(OUT, "index.html"), "w").write(index)
print("ok", [s[1] for s in SCENES])
