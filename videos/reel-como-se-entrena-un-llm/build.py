#!/usr/bin/env python3
"""Genera el reel 'cómo se entrena un LLM' (estilo el-frontend, 1080x1920).
Tiempos de escena = arranques de frase detectados en audio.mp3 (silencedetect).
Uso: python3 -I build.py <carpeta-del-video>"""
import sys, os

OUT = sys.argv[1]
os.makedirs(os.path.join(OUT, "compositions"), exist_ok=True)

NIGHT, PETROL, PURPLE, LILAC, WHITE, MIST = "#000000", "#002323", "#9641fa", "#b98cff", "#ffffff", "#8fa3a3"
W, H = 1080, 1920
DIAG = (29, 80)

# (id, archivo, inicio global, fin global, suelo, panel de fondo)
SCENES = [
    ("s1", "01-hook", 0.0, 6.7, NIGHT, PETROL),
    ("s2", "02-tres-fases", 6.7, 10.2, PETROL, NIGHT),
    ("s3", "03-preentrenamiento", 10.2, 16.63, NIGHT, PETROL),
    ("s4", "04-el-juego", 16.63, 27.78, PETROL, NIGHT),
    ("s5", "05-escala", 27.78, 37.75, NIGHT, PETROL),
    ("s6", "06-modelo-base", 37.75, 47.68, PETROL, NIGHT),
    ("s7", "07-ajuste-fino", 47.68, 56.77, NIGHT, PETROL),
    ("s8", "08-rlhf", 56.77, 65.53, PETROL, NIGHT),
    ("s9", "09-resumen", 65.53, 70.7, NIGHT, PETROL),
]
OUTRO_START, TOTAL, AUDIO = 70.7, 74.7, 71.97

FONTS = """
@font-face { font-family: "Saira Semi Condensed"; font-weight: 700; src: url("assets/brand/fonts/SairaSemiCondensed-700.woff2") format("woff2"); }
@font-face { font-family: "Saira Semi Condensed"; font-weight: 800; src: url("assets/brand/fonts/SairaSemiCondensed-800.woff2") format("woff2"); }
@font-face { font-family: "Saira"; font-weight: 400 500; src: url("assets/brand/fonts/Saira-variable.woff2") format("woff2"); }
"""

def other(ground):
    return PETROL if ground == NIGHT else NIGHT

def common_css(sid, ground, panel):
    return FONTS + f"""
#root {{ position: absolute; inset: 0; container-type: size; overflow: hidden; }}
#{sid} {{ position: absolute; inset: 0; background: {ground}; }}
#{sid} .bgsl {{ position: absolute; top: -10cqh; height: 120cqh; background: {panel}; transform: skewX(20deg); }}
#{sid} .hd {{ position: absolute; left: 6cqw; right: 6cqw; top: 20.5cqh; }}
#{sid} .lbl {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 3.4cqw; letter-spacing: 0.16em; text-transform: uppercase; color: {LILAC}; }}
#{sid} .ttl {{ font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 11cqw; line-height: 0.95; color: {WHITE}; margin-top: 1.2cqw; }}
#{sid} .sub {{ font-family: "Saira"; font-weight: 500; font-size: 5.2cqw; line-height: 1.2; color: {WHITE}; margin-top: 2.2cqw; }}
#{sid} .ln {{ display: block; overflow: hidden; padding-bottom: 0.14em; margin-bottom: -0.14em; }}
#{sid} .ln > span {{ display: block; }}
#{sid} .pos {{ position: absolute; transform: translate(-50%, -50%); }}
#{sid} .chip {{ position: relative; padding: 1.2cqw 3cqw; font-family: "JetBrains Mono"; font-size: 5cqw; color: {WHITE}; white-space: nowrap; }}
#{sid} .chip .cbg {{ position: absolute; inset: 0; background: {other(ground)}; border: 0.4cqw solid {LILAC}; border-radius: 1.2cqw; transform: skewX(20deg); }}
#{sid} .chip .ctx {{ position: relative; display: block; }}
#{sid} .tag {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 3cqw; letter-spacing: 0.12em; text-transform: uppercase; color: {MIST}; }}
#{sid} .def {{ position: absolute; left: 6cqw; right: 6cqw; display: flex; align-items: center; gap: 3cqw; padding: 2cqw 3.4cqw;
  font-family: "Saira"; font-weight: 500; font-size: 4.2cqw; line-height: 1.25; color: {WHITE}; }}
#{sid} .def .dbg {{ position: absolute; inset: 0; border-left: 1.2cqw solid {PURPLE}; background: {other(ground)}; }}
#{sid} .def b {{ position: relative; font-family: "Saira Semi Condensed"; font-weight: 800; color: {LILAC}; text-transform: uppercase; letter-spacing: 0.06em; white-space: nowrap; }}
#{sid} .def span {{ position: relative; }}
#{sid} .ico {{ color: {WHITE}; }}
/* indicador de fase */
#{sid} .stp {{ position: absolute; left: 6cqw; right: 6cqw; top: 14.6cqh; display: flex; gap: 4cqw; }}
#{sid} .st {{ position: relative; flex: 1; height: 3.6cqh; display: flex; align-items: center; justify-content: center;
  font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 3.2cqw; letter-spacing: 0.1em; text-transform: uppercase; color: {MIST}; }}
#{sid} .st .sbg {{ position: absolute; inset: 0; border: 0.35cqw solid rgba(255,255,255,0.28); border-radius: 1cqw; transform: skewX(20deg); }}
#{sid} .st span {{ position: relative; }}
#{sid} .st.done {{ color: {LILAC}; }}
#{sid} .st.done .sbg {{ border-color: {LILAC}; }}
#{sid} .st.on {{ color: {WHITE}; }}
#{sid} .st.on .sbg {{ background: {PURPLE}; border-color: {PURPLE}; box-shadow: 0.9cqw 0.9cqw 0 {other(ground)}; }}
"""

PHASES = ["1 · Leer", "2 · Imitar", "3 · Feedback"]

def stepper(active):
    out = []
    for i, p in enumerate(PHASES):
        st = "on" if i == active else ("done" if i < active else "")
        out.append(f'<div class="st {st}"><i class="sbg"></i><span>{p}</span></div>')
    return '<div class="stp">' + "".join(out) + "</div>"

def stepper_js(sid):
    return f"""
  tl.fromTo("#{sid} .st", {{ opacity: 0, y: -20 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out", stagger: 0.06 }}, 0.05);
  tl.fromTo("#{sid} .st.on", {{ scale: 1 }}, {{ scale: 1.08, duration: 0.2, ease: "power3.out", yoyo: true, repeat: 1 }}, 0.45);"""

def header(label, title_lines, sub_lines):
    t = "".join(f'<span class="ln"><span>{l}</span></span>' for l in title_lines)
    s = "".join(f'<span class="ln"><span>{l}</span></span>' for l in sub_lines)
    return f'<div class="hd"><div class="lbl">{label}</div><h1 class="ttl">{t}</h1><p class="sub">{s}</p></div>'

def header_js(sid, t_lbl, t_ttl, t_sub):
    return f"""
  tl.fromTo("#{sid} .lbl", {{ opacity: 0, x: 15, y: 40 }}, {{ opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }}, {t_lbl});
  tl.fromTo("#{sid} .ttl .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out", stagger: 0.06 }}, {t_ttl});
  tl.fromTo("#{sid} .sub .ln > span", {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.4, ease: "expo.out", stagger: 0.12 }}, {t_sub});"""

def bg_js(sid):
    return f"""
  tl.fromTo("#{sid} .bgsl", {{ xPercent: 50, opacity: 0 }}, {{ xPercent: 0, opacity: (i) => [0.55, 0.35][i] ?? 0.4, duration: 0.8, ease: "power4.inOut", stagger: 0.08 }}, 0);"""

def definition(did, term, text, top):
    return f'<div id="{did}" class="def" style="top:{top}cqh"><i class="dbg"></i><b>{term}</b><span>{text}</span></div>'

def def_js(did, t):
    return f"""
  tl.fromTo("#{did}", {{ opacity: 0, x: {DIAG[0]}, y: {DIAG[1]} }}, {{ opacity: 1, x: 0, y: 0, duration: 0.6, ease: "expo.out" }}, {t});"""

def chip(text, x, y, extra_cls="", inner_id=""):
    idattr = f' id="{inner_id}"' if inner_id else ""
    return (f'<div class="pos" style="left:{x}cqw; top:{y}cqh"><div class="chip {extra_cls}"{idattr}>'
            f'<i class="cbg"></i><span class="ctx">{text}</span></div></div>')

ICON_DIR = os.path.join(OUT, "assets", "icons")
def icon(name, cls=""):
    svg = open(os.path.join(ICON_DIR, name + ".svg")).read()
    return svg.replace("<svg ", f'<svg class="ico {cls}" ', 1).replace('width="1em" height="1em" ', "")

CHECK = f'<svg viewBox="0 0 24 24"><path d="M4 12.5 L9.5 18 L20 6" fill="none" stroke="{WHITE}" stroke-width="3.6" stroke-linecap="square" /></svg>'
CROSS = f'<svg viewBox="0 0 24 24"><path d="M5 5 L19 19 M19 5 L5 19" fill="none" stroke="{WHITE}" stroke-width="3.6" stroke-linecap="square" /></svg>'
THUMB = "M2 21h4V9H2v12zm20-11c0-1.1-.9-2-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6C6.2 7.9 6 8.4 6 9v10c0 1.1.9 2 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2z"
LOOP = (f'<svg viewBox="0 0 48 48"><path d="M40 24a16 16 0 1 1-4.7-11.3" fill="none" stroke="{PURPLE}" stroke-width="5" stroke-linecap="square" />'
        f'<path d="M38 4 L38 15 L27 15" fill="none" stroke="{PURPLE}" stroke-width="5" stroke-linecap="square" /></svg>')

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

dur = {s[0]: s[3] - s[2] for s in SCENES}

# ───────────────────────── 1 · HOOK ─────────────────────────
# voz: "¿Cómo aprende una IA a escribir como un humano?" 0.1–3.8 · "Jugando a adivinar." 4.75–6.0
write_scene("s1", "01-hook", NIGHT, PETROL, f"""
#s1 .hd {{ top: 16cqh; }}
#s1 .q1 {{ font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 10.4cqw; line-height: 0.95; color: {WHITE}; }}
#s1 .q1 .acc {{ color: {LILAC}; }}
#s1-type {{ position: absolute; left: 6cqw; right: 6cqw; top: 44cqh; padding: 4cqw 5cqw; background: {PETROL}; border-radius: 2cqw;
  font-family: "JetBrains Mono"; font-size: 6.4cqw; line-height: 1.4; color: {WHITE}; white-space: nowrap; }}
#s1-blank {{ position: relative; display: inline-block; min-width: 2.2em; text-align: center; color: {LILAC}; }}
#s1-blank .q {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; border-bottom: 0.6cqw solid {LILAC}; color: {WHITE}; }}
#s1-card {{ position: absolute; left: 14cqw; right: 14cqw; top: 58cqh; height: 15cqh; }}
#s1-card-face {{ position: absolute; inset: 0; background: {PURPLE}; border-radius: 3cqw; transform: skewX(20deg); box-shadow: 0 0 0 {PETROL}; }}
#s1-card-txt {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center;
  font-family: "Saira Semi Condensed"; font-weight: 800; color: {WHITE}; line-height: 0.95; }}
#s1-card-txt small {{ font-size: 6cqw; letter-spacing: 0.08em; text-transform: uppercase; }}
#s1-card-txt span {{ font-size: 15cqw; }}
""", f"""
<div class="hd"><div class="q1">
  <span class="ln"><span>¿Cómo aprende</span></span>
  <span class="ln"><span>una IA a escribir</span></span>
  <span class="ln"><span class="acc">como un humano?</span></span>
</div></div>
<div id="s1-type">Érase una <span id="s1-blank"><span id="s1-word">vez</span><span class="q">?</span></span></div>
<div id="s1-card"><div id="s1-card-face"></div><div id="s1-card-txt"><small>Jugando a</small><span>ADIVINAR</span></div></div>
""", """
  tl.fromTo("#s1 .q1 .ln > span", { yPercent: 120 }, { yPercent: 0, duration: 0.4, ease: "expo.out", stagger: 0.35 }, 0.1);
  tl.fromTo("#s1-type", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.8, ease: "expo.out" }, 1.4);
  tl.fromTo("#s1-word", { opacity: 0 }, { opacity: 0, duration: 0.01 }, 0);
  tl.fromTo("#s1-blank .q", { scale: 1 }, { scale: 1.25, duration: 0.3, ease: "power3.out", yoyo: true, repeat: 3 }, 2.4);
  // "Jugando a adivinar" (4.75)
  tl.fromTo("#s1-card", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.7)" }, 4.65);
  tl.fromTo("#s1-card-face", { boxShadow: "0px 0px 0px #002323" }, { boxShadow: "18px 18px 0px #002323", duration: 0.2, ease: "power3.out" }, 4.95);
  // la IA adivina: el hueco se llena con "vez"
  tl.to("#s1-blank .q", { opacity: 0, duration: 0.15, ease: "power3.in" }, 5.6);
  tl.fromTo("#s1-word", { opacity: 0, yPercent: 60 }, { opacity: 1, yPercent: 0, duration: 0.4, ease: "back.out(1.7)" }, 5.7);
""", dur["s1"])

# ───────────────────────── 2 · TRES FASES ─────────────────────────
# voz: "Un LLM se entrena en tres fases." 0.1–3.0 ("tres" ≈ 1.7)
phases = [("1", "Preentrenamiento", "leer"), ("2", "Ajuste fino", "imitar"), ("3", "RLHF", "recibir feedback")]
ph_html = "".join(
    f'<div class="ph" style="top:{37 + i * 12.5}cqh"><i class="pbg"></i><span class="pn">{n}</span>'
    f'<span class="pt"><b>{t}</b><em>{v}</em></span></div>' for i, (n, t, v) in enumerate(phases))
write_scene("s2", "02-tres-fases", PETROL, NIGHT, f"""
#s2 .lbl {{ position: absolute; left: 6cqw; top: 17cqh; font-size: 4.4cqw; }}
#s2 .big {{ position: absolute; left: 6cqw; top: 21cqh; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 20cqw; line-height: 0.95; color: {WHITE}; }}
#s2 .big em {{ font-style: normal; color: {LILAC}; }}
#s2 .ph {{ position: absolute; left: 8cqw; right: 8cqw; height: 10cqh; display: flex; align-items: center; gap: 5cqw; padding-left: 5cqw; }}
#s2 .ph .pbg {{ position: absolute; inset: 0; background: {NIGHT}; border-radius: 2cqw; transform: skewX(20deg); }}
#s2 .pn {{ position: relative; width: 14cqw; height: 14cqw; display: flex; align-items: center; justify-content: center; background: {PURPLE}; border-radius: 1.6cqw;
  font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 10cqw; color: {WHITE}; }}
#s2 .pt {{ position: relative; display: flex; flex-direction: column; }}
#s2 .pt b {{ font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 7.4cqw; line-height: 1; color: {WHITE}; }}
#s2 .pt em {{ font-style: normal; font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 4cqw; letter-spacing: 0.12em; text-transform: uppercase; color: {LILAC}; margin-top: 0.6cqh; }}
""", f"""
<div class="lbl">Un LLM se entrena en</div>
<div class="big"><span class="ln"><span><em>3</em> fases</span></span></div>
{ph_html}
""", """
  tl.fromTo("#s2 .lbl", { opacity: 0, x: 15, y: 40 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }, 0.1);
  tl.fromTo("#s2 .big .ln > span", { yPercent: 120 }, { yPercent: 0, duration: 0.4, ease: "expo.out" }, 1.55);
  tl.fromTo("#s2 .ph", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.6, ease: "expo.out", stagger: 0.22 }, 1.8);
  tl.fromTo("#s2 .pn", { scale: 0.4 }, { scale: 1, duration: 0.4, ease: "back.out(1.7)", stagger: 0.22 }, 1.95);
""", dur["s2"])

# ───────────────────────── 3 · PREENTRENAMIENTO ─────────────────────────
# voz: "Primero," 0.1 · "el preentrenamiento:" 0.7 · "lee billones de palabras" 2.3 · "de internet, libros y código" 4.7–5.9
srcs = [("web", "Internet", 20), ("book-open-page-variant", "Libros", 50), ("code-braces", "Código", 80)]
src_html = "".join(f'<div class="src" id="s3-src{i}" style="left:{x}cqw">{icon(n)}<span>{l}</span></div>' for i, (n, l, x) in enumerate(srcs))
flow_words = ["el", "gato", "def", "que", "París", "return", "la", "agua", "if", "rey", "de", "sol", "for", "mar"]
flow_html = "".join(f'<span class="fw" id="s3-fw{i}">{w}</span>' for i, w in enumerate(flow_words))
flow_js = "".join(
    f'tl.fromTo("#s3-fw{i}", {{ x: {(srcs[i % 3][2] - 50) * 10.8:.0f}, y: 0, opacity: 0, scale: 1 }}, '
    f'{{ keyframes: [{{ opacity: 1, duration: 0.1 }}, {{ x: 0, y: {12 * 19.2:.0f}, scale: 0.5, duration: 0.8, ease: "power2.in" }}, {{ opacity: 0, duration: 0.08 }}] }}, {2.6 + i * 0.19:.2f});\n  '
    for i in range(len(flow_words)))
write_scene("s3", "03-preentrenamiento", NIGHT, PETROL, f"""
#s3 .src {{ position: absolute; top: 40cqh; width: 26cqw; margin-left: -13cqw; display: flex; flex-direction: column; align-items: center; gap: 0.8cqh; }}
#s3 .src .ico {{ width: 14cqw; height: 14cqw; }}
#s3 .src span {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 4.4cqw; color: {WHITE}; }}
#s3 .fw {{ position: absolute; left: 0; width: 100cqw; top: 53.5cqh; text-align: center; }}
#s3 .fw {{ font-family: "JetBrains Mono"; font-size: 4.4cqw; color: {LILAC}; }}
#s3-llm {{ position: absolute; left: 24cqw; right: 24cqw; top: 64cqh; height: 9cqh; }}
#s3-llm-face {{ position: absolute; inset: 0; background: {PURPLE}; border-radius: 2.4cqw; transform: skewX(20deg); box-shadow: 0 0 0 {PETROL}; }}
#s3-llm-txt {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 9cqw; color: {WHITE}; }}
""", stepper(0) + header("Fase 1 · Leer", ["Preentrenamiento"], ["Lee billones de palabras"]) + f"""
{src_html}
{flow_html}
<div id="s3-llm"><div id="s3-llm-face"></div><div id="s3-llm-txt">LLM</div></div>
{definition("s3-def", "Aprende", "gramática, datos y patrones del texto", 75)}
""", stepper_js("s3") + header_js("s3", 0.1, 0.7, 2.25) + f"""
  tl.fromTo("#s3 .src", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 0.35, scale: 1, duration: 0.4, ease: "back.out(1.7)", stagger: 0.1 }}, 2.3);
  tl.fromTo("#s3-llm", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.7)" }}, 2.4);
  tl.fromTo("#s3-llm-face", {{ boxShadow: "0px 0px 0px #002323" }}, {{ boxShadow: "14px 14px 0px #002323", duration: 0.2, ease: "power3.out" }}, 2.65);
  {flow_js}
  // "internet, libros y código" → se encienden al nombrarlos
  tl.to("#s3-src0", {{ opacity: 1, scale: 1.12, duration: 0.3, ease: "back.out(1.7)" }}, 4.75);
  tl.to("#s3-src1", {{ opacity: 1, scale: 1.12, duration: 0.3, ease: "back.out(1.7)" }}, 5.2);
  tl.to("#s3-src2", {{ opacity: 1, scale: 1.12, duration: 0.3, ease: "back.out(1.7)" }}, 5.55);
  tl.to("#s3-llm", {{ scale: 1.06, duration: 0.15, ease: "power3.out", yoyo: true, repeat: 5 }}, 3.0);{def_js("s3-def", 5.75)}
""", dur["s3"])

# ───────────────────────── 4 · EL JUEGO ─────────────────────────
# voz: "Y juega a un solo juego:" 0.1 · "tapa la siguiente palabra e intenta adivinarla." 2.28 ·
#      "Si falla," 5.23 · "ajusta sus parámetros." 5.98 · "Y repite." 7.65 · "Miles de millones de veces." 8.67–10.6
dials = "".join(
    f'<div class="dial" id="s4-k{i}"><svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="16" fill="none" stroke="{LILAC}" stroke-width="3" />'
    f'<line x1="20" y1="20" x2="20" y2="7" stroke="{WHITE}" stroke-width="4" stroke-linecap="round" /></svg></div>' for i in range(6))
rot = [70, -110, 40, 150, -60, 95]
write_scene("s4", "04-el-juego", PETROL, NIGHT, f"""
#s4 .ttl {{ font-size: 10cqw; }}
#s4-sent {{ position: absolute; left: 6cqw; right: 6cqw; top: 38.5cqh; padding: 3cqw 4cqw; background: {NIGHT}; border-radius: 2cqw;
  font-family: "JetBrains Mono"; font-size: 4.8cqw; line-height: 1.4; color: {WHITE}; white-space: nowrap; }}
#s4-ans {{ position: relative; display: inline-block; color: {WHITE}; }}
#s4-cover {{ position: absolute; left: -0.2em; right: -0.2em; top: 0; bottom: 0; background: {PURPLE}; border-radius: 0.8cqw;
  display: flex; align-items: center; justify-content: center; color: {WHITE}; transform-origin: 0% 50%; }}
#s4-ex {{ position: absolute; right: 6cqw; top: 35.6cqh; color: {LILAC}; }}
#s4 .row {{ position: absolute; left: 6cqw; right: 6cqw; display: flex; align-items: center; gap: 3cqw; }}
#s4 .row .tag {{ width: 26cqw; }}
#s4-guess {{ top: 48.6cqh; }}
#s4 .gw {{ position: relative; height: 6cqh; min-width: 30cqw; }}
#s4 .gw .chip {{ position: absolute; left: 0; top: 0.2cqh; }}
#s4 .gw .chip .ctx {{ display: flex; align-items: center; gap: 2cqw; }}
#s4 .gw svg {{ width: 5cqw; height: 5cqw; }}
#s4-g1 .cbg {{ border-color: {MIST}; }}
#s4-g2 .cbg {{ background: {PURPLE}; border-color: {PURPLE}; }}
#s4-err {{ top: 56.4cqh; }}
#s4-track {{ position: relative; flex: 1; height: 3cqh; background: rgba(255,255,255,0.12); border-radius: 0.6cqw; }}
#s4-fill {{ position: absolute; left: 0; top: 0; bottom: 0; width: 100%; background: {LILAC}; border-radius: 0.6cqw; transform-origin: left; }}
#s4-par {{ top: 63cqh; }}
#s4-dials {{ flex: 1; display: flex; justify-content: space-between; }}
#s4 .dial {{ width: 9cqw; height: 9cqw; }}
#s4 .dial svg {{ width: 100%; height: 100%; }}
#s4-loop {{ position: absolute; left: 6cqw; right: 6cqw; top: 71.5cqh; display: flex; align-items: center; justify-content: center; gap: 3cqw;
  font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 7cqw; color: {WHITE}; }}
#s4-loop svg {{ width: 9cqw; height: 9cqw; }}
""", stepper(0) + header("Fase 1 · El juego", ["Adivina la", "siguiente palabra"], []) + f"""
<div id="s4-ex" class="tag">ejemplo</div>
<div id="s4-sent">El gato se sentó en el <span id="s4-ans">sofá<span id="s4-cover">?</span></span></div>
<div id="s4-guess" class="row"><span class="tag">Predicción</span><div class="gw">
  <div class="chip" id="s4-g1"><i class="cbg"></i><span class="ctx">coche <span id="s4-x">{CROSS}</span></span></div>
  <div class="chip" id="s4-g2"><i class="cbg"></i><span class="ctx">sofá {CHECK}</span></div>
</div></div>
<div id="s4-err" class="row"><span class="tag">Error</span><div id="s4-track"><i id="s4-fill"></i></div></div>
<div id="s4-par" class="row"><span class="tag">Parámetros</span><div id="s4-dials">{dials}</div></div>
<div id="s4-loop">{LOOP}<span>× miles de millones</span></div>
""", stepper_js("s4") + """
  tl.fromTo("#s4 .lbl", { opacity: 0, x: 15, y: 40 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }, 0.1);
  tl.fromTo("#s4 .ttl .ln > span", { yPercent: 120 }, { yPercent: 0, duration: 0.4, ease: "expo.out", stagger: 0.08 }, 2.2);
  // la frase aparece completa… y se TAPA la última palabra ("tapa" ≈ 2.4)
  tl.fromTo("#s4-sent", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.6, ease: "expo.out" }, 0.6);
  tl.fromTo("#s4-cover", { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power4.out" }, 2.45);
  tl.fromTo("#s4-ex", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power3.out" }, 2.8);
  // "intenta adivinarla" ≈ 3.8 → predicción 1
  tl.fromTo(["#s4-guess", "#s4-err", "#s4-par"], { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out", stagger: 0.08 }, 3.5);
  tl.fromTo("#s4-g2", { opacity: 0 }, { opacity: 0, duration: 0.01 }, 0);
  tl.fromTo("#s4-g1", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)" }, 3.9);
  tl.fromTo("#s4-fill", { scaleX: 0 }, { scaleX: 0, duration: 0.01 }, 0);
  tl.fromTo("#s4-x", { opacity: 0 }, { opacity: 0, duration: 0.01 }, 0);
  // "Si falla" 5.23 → error alto
  tl.to("#s4-x", { opacity: 1, duration: 0.2, ease: "power3.out" }, 5.2);
  tl.to("#s4-g1", { opacity: 0.5, duration: 0.3, ease: "power3.out" }, 5.25);
  tl.to("#s4-fill", { scaleX: 0.88, duration: 0.6, ease: "power4.out" }, 5.25);
  // "ajusta sus parámetros" 5.98 → giran los diales
""" + "".join(f'  tl.to("#s4-k{i}", {{ rotation: {r}, duration: 0.8, ease: "power4.inOut" }}, {6.0 + i * 0.06:.2f});\n' for i, r in enumerate(rot)) + """
  // "Y repite" 7.65 → nueva predicción: acierta, el error baja
  tl.to("#s4-g1", { opacity: 0, x: -30, duration: 0.25, ease: "power3.in" }, 7.6);
  tl.fromTo("#s4-g2", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)", immediateRender: false }, 7.8);
  tl.to("#s4-fill", { scaleX: 0.08, duration: 0.6, ease: "power4.out" }, 7.9);
  tl.to("#s4-cover", { scaleX: 0, transformOrigin: "100% 50%", duration: 0.3, ease: "power4.in" }, 8.1);
  // "Miles de millones de veces" 8.67
  tl.fromTo("#s4-loop", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 8.65);
  tl.fromTo("#s4-loop svg", { rotation: -200 }, { rotation: 160, transformOrigin: "50% 50%", duration: 2.2, ease: "power2.out" }, 8.65);
""", dur["s4"])

# ───────────────────────── 5 · ESCALA ─────────────────────────
# voz: "Para que te hagas una idea:" 0.1 · "DeepSeek V3 leyó" 1.65 · "catorce coma ocho billones de tokens," 3.54 ·
#      "en más de dos mil GPUs," 5.93 · "durante casi dos meses." ≈ 7.6–9.5
stats = [("text-box-multiple", "s5-n0", "0", "billones de tokens"), ("expansion-card", "s5-n1", "0", "GPUs H800"), ("calendar-month", "s5-n2", "&lt; 2", "meses entrenando")]
stats_html = "".join(
    f'<div class="stat" style="top:{36.5 + i * 11.5}cqh"><i class="sbg2"></i><div class="sic">{icon(ic)}</div>'
    f'<div class="stx"><b id="{nid}">{n}</b><span>{u}</span></div></div>' for i, (ic, nid, n, u) in enumerate(stats))
write_scene("s5", "05-escala", NIGHT, PETROL, f"""
#s5 .stat {{ position: absolute; left: 6cqw; right: 6cqw; height: 9.6cqh; display: flex; align-items: center; gap: 5cqw; }}
#s5 .sbg2 {{ position: absolute; inset: 0; background: {PETROL}; border-radius: 2cqw; transform: skewX(20deg); }}
#s5 .sic {{ position: relative; width: 18cqw; height: 9.6cqh; display: flex; align-items: center; justify-content: center; }}
#s5 .sic .ico {{ width: 12cqw; height: 12cqw; color: {LILAC}; }}
#s5 .stx {{ position: relative; display: flex; flex-direction: column; }}
#s5 .stx b {{ font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 12cqw; line-height: 0.95; color: {WHITE}; }}
#s5 .stx span {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 4cqw; letter-spacing: 0.1em; text-transform: uppercase; color: {LILAC}; }}
""", stepper(0) + header("Un caso real", ["DeepSeek-V3"], []) + stats_html
  + definition("s5-def", "1 billón", "= un millón de millones (10¹²)", 72), stepper_js("s5") + """
  tl.fromTo("#s5 .lbl", { opacity: 0, x: 15, y: 40 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }, 0.1);
  tl.fromTo("#s5 .ttl .ln > span", { yPercent: 120 }, { yPercent: 0, duration: 0.4, ease: "expo.out" }, 1.6);
  tl.fromTo("#s5 .stat", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.6, ease: "expo.out", stagger: 2.1 }, 3.35);
  const fmt0 = (v) => v.toFixed(1).replace(".", ",");
  const fmt1 = (v) => { const n = Math.round(v); return n >= 1000 ? Math.floor(n / 1000) + "." + String(n % 1000).padStart(3, "0") : String(n); };
  const n0 = document.getElementById("s5-n0"), n1 = document.getElementById("s5-n1");
  const c0 = { v: 0 }, c1 = { v: 0 };
  tl.fromTo(c0, { v: 0 }, { v: 14.8, duration: 1.2, ease: "power3.out", onUpdate: () => { n0.textContent = fmt0(c0.v); } }, 3.5);
  tl.fromTo(c1, { v: 0 }, { v: 2048, duration: 1.0, ease: "power3.out", onUpdate: () => { n1.textContent = fmt1(c1.v); } }, 5.9);
  tl.fromTo("#s5-n2", { scale: 1.4, transformOrigin: "0% 50%" }, { scale: 1, duration: 0.4, ease: "back.out(1.7)" }, 7.7);""" + def_js("s5-def", 8.4), dur["s5"])

# ───────────────────────── 6 · MODELO BASE ─────────────────────────
# voz: "El resultado es un modelo base:" 0.1 · "autocompleta texto," 2.38 · "pero no sabe conversar." 3.67 ·
#      "Le preguntas la capital de Francia…" 5.46 · "y te responde" 7.5 · "con más preguntas." 7.99–9.33
replies = ["¿Y la de Italia?", "¿Y la de Alemania?", "¿Y la de Portugal?"]
rep_html = "".join(f'<div class="rp" id="s6-r{i}">{r}</div>' for i, r in enumerate(replies))
write_scene("s6", "06-modelo-base", PETROL, NIGHT, f"""
#s6-chat {{ position: absolute; left: 6cqw; right: 6cqw; top: 39cqh; height: 31cqh; background: {NIGHT}; border-radius: 2.4cqw; padding: 4cqw; }}
#s6-user {{ position: absolute; right: 4cqw; top: 4cqw; white-space: nowrap; padding: 2.2cqw 3.4cqw; background: {PURPLE}; border-radius: 3cqw 3cqw 0.6cqw 3cqw;
  font-family: "Saira"; font-weight: 500; font-size: 4.4cqw; color: {WHITE}; }}
#s6-bot {{ position: absolute; left: 4cqw; top: 9.5cqh; display: flex; flex-direction: column; gap: 1.2cqh; }}
#s6-who {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 3cqw; letter-spacing: 0.14em; text-transform: uppercase; color: {MIST}; }}
#s6 .rp {{ font-family: "JetBrains Mono"; font-size: 4.2cqw; color: {WHITE}; padding: 1.4cqw 3cqw; background: {PETROL}; border-radius: 0.6cqw 3cqw 3cqw 3cqw; }}
#s6-ex {{ position: absolute; right: 6cqw; top: 36cqh; color: {LILAC}; }}
#s6-no {{ position: absolute; right: 12cqw; top: 56cqh; width: 11cqw; height: 11cqw; display: flex; align-items: center; justify-content: center; background: #5e6b6b; border-radius: 1.6cqw; }}
#s6-no svg {{ width: 7cqw; height: 7cqw; }}
""", stepper(0) + header("Resultado de la fase 1", ["Modelo base"], ["Autocompleta texto…", "pero no sabe conversar"]) + f"""
<div id="s6-ex" class="tag">ejemplo</div>
<div id="s6-chat">
  <div id="s6-user">¿Cuál es la capital de Francia?</div>
  <div id="s6-bot"><div id="s6-who">Modelo base</div>{rep_html}</div>
</div>
<div id="s6-no">{CROSS}</div>
{definition("s6-def", "Solo", "continúa el texto más probable", 73)}
""", stepper_js("s6") + header_js("s6", 0.1, 0.6, 2.35) + """
  tl.fromTo("#s6-chat", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.6, ease: "expo.out" }, 4.9);
  tl.fromTo("#s6-ex", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power3.out" }, 5.2);
  // "Le preguntas la capital de Francia" 5.46
  tl.fromTo("#s6-user", { opacity: 0, scale: 0.6, transformOrigin: "100% 100%" }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)" }, 5.5);
  // "y te responde con más preguntas" 7.5 / 7.99
  tl.fromTo("#s6-who", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power3.out" }, 7.4);
  tl.fromTo("#s6 .rp", { opacity: 0, x: 29, y: 40 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out", stagger: 0.4 }, 7.55);
  tl.fromTo("#s6-no", { opacity: 0, scale: 1.8, rotation: 0 }, { opacity: 1, scale: 1, rotation: -8, duration: 0.4, ease: "back.out(1.7)" }, 8.7);""" + def_js("s6-def", 8.9), dur["s6"])

# ───────────────────────── 7 · AJUSTE FINO ─────────────────────────
# voz: "Segundo," 0.1 · "el ajuste fino:" 0.89 · "personas escriben miles de ejemplos de pregunta y respuesta." 2.38–5.54 ·
#      "Así aprende a comportarse como un asistente." 5.9–8.46
examples = [("¿Capital de Francia?", "París."), ("Traduce «hola».", "Hello."), ("¿2 + 2?", "Son 4.")]
ex_html = "".join(
    f'<div class="exc" id="s7-e{i}" style="top:{38.5 + i * 5.8}cqh"><i class="ebg"></i>'
    f'<p><b>P</b>{q}</p><p class="ar">→</p><p><b class="r">R</b>{a}</p></div>' for i, (q, a) in enumerate(examples))
write_scene("s7", "07-ajuste-fino", NIGHT, PETROL, f"""
#s7 .ttl {{ font-size: 12cqw; }}
#s7-person {{ position: absolute; left: 6cqw; top: 40cqh; width: 13cqw; display: flex; flex-direction: column; align-items: center; gap: 0.6cqh; }}
#s7-person .ico {{ width: 13cqw; height: 13cqw; color: {LILAC}; }}
#s7-person span {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 3cqw; letter-spacing: 0.1em; text-transform: uppercase; color: {LILAC}; }}
#s7 .exc {{ position: absolute; left: 22cqw; right: 6cqw; height: 4.8cqh; padding: 0 3.4cqw; display: flex; align-items: center; gap: 2.4cqw; }}
#s7 .exc .ar {{ color: {LILAC}; font-weight: 700; }}
#s7 .exc .ebg {{ position: absolute; inset: 0; background: {PETROL}; border: 0.35cqw solid rgba(185,140,255,0.6); border-radius: 2cqw; }}
#s7 .exc p {{ position: relative; display: flex; gap: 2.4cqw; align-items: baseline; font-family: "Saira"; font-weight: 500; font-size: 4cqw; color: {WHITE}; white-space: nowrap; }}
#s7 .exc b {{ font-family: "JetBrains Mono"; font-weight: 700; font-size: 4cqw; color: {MIST}; }}
#s7 .exc b.r {{ color: {LILAC}; }}
#s7-ex {{ position: absolute; right: 6cqw; top: 35.6cqh; color: {LILAC}; }}
#s7-chat {{ position: absolute; left: 6cqw; right: 6cqw; top: 57cqh; height: 14.5cqh; background: {PETROL}; border-radius: 2.4cqw; }}
#s7-user {{ position: absolute; right: 4cqw; top: 1.6cqh; padding: 1.6cqw 3.4cqw; background: {PURPLE}; border-radius: 3cqw 3cqw 0.6cqw 3cqw;
  font-family: "Saira"; font-weight: 500; font-size: 4.4cqw; color: {WHITE}; }}
#s7-bot {{ position: absolute; left: 4cqw; top: 7.6cqh; display: flex; align-items: center; gap: 2.4cqw; padding: 1.6cqw 3.4cqw; background: {NIGHT}; border-radius: 0.6cqw 3cqw 3cqw 3cqw;
  font-family: "Saira"; font-weight: 500; font-size: 4.4cqw; color: {WHITE}; }}
#s7-bot i {{ width: 6.4cqw; height: 6.4cqw; display: flex; align-items: center; justify-content: center; background: {PURPLE}; border-radius: 1cqw; }}
#s7-bot svg {{ width: 4.4cqw; height: 4.4cqw; }}
""", stepper(1) + header("Fase 2 · Imitar", ["Ajuste fino"], []) + f"""
<div id="s7-ex" class="tag">ejemplo</div>
<div id="s7-person">{icon("account-edit")}<span>Personas</span></div>
{ex_html}
<div id="s7-chat">
  <div id="s7-user">¿Cuál es la capital de Francia?</div>
  <div id="s7-bot"><span>La capital de Francia es París.</span><i>{CHECK}</i></div>
</div>
{definition("s7-def", "Aprende", "a comportarse como un asistente", 74.5)}
""", stepper_js("s7") + """
  tl.fromTo("#s7 .lbl", { opacity: 0, x: 15, y: 40 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }, 0.1);
  tl.fromTo("#s7 .ttl .ln > span", { yPercent: 120 }, { yPercent: 0, duration: 0.4, ease: "expo.out" }, 0.85);
  // "personas escriben miles de ejemplos" 2.38
  tl.fromTo("#s7-person", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)" }, 2.35);
  tl.fromTo("#s7 .exc", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.5, ease: "expo.out", stagger: 0.5 }, 2.9);
  tl.fromTo("#s7-ex", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power3.out" }, 3.4);
  tl.to("#s7-person .ico", { rotation: -10, duration: 0.15, ease: "power3.out", yoyo: true, repeat: 7 }, 2.9);
  // "Así aprende a comportarse como un asistente" 5.9
  tl.fromTo("#s7-chat", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.5, ease: "expo.out" }, 5.8);
  tl.fromTo("#s7-user", { opacity: 0, scale: 0.6, transformOrigin: "100% 100%" }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)" }, 6.0);
  tl.fromTo("#s7-bot", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }, 6.5);
  tl.fromTo("#s7-bot i", { scale: 0 }, { scale: 1, duration: 0.4, ease: "back.out(1.7)" }, 6.9);""" + def_js("s7-def", 7.1), dur["s7"])

# ───────────────────────── 8 · RLHF ─────────────────────────
# voz: "Tercero," 0.1 · "RLHF:" 0.92 · "el modelo da varias respuestas," 2.76 · "personas eligen la mejor," 4.89 ·
#      "y se premia lo que más nos gusta." 6.52–8.35
ans = [("A", 7), ("B", 37), ("C", 67)]
ans_html = "".join(
    f'<div class="an" id="s8-a{l}" style="left:{x}cqw"><i class="abg"></i><em>{l}</em><b style="width:80%"></b><b style="width:60%"></b><b style="width:70%"></b>'
    f'<span class="rk" id="s8-rk{l}">{r}</span></div>' for (l, x), r in zip(ans, ["2º", "1º", "3º"]))
write_scene("s8", "08-rlhf", PETROL, NIGHT, f"""
#s8 .ttl {{ font-size: 15cqw; }}
#s8 .an {{ position: absolute; top: 45cqh; width: 26cqw; height: 15cqh; padding: 3cqw; display: flex; flex-direction: column; gap: 1.2cqh; }}
#s8 .an .abg {{ position: absolute; inset: 0; background: {NIGHT}; border: 0.4cqw solid rgba(255,255,255,0.3); border-radius: 2cqw; }}
#s8 .an em {{ position: relative; font-style: normal; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 6cqw; line-height: 1; color: {WHITE}; }}
#s8 .an b {{ position: relative; display: block; height: 1.2cqh; background: rgba(255,255,255,0.35); border-radius: 0.6cqw; }}
#s8 .rk {{ position: absolute; right: -2cqw; top: -2.4cqh; width: 10cqw; height: 10cqw; display: flex; align-items: center; justify-content: center;
  background: {NIGHT}; border: 0.4cqw solid {LILAC}; border-radius: 50%; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 4.4cqw; color: {WHITE}; }}
#s8-rkB {{ background: {PURPLE}; border-color: {PURPLE}; }}
#s8-thumb {{ position: absolute; left: 43cqw; top: 60.5cqh; width: 14cqw; height: 14cqw; }}
#s8-thumb path {{ fill: {LILAC}; }}
#s8-who {{ position: absolute; left: 6cqw; top: 37.4cqh; display: flex; align-items: center; gap: 2cqw; }}
#s8-who .ico {{ width: 7cqw; height: 7cqw; color: {LILAC}; }}
#s8-who span {{ font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 3.4cqw; letter-spacing: 0.12em; text-transform: uppercase; color: {LILAC}; }}
#s8-rw {{ position: absolute; left: 6cqw; right: 6cqw; top: 69.5cqh; display: flex; align-items: center; gap: 3cqw; }}
#s8-rw .tag {{ width: 30cqw; }}
#s8-track {{ position: relative; flex: 1; height: 3cqh; background: rgba(255,255,255,0.12); border-radius: 0.6cqw; }}
#s8-fill {{ position: absolute; left: 0; top: 0; bottom: 0; width: 100%; background: {PURPLE}; border-radius: 0.6cqw; transform-origin: left; }}
""", stepper(2) + header("Fase 3 · Feedback", ["RLHF"], ["Refuerzo con feedback humano"]) + f"""
<div id="s8-who">{icon("account-group")}<span>Personas ordenan</span></div>
{ans_html}
<svg id="s8-thumb" viewBox="0 0 24 24"><path d="{THUMB}" /></svg>
<div id="s8-rw"><span class="tag">Recompensa</span><div id="s8-track"><i id="s8-fill"></i></div></div>
{definition("s8-def", "Resultado", "respuestas más útiles y seguras", 74.5)}
""", stepper_js("s8") + header_js("s8", 0.1, 0.85, 1.5) + """
  // "el modelo da varias respuestas" 2.76
  tl.fromTo("#s8 .an", { opacity: 0, x: 29, y: 80 }, { opacity: 1, x: 0, y: 0, duration: 0.5, ease: "expo.out", stagger: 0.18 }, 2.8);
  // "personas eligen la mejor" 4.89 → ranking + B se eleva
  tl.fromTo("#s8-who", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }, 4.8);
  tl.fromTo("#s8 .rk", { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)", stagger: 0.15 }, 5.0);
  tl.to("#s8-aB", { y: -30, scale: 1.08, duration: 0.4, ease: "back.out(1.7)" }, 5.5);
  tl.to("#s8-aB .abg", { borderColor: "#9641fa", boxShadow: "12px 12px 0px #000000", duration: 0.2, ease: "power3.out" }, 5.5);
  tl.to(["#s8-aA", "#s8-aC"], { opacity: 0.45, duration: 0.3, ease: "power3.out" }, 5.6);
  tl.fromTo("#s8-thumb", { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.7)" }, 5.8);
  // "y se premia lo que más nos gusta" 6.52
  tl.fromTo("#s8-rw", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }, 6.4);
  tl.fromTo("#s8-fill", { scaleX: 0 }, { scaleX: 0.92, duration: 1.0, ease: "power4.out" }, 6.6);""" + def_js("s8-def", 7.4), dur["s8"])

# ───────────────────────── 9 · RESUMEN ─────────────────────────
# voz: "Leer," 0.1 · "imitar" 0.8 · "y recibir feedback." 1.49 · "Así se entrena un LLM." 2.86–4.9
chain = [("Leer", "preentrenamiento"), ("Imitar", "ajuste fino"), ("Feedback", "RLHF")]
links = "".join(
    f'<div class="lk" id="s9-l{i}" style="top:{22 + i * 12}cqh"><i class="lbg"></i><span class="n">{i + 1}</span><span class="t"><b>{a}</b><em>{b}</em></span></div>'
    + (f'<div class="ar" style="top:{22 + i * 12 + 9.2}cqh">↓</div>' if i < 2 else "")
    for i, (a, b) in enumerate(chain))
write_scene("s9", "09-resumen", NIGHT, PETROL, f"""
#s9 .lbl {{ position: absolute; left: 6cqw; top: 16.5cqh; }}
#s9 .lk {{ position: absolute; left: 12cqw; right: 12cqw; height: 8.6cqh; display: flex; align-items: center; gap: 5cqw; padding-left: 6cqw; }}
#s9 .lk .lbg {{ position: absolute; inset: 0; border: 0.4cqw solid rgba(255,255,255,0.35); border-radius: 1.6cqw; transform: skewX(20deg); }}
#s9 .lk .n {{ position: relative; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 10cqw; color: {LILAC}; }}
#s9 .lk .t {{ position: relative; display: flex; flex-direction: column; }}
#s9 .lk b {{ font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 8cqw; line-height: 1; color: {WHITE}; }}
#s9 .lk em {{ font-style: normal; font-family: "Saira Semi Condensed"; font-weight: 700; font-size: 3.4cqw; letter-spacing: 0.12em; text-transform: uppercase; color: {MIST}; }}
#s9 .ar {{ position: absolute; left: 0; right: 0; height: 2.8cqh; text-align: center; font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 5cqw; line-height: 2.8cqh; color: {LILAC}; }}
#s9-card {{ position: absolute; left: 10cqw; right: 10cqw; top: 61cqh; height: 15cqh; }}
#s9-card-face {{ position: absolute; inset: 0; background: {PURPLE}; border-radius: 2.4cqw; transform: skewX(20deg); box-shadow: 0 0 0 {PETROL}; }}
#s9-card-txt {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center;
  font-family: "Saira Semi Condensed"; font-weight: 800; font-size: 9.5cqw; line-height: 1; color: {WHITE}; text-align: center; }}
""", f"""
<div class="lbl">En resumen</div>
{links}
<div id="s9-card"><div id="s9-card-face"></div><div id="s9-card-txt"><span>Así se entrena</span><span>un LLM.</span></div></div>
""", """
  tl.fromTo("#s9 .lbl", { opacity: 0, x: 15, y: 40 }, { opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }, 0.05);
  tl.fromTo("#s9 .ar", { opacity: 0 }, { opacity: 1, duration: 0.2, ease: "power3.out", stagger: 0.7 }, 0.6);
""" + "".join(
    f'  tl.fromTo("#s9-l{i}", {{ opacity: 0, x: 29, y: 80 }}, {{ opacity: 1, x: 0, y: 0, duration: 0.4, ease: "expo.out" }}, {t});\n'
    f'  tl.to("#s9-l{i} .lbg", {{ backgroundColor: "#002323", borderColor: "#9641fa", duration: 0.25, ease: "power3.out" }}, {t + 0.15:.2f});\n'
    for i, t in enumerate([0.1, 0.8, 1.45])) + """
  // "Así se entrena un LLM" 2.86
  tl.fromTo("#s9-card", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.7)" }, 2.8);
  tl.fromTo("#s9-card-face", { boxShadow: "0px 0px 0px #002323" }, { boxShadow: "16px 16px 0px #002323", duration: 0.2, ease: "power3.out" }, 3.05);
""", dur["s9"])

# ───────────────────────── index.html ─────────────────────────
hosts = "\n".join(
    f'      <div id="h-{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{f}.html" '
    f'data-start="{a}" data-duration="{b - a:.2f}" data-track-index="1" data-width="1080" data-height="1920"></div>'
    for sid, f, a, b, _, _ in SCENES)
cuts = [b for _, _, _, b, _, _ in SCENES]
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
           data-start="{OUTRO_START + 0.6:.2f}" data-duration="{TOTAL - OUTRO_START - 0.6:.2f}" data-track-index="4" data-width="1080" data-height="1920"></div>
      <div id="wipe" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="9" data-layout-allow-overflow></div>
      <audio id="vo" src="audio.mp3" data-start="0" data-duration="{AUDIO}" data-track-index="10" data-volume="1"></audio>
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
