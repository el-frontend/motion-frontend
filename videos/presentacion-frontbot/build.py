#!/usr/bin/env python3
"""Genera el video de presentación de Frontbot (estilo frontbot, 1920x1080, inglés).
Duración de cada escena = clip de voz (assets/vo/NN.mp3) + respiro. Uso: python3 build.py"""
import os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "compositions"), exist_ok=True)

INK, PANEL, RAISED, SIDEBAR, LINE = "#0B0B0C", "#111113", "#18181B", "#0F0F11", "#232326"
TEXT, SOFT, MUTE, PINK, ONPINK = "#ECECEE", "#B4B4BA", "#8B8B92", "#F2A3C9", "#1A0F15"
DRAFT, APPROVED, INFLIGHT, PUBLISHED = "#F5B454", "#5FD08A", "#6AA7FF", "#B58CFF"
OV = 0.4  # solape entre escenas (blur crossfade)

# (archivo, duración lógica, arranque de la voz dentro de la escena)
SCENES = [
    ("01-hook", 6.0, 0.5),
    ("02-intro", 7.0, 0.6),
    ("03-chat", 7.5, 0.5),
    ("04-brand-posts", 7.5, 0.5),
    ("05-final-click", 9.5, 0.4),
    ("06-specialists", 7.0, 0.5),
    ("07-lab", 13.5, 0.4),
    ("08-memory", 8.5, 0.5),
    ("09-limits", 10.5, 0.4),
    ("10-more", 7.0, 0.4),
    ("11-close", 6.0, 1.0),
]
TOTAL = sum(s[1] for s in SCENES)


def vo_len(n):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          os.path.join(HERE, f"assets/vo/{n:02d}.mp3")], capture_output=True, text=True).stdout
    return float(out.strip())


def hl(text):
    """Titular palabra a palabra; *palabra* va en rosa."""
    out = []
    for w in text.split(" "):
        pink = w.startswith("*") and w.endswith("*")
        out.append(f'<span class="w{" pk" if pink else ""}">{w.strip("*")}</span>')
    return " ".join(out)


CURSOR = '''<div class="cur"><div class="ring"></div><svg viewBox="0 0 24 30"><path d="M2 2 L2 24 L8 18.5 L12.5 28 L16.5 26.2 L12 17 L20 17 Z" fill="#ffffff" stroke="#000000" stroke-width="1.6" stroke-linejoin="round"/></svg></div>'''
MASCOT = '<img class="mascot" src="assets/brand/logo/mascot.png" alt="">'


def chrome(title=""):
    return f'<div class="bar"><i></i><i></i><i></i><span class="ttl">{title}</span></div>'


def sidebar(active="Chat", agents=("Frontbot",), brands=("Café Sol",)):
    items = ["Chat", "Calendar", "Tasks", "Ideas", "Skills", "Scheduled"]
    nav = "".join(f'<div class="nav{" on" if i == active else ""}">{i}</div>' for i in items)
    br = "".join(f'<div class="nav sm"><b class="av"></b>{b}</div>' for b in brands)
    ag = "".join(f'<div class="nav sm ag"><b class="av pkav"></b>{a}</div>' for a in agents)
    return f'<div class="side">{nav}<div class="sec">BRANDS</div>{br}<div class="sec">AGENTS</div><div class="agents">{ag}</div></div>'


def common_css(sid):
    return f"""
#root {{ position: absolute; inset: 0; container-type: size; overflow: hidden; }}
#{sid} {{ position: absolute; inset: 0; }}
#{sid} .stage {{ position: absolute; inset: 0; background: {INK}; perspective: 1800px; font-family: "Montserrat"; color: {TEXT}; }}
#{sid} .glow {{ position: absolute; left: 30cqw; top: -20cqh; width: 80cqw; height: 140cqh; background: radial-gradient(closest-side, rgba(242,163,201,0.10), rgba(242,163,201,0)); }}
#{sid} .lbl {{ position: absolute; left: 5cqw; top: 7cqh; font-family: "JetBrains Mono"; font-weight: 700; font-size: 0.95cqw; letter-spacing: 0.14em; color: {MUTE}; display: flex; align-items: center; gap: 0.7cqw; }}
#{sid} .lbl b {{ display: block; width: 0.55cqw; height: 0.55cqw; border-radius: 50%; background: {PINK}; }}
#{sid} .hl {{ position: absolute; left: 5cqw; width: 32cqw; top: 38cqh; font-weight: 900; font-size: 4.2cqw; line-height: 1.02; letter-spacing: -0.025em; color: {TEXT}; }}
#{sid} .hl .w {{ display: inline-block; }}
#{sid} .pk {{ color: {PINK}; }}
#{sid} .sub {{ position: absolute; left: 5cqw; width: 30cqw; font-size: 1.45cqw; line-height: 1.45; color: {SOFT}; }}
#{sid} .win {{ position: absolute; left: 41cqw; top: 13cqh; width: 54cqw; height: 74cqh; background: {PANEL}; border: 1px solid {LINE}; border-radius: 1.1cqw; box-shadow: 0 4cqw 8cqw rgba(0,0,0,0.55); overflow: hidden; }}
#{sid} .bar {{ height: 4.4cqh; display: flex; align-items: center; gap: 0.5cqw; padding-left: 1.1cqw; border-bottom: 1px solid {LINE}; position: relative; }}
#{sid} .bar i {{ display: block; width: 0.65cqw; height: 0.65cqw; border-radius: 50%; background: #2E2E33; }}
#{sid} .bar .ttl {{ position: absolute; left: 0; right: 0; text-align: center; font-family: "JetBrains Mono"; font-size: 0.85cqw; color: {MUTE}; }}
#{sid} .side {{ position: absolute; left: 0; top: 4.4cqh; bottom: 0; width: 11.5cqw; background: {SIDEBAR}; border-right: 1px solid {LINE}; padding: 1.2cqw 0.8cqw; }}
#{sid} .nav {{ font-size: 0.95cqw; color: {SOFT}; padding: 0.45cqw 0.6cqw; border-radius: 0.5cqw; display: flex; align-items: center; gap: 0.5cqw; white-space: nowrap; }}
#{sid} .nav.on {{ background: #1C1C20; color: {TEXT}; font-weight: 700; }}
#{sid} .nav .av {{ display: block; width: 0.9cqw; height: 0.9cqw; border-radius: 50%; background: {DRAFT}; flex: none; }}
#{sid} .nav .pkav {{ background: {PINK}; }}
#{sid} .sec {{ font-family: "JetBrains Mono"; font-weight: 700; font-size: 0.75cqw; letter-spacing: 0.14em; color: {MUTE}; margin: 1.1cqw 0 0.4cqw 0.6cqw; }}
#{sid} .main {{ position: absolute; left: 11.5cqw; right: 0; top: 4.4cqh; bottom: 0; padding: 1.8cqw 2.2cqw; }}
#{sid} .h2 {{ font-weight: 900; font-size: 1.7cqw; letter-spacing: -0.02em; }}
#{sid} .meta {{ font-family: "JetBrains Mono"; font-size: 0.85cqw; color: {MUTE}; }}
#{sid} .card {{ background: {RAISED}; border: 1px solid {LINE}; border-radius: 0.8cqw; padding: 1cqw 1.2cqw; }}
#{sid} .ui {{ font-size: 1cqw; line-height: 1.45; color: {TEXT}; }}
#{sid} .soft {{ color: {SOFT}; }}
#{sid} .chip {{ display: inline-flex; align-items: center; gap: 0.45cqw; padding: 0.3cqw 0.8cqw; border-radius: 999px; font-size: 0.85cqw; font-weight: 700; white-space: nowrap; }}
#{sid} .chip b {{ display: block; width: 0.5cqw; height: 0.5cqw; border-radius: 50%; background: currentColor; }}
#{sid} .c-draft {{ color: {DRAFT}; background: rgba(245,180,84,0.12); }}
#{sid} .c-ok {{ color: {APPROVED}; background: rgba(95,208,138,0.12); }}
#{sid} .c-fly {{ color: {INFLIGHT}; background: rgba(106,167,255,0.12); }}
#{sid} .c-pub {{ color: {PUBLISHED}; background: rgba(181,140,255,0.12); }}
#{sid} .btn {{ position: absolute; display: flex; align-items: center; justify-content: center; border-radius: 0.6cqw; font-size: 1cqw; font-weight: 700; }}
#{sid} .btn.pkb {{ background: {PINK}; color: {ONPINK}; }}
#{sid} .btn.ghost {{ border: 1px solid #2A2A2E; color: {TEXT}; background: {RAISED}; }}
#{sid} .cur {{ position: absolute; left: 0; top: 0; width: 1.6cqw; opacity: 0; }}
#{sid} .cur svg {{ display: block; width: 1.6cqw; }}
#{sid} .ring {{ position: absolute; left: -2cqw; top: -2cqw; width: 4cqw; height: 4cqw; border-radius: 50%; border: 0.25cqw solid {PINK}; opacity: 0; }}
#{sid} .mascot {{ display: block; }}
"""


def helpers(sid, t0):
    return f"""
  const S = "#{sid}", T0 = {t0};
  const tl = gsap.timeline({{ paused: true }});
  const enter = (fromBlur) => tl.fromTo(S + " .stage", {{ opacity: 0, filter: "blur(" + fromBlur + "px)", scale: 1.03 }}, {{ opacity: 1, filter: "blur(0px)", scale: 1, duration: 0.6, ease: "power3.out" }}, 0);
  const exit = (d) => tl.to(S + " .stage", {{ opacity: 0, filter: "blur(10px)", scale: 0.94, duration: 0.5, ease: "power2.in" }}, d - 0.5);
  const words = (sel, t) => tl.fromTo(S + " " + sel + " .w", {{ yPercent: 40, opacity: 0, filter: "blur(8px)" }}, {{ yPercent: 0, opacity: 1, filter: "blur(0px)", duration: 0.6, ease: "power3.out", stagger: 0.05 }}, t);
  const winIn = (sel, t) => tl.fromTo(S + " " + sel, {{ rotationX: 18, y: 86, opacity: 0, transformOrigin: "50% 100%" }}, {{ rotationX: 0, y: 0, opacity: 1, duration: 1.2, ease: "expo.out" }}, t);
  const pop = (sel, t, stagger) => tl.fromTo(S + " " + sel, {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, ease: "back.out(1.7)", stagger: stagger || 0.08 }}, t);
  const rise = (sel, t, stagger) => tl.fromTo(S + " " + sel, {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.6, ease: "power3.out", stagger: stagger || 0.08 }}, t);
  const curAt = (x, y, t) => tl.fromTo(S + " .cur", {{ x: x + 60, y: y + 90, opacity: 0 }}, {{ x: x, y: y, opacity: 1, duration: 0.7, ease: "power3.out" }}, t);
  const curTo = (x, y, t, d) => tl.to(S + " .cur", {{ x: x, y: y, duration: d || 0.7, ease: "power2.inOut" }}, t);
  const click = (t, target) => {{
    tl.to(S + " .cur svg", {{ scale: 0.85, transformOrigin: "0% 0%", duration: 0.1, ease: "power2.in" }}, t);
    tl.to(S + " .cur svg", {{ scale: 1, duration: 0.25, ease: "back.out(1.7)" }}, t + 0.1);
    tl.fromTo(S + " .ring", {{ scale: 0, opacity: 0.85 }}, {{ scale: 1, opacity: 0, duration: 0.55, ease: "power2.out" }}, t);
    if (target) {{
      tl.to(S + " " + target, {{ scale: 0.95, duration: 0.1, ease: "power2.in" }}, t);
      tl.to(S + " " + target, {{ scale: 1, duration: 0.3, ease: "back.out(1.7)" }}, t + 0.1);
    }}
  }};
  const swap = (outSel, inSel, t) => {{
    tl.to(S + " " + outSel, {{ opacity: 0, scale: 0.8, duration: 0.2, ease: "power2.in" }}, t);
    tl.fromTo(S + " " + inSel, {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.7)" }}, t + 0.15);
  }};
  const bob = (sel, t, until) => tl.fromTo(S + " " + sel, {{ y: 0 }}, {{ y: -9, duration: 0.8, ease: "sine.inOut", yoyo: true, repeat: Math.max(1, Math.floor((until - t) / 0.8)) }}, t);
"""


# ---------------------------------------------------------------- escenas
# Cada escena: (css propio, html dentro de .stage, js). Tiempos en js relativos a T0 (inicio lógico).

def s01():
    notes = [
        ("3 posts pending", "Instagram · due today", 50, 14, -6),
        ("What do I post today?", "Note to self", 66, 22, 5),
        ("LinkedIn", "No activity in 2 weeks", 54, 34, -3),
        ("Client feedback", "“Can we change the caption?”", 71, 41, 7),
        ("Content calendar", "Week is empty", 47, 52, 4),
        ("Reminder", "Research competitors", 63, 60, -7),
        ("Brand guide.pdf", "Last opened 3 months ago", 76, 66, -4),
        ("Ideas", "“Carousel about…?”", 52, 73, 6),
        ("Drafts", "12 unfinished captions", 68, 79, -5),
    ]
    html = "".join(
        f'<div class="note" style="left:{x}cqw; top:{y}cqh; --r:{r}deg"><b></b><div><div class="nt">{t}</div><div class="nd">{d}</div></div></div>'
        for t, d, x, y, r in notes)
    css = f"""
#s1 .note {{ position: absolute; width: 21cqw; display: flex; gap: 0.9cqw; align-items: center; padding: 1cqw 1.2cqw; background: {RAISED}; border: 1px solid {LINE}; border-radius: 1cqw; box-shadow: 0 1.5cqw 3cqw rgba(0,0,0,0.5); }}
#s1 .note > b {{ display: block; width: 2.2cqw; height: 2.2cqw; border-radius: 0.6cqw; background: #2A2A2E; flex: none; }}
#s1 .note:nth-child(3n+1) > b {{ background: rgba(242,163,201,0.35); }}
#s1 .nt {{ font-size: 1.05cqw; font-weight: 700; }}
#s1 .nd {{ font-size: 0.95cqw; color: {SOFT}; margin-top: 0.2cqw; }}
#s1 .hl {{ top: 36cqh; width: 36cqw; font-size: 4.6cqw; }}
"""
    body = f'<div class="glow" style="left:40cqw"></div><div class="notes">{html}</div><div class="hl">{hl("Your socials are basically a *second* *job.*")}</div>'
    js = """
  // Primer frame ya con caos: las tres primeras notas están desde t=0.
  tl.set(S + " .note", { rotation: (i) => [-6, 5, -3, 7, 4, -7, -4, 6, -5][i] }, 0);
  tl.fromTo(S + " .note:nth-child(n+4)", { scale: 0.6, opacity: 0, y: 40 }, { scale: 1, opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.7)", stagger: 0.35 }, 0.2);
  // tiemblan cuando ya están todas
  tl.to(S + " .note", { x: (i) => [4, -5, 3, -4, 5, -3, 4, -5, 3][i], duration: 0.08, ease: "none", yoyo: true, repeat: 7, stagger: 0.02 }, T0 + 2.6);
  words(".hl", T0 + 0.6);
  tl.to(S + " .hl .pk", { scale: 1.08, duration: 0.15, ease: "power2.out" }, T0 + 2.9);
  tl.to(S + " .hl .pk", { scale: 1, duration: 0.4, ease: "back.out(1.7)" }, T0 + 2.9 + 0.15);
  // se comprimen hacia el centro
  tl.to(S + " .note", { x: (i) => DX[i], y: (i) => DY[i], scale: 0.2, opacity: 0, rotation: 0, duration: 0.7, ease: "power2.in", stagger: 0.03 }, T0 + 4.6);
"""
    # destino común (centro de la mitad derecha) en px, desde la posición de cada nota
    dx = [round(1250 - (x * 19.2 + 200)) for _, _, x, _, _ in notes]
    dy = [round(500 - (y * 10.8 + 40)) for _, _, _, y, _ in notes]
    js = f"\n  const DX = {dx}, DY = {dy};" + js
    return css, body, js


def s02():
    css = f"""
#s2 .ghostwin {{ left: 23cqw; top: 30cqh; width: 54cqw; height: 66cqh; opacity: 0.25; }}
#s2 .mascot {{ position: absolute; left: 41.5cqw; top: 12cqh; width: 17cqw; }}
#s2 .word {{ position: absolute; left: 0; right: 0; top: 52cqh; text-align: center; font-weight: 900; font-size: 7.2cqw; letter-spacing: -0.035em; line-height: 1; }}
#s2 .word .w {{ display: inline-block; }}
#s2 .tag {{ position: absolute; left: 0; right: 0; top: 66cqh; text-align: center; font-size: 1.8cqw; color: {SOFT}; }}
#s2 .tag .w {{ display: inline-block; }}
"""
    body = f'''<div class="glow" style="left:10cqw"></div>
<div class="win ghostwin"><img src="assets/shots/chat-empty.png" alt="" style="position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; object-position:0 0"></div>
{MASCOT}
<div class="word"><span class="w">Frontbot</span></div>
<div class="tag">{hl("Your team of *AI* *agents,* on your Mac")}</div>'''
    js = """
  enter(12);
  winIn(".ghostwin", T0 + 0.1);
  tl.fromTo(S + " .mascot", { y: -560, scale: 0.8 }, { y: 0, scale: 1, duration: 0.9, ease: "back.out(1.7)" }, T0 + 0.3);
  tl.fromTo(S + " .mascot", { scaleY: 1 }, { scaleY: 0.9, transformOrigin: "50% 100%", duration: 0.1, ease: "power2.out", yoyo: true, repeat: 1 }, T0 + 1.0);
  bob(".mascot", T0 + 1.3, T0 + 6.4);
  words(".word", T0 + 1.2);
  words(".tag", T0 + 2.6);
  // zoom-through hacia el chat
  tl.to(S + " .stage", { scale: 1.5, opacity: 0, filter: "blur(10px)", duration: 0.55, ease: "power2.in" }, T0 + 6.45);
"""
    return css, body, js


# ---- capturas reales (assets/shots/*.png, 3024x1898). La cámara (.cam) se escala dentro de .shot.
SHOT_CSS = f"""
#SID .shot {{ position: absolute; left: 36cqw; top: 13cqh; width: 1152px; height: 723px; border-radius: 1.1cqw; overflow: hidden; background: {INK}; border: 1px solid {LINE}; box-shadow: 0 4cqw 8cqw rgba(0,0,0,0.55); }}
#SID .cam {{ position: absolute; left: 0; top: 0; width: 3024px; height: 1898px; }}
#SID .cam img {{ position: absolute; left: 0; top: 0; width: 3024px; height: 1898px; }}
#SID .mk {{ position: absolute; }}
#SID .hi {{ position: absolute; border: 5px solid {PINK}; border-radius: 22px; opacity: 0; }}
#SID .hl {{ top: 34cqh; width: 29cqw; }}
#SID .sub {{ width: 28cqw; }}
"""

CAM_JS = """
  const BOX = { x: 691, y: 140, w: 1152 };
  const FULL = [0, 0, 3024];
  const k = (r) => BOX.w / r[2];
  const camSet = (r, t) => tl.set(S + " .cam", { scale: k(r), x: -r[0] * k(r), y: -r[1] * k(r), transformOrigin: "0% 0%" }, t);
  const camTo = (r, t, d) => tl.to(S + " .cam", { scale: k(r), x: -r[0] * k(r), y: -r[1] * k(r), duration: d || 1.0, ease: "power2.inOut" }, t);
  const P = (r, px, py) => [BOX.x + (px - r[0]) * k(r), BOX.y + (py - r[1]) * k(r)];
  const show = (sel, t, d) => tl.fromTo(S + " " + sel, { opacity: 0 }, { opacity: 1, duration: d || 0.25, ease: "power1.out" }, t);
  const ping = (sel, t) => { tl.fromTo(S + " " + sel, { opacity: 0, scale: 1.04 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.7)" }, t); };
  const unmask = (sel, t, d) => tl.to(S + " " + sel, { opacity: 0, duration: d || 0.3, ease: "power1.out" }, t);
"""


def shot_scene(sid, label, headline, sub, sub_top, cam_html, extra_html="", cursor=True):
    css = SHOT_CSS.replace("SID", sid)
    sub_html = f'<div class="sub" style="top:{sub_top}cqh">{sub}</div>' if sub else ""
    body = (f'<div class="glow"></div>\n<div class="lbl"><b></b>{label}</div>\n<div class="hl">{hl(headline)}</div>\n'
            f'{sub_html}\n<div class="shot"><div class="cam">{cam_html}</div></div>\n{extra_html}{CURSOR if cursor else ""}')
    return css, body


def img(name, cls=""):
    return f'<img class="im {cls}" src="assets/shots/{name}.png" alt="">'


def box(cls, x, y, w, h, bg=None):
    style = f"left:{x}px; top:{y}px; width:{w}px; height:{h}px;" + (f" background:{bg};" if bg else "")
    return f'<div class="{cls}" style="{style}"></div>'


def s03():
    typ = (f'<div class="mk typ" style="left:1080px; top:1664px; width:1100px; height:62px; background:{PANEL}; '
           f'font-family: Inter; font-size: 30px; line-height: 62px; color: {TEXT}; padding-left: 12px;">'
           '<span class="typed" style="display:inline-block; white-space:nowrap;">Draft 3 posts for Café Sol this week</span></div>')
    cam = (img("chat") + box("mk m-ub", 2075, 245, 530, 130, INK) + box("mk m-t1", 1045, 390, 900, 60, INK)
           + box("mk m-t2", 1045, 448, 900, 62, INK) + box("mk m-rp", 1045, 522, 1320, 320, INK) + typ)
    css, body = shot_scene("s3", "01 · CHAT", "Ask it like a *teammate.*", "Posts, research, reminders. It gets to work.", 54, cam)
    js = CAM_JS + """
  enter(12);
  words(".hl", T0 + 0.3);
  rise(".sub", T0 + 0.9);
  winIn(".shot", T0 + 0.1);
  camSet(FULL, 0);
  tl.fromTo(S + " .typed", { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 1.1, ease: "steps(18)" }, T0 + 0.7);
  unmask(".typ", T0 + 2.0, 0.15);
  const CONV = [900, 200, 1820];
  camTo(CONV, T0 + 2.0, 0.9);
  unmask(".m-ub", T0 + 2.1, 0.25);
  unmask(".m-t1", T0 + 3.3);
  unmask(".m-t2", T0 + 3.75);
  tl.to(S + " .m-rp", { scaleY: 0, transformOrigin: "50% 100%", duration: 1.1, ease: "steps(6)" }, T0 + 4.3);
  exit(T0 + 7.5);
"""
    return css, body, js


def s04():
    cols = [(636, "#0B0B0C"), (980, "#0B0B0C"), (1323, "#0F0F12"), (1666, "#0B0B0C"), (2011, "#0B0B0C")]
    masks = "".join(box(f"mk mc mc{i}", x - 4, 286, 312, 182, c) for i, (x, c) in enumerate(cols))
    cam = img("brand", "i-brand") + f'<div class="cal" style="position:absolute; inset:0; opacity:0">{img("calendar")}{masks}</div>'
    css, body = shot_scene("s4", "02 · BRANDS &amp; POSTS", "Posts for *Instagram* *and* *LinkedIn*",
                           "It learns each brand’s voice, then fills your calendar with drafts.", 58, cam, cursor=False)
    js = CAM_JS + """
  enter(12);
  words(".hl", T0 + 0.3);
  rise(".sub", T0 + 1.0);
  winIn(".shot", T0 + 0.1);
  const GUIDE = [620, 160, 1700];
  camSet(GUIDE, 0);
  // la guía de marca → el calendario de la semana
  show(".cal", T0 + 2.3, 0.35);
  const WEEK = [560, 110, 1900];
  camTo(WEEK, T0 + 2.3, 0.8);
  tl.to(S + " .mc", { opacity: 0, duration: 0.35, ease: "power1.out", stagger: 0.32 }, T0 + 2.9);
  // zoom-through hacia los posts
  tl.to(S + " .stage", { scale: 1.6, transformOrigin: "62% 30%", opacity: 0, filter: "blur(10px)", duration: 0.5, ease: "power2.in" }, T0 + 7.0);
"""
    return css, body, js


def s05():
    cam = img("editor-draft") + img("editor-approved", "i-ok")
    css, body = shot_scene("s5", "03 · YOU APPROVE", "The final click *is* *yours.*",
                           "Approve it, and Frontbot opens the network with everything ready. You publish.", 62, cam)
    js = CAM_JS + """
  enter(12);
  words(".hl", T0 + 0.3);
  rise(".sub", T0 + 1.0);
  winIn(".shot", T0 + 0.1);
  camSet(FULL, 0);
  tl.set(S + " .i-ok", { opacity: 0 }, 0);
  const save = P(FULL, 2843, 1833);
  curAt(save[0] - 40, save[1] - 120, T0 + 0.5);
  curTo(save[0], save[1], T0 + 1.0, 0.45);
  click(T0 + 1.45);
  show(".i-ok", T0 + 1.6, 0.2);
  const PANEL_R = [1800, 380, 1224];
  camTo(PANEL_R, T0 + 2.1, 1.0);
  const open = P(PANEL_R, 2153, 1092);
  curTo(open[0] + 10, open[1] + 6, T0 + 3.4, 1.2);
  click(T0 + 5.4);
  tl.to(S + " .hl .pk", { scale: 1.08, duration: 0.15, ease: "power2.out" }, T0 + 5.5);
  tl.to(S + " .hl .pk", { scale: 1, duration: 0.4, ease: "back.out(1.7)" }, T0 + 5.65);
  tl.to(S + " .cur", { opacity: 0, duration: 0.3 }, T0 + 7.6);
  exit(T0 + 9.5);
"""
    return css, body, js


def s06():
    cam = (img("agent") + img("agent-skills", "i-sk") + box("hi h-ag", 30, 790, 580, 290)
           + box("hi h-sk", 680, 770, 1650, 380))
    css, body = shot_scene("s6", "04 · AGENTS", "*Specialists* with their own skills",
                           "Each agent has its own instructions, model and skills.", 58, cam, cursor=False)
    js = CAM_JS + """
  enter(12);
  words(".hl", T0 + 0.3);
  rise(".sub", T0 + 1.0);
  winIn(".shot", T0 + 0.1);
  camSet(FULL, 0);
  tl.set(S + " .i-sk", { opacity: 0 }, 0);
  ping(".h-ag", T0 + 1.0);
  tl.to(S + " .h-ag", { opacity: 0, duration: 0.3 }, T0 + 2.2);
  camTo([620, 100, 1760], T0 + 1.9, 1.0);
  show(".i-sk", T0 + 3.3, 0.3);
  camTo([620, 520, 1760], T0 + 3.3, 0.9);
  ping(".h-sk", T0 + 4.2);
  exit(T0 + 7.0);
"""
    return css, body, js


def s07():
    cam = (img("lab") + img("lab-review", "i-rv") + img("lab-approved", "i-ap")
           + box("hi h-top", 680, 900, 1650, 340) + box("hi h-gr", 672, 612, 1650, 260))
    css, body = shot_scene("s7", "05 · LAB", "Agents that *learn.*",
                           "They study on their own, with evidence. New skills only with your approval.", 54, cam)
    js = CAM_JS + """
  enter(12);
  words(".hl", T0 + 0.25);
  rise(".sub", T0 + 1.2);
  winIn(".shot", T0 + 0.1);
  camSet(FULL, 0);
  tl.set(S + " .i-rv, " + S + " .i-ap", { opacity: 0 }, 0);
  const TOPIC = [600, 560, 1600];
  camTo(TOPIC, T0 + 1.3, 1.1);
  ping(".h-top", T0 + 2.6);
  tl.to(S + " .h-top", { opacity: 0, duration: 0.3 }, T0 + 6.4);
  const GRAD = [600, 330, 1800];
  camTo(GRAD, T0 + 6.4, 1.0);
  ping(".h-gr", T0 + 7.6);
  tl.to(S + " .h-gr", { opacity: 0, duration: 0.25 }, T0 + 8.9);
  const rv = P(GRAD, 853, 807), ap = P(GRAD, 2023, 1258);
  curAt(rv[0] + 30, rv[1] + 60, T0 + 8.0);
  curTo(rv[0], rv[1], T0 + 8.5, 0.4);
  click(T0 + 8.95);
  show(".i-rv", T0 + 9.1, 0.2);
  curTo(ap[0], ap[1], T0 + 9.4, 0.7);
  click(T0 + 10.25);
  show(".i-ap", T0 + 10.4, 0.25);
  tl.to(S + " .cur", { opacity: 0, duration: 0.3 }, T0 + 11.6);
  exit(T0 + 13.5);
"""
    return css, body, js


def s08():
    rows = "".join(box(f"mk mr mr{i}", 690, round(1527 + 75.6 * i), 1620, 72, PANEL) for i in range(4))
    cam = img("agent-skills") + rows + img("agent-memory-after", "i-af").replace('class="im i-af"', 'class="im i-af" style="top:-76px"')
    css, body = shot_scene("s8", "06 · MEMORY", "Memory, *in* *the* *open.*",
                           "It remembers what it learns about you. Review it and delete anything.", 54, cam)
    js = CAM_JS + """
  enter(12);
  words(".hl", T0 + 0.3);
  rise(".sub", T0 + 1.0);
  winIn(".shot", T0 + 0.1);
  const MEM = [620, 831, 1700];
  camSet(MEM, 0);
  tl.set(S + " .i-af", { opacity: 0 }, 0);
  tl.to(S + " .mr", { opacity: 0, duration: 0.35, ease: "power1.out", stagger: 0.45 }, T0 + 0.9);
  const x = P(MEM, 2262, 1787);
  curAt(x[0] - 30, x[1] + 70, T0 + 3.6);
  curTo(x[0], x[1], T0 + 4.4, 0.7);
  click(T0 + 5.6);
  show(".i-af", T0 + 5.75, 0.25);
  tl.to(S + " .cur", { opacity: 0, duration: 0.3 }, T0 + 7.2);
  exit(T0 + 8.5);
"""
    return css, body, js


def s09():
    cam = (img("agent") + box("hi h-fo", 680, 1135, 1600, 115) + box("hi h-si", 680, 1465, 1600, 165)
           + box("hi h-wr", 680, 1045, 1600, 70))
    css, body = shot_scene("s9", "07 · SAFETY", "*You* *set* *the* *limits.*",
                           "Only the folders you choose. Only the sites you allow. It asks before writing any file.", 54, cam, cursor=False)
    js = CAM_JS + """
  enter(12);
  words(".hl", T0 + 0.3);
  rise(".sub", T0 + 1.2);
  winIn(".shot", T0 + 0.1);
  camSet(FULL, 0);
  const LIM = [620, 831, 1700];
  camTo(LIM, T0 + 1.0, 1.1);
  ping(".h-fo", T0 + 2.4);
  tl.to(S + " .h-fo", { opacity: 0, duration: 0.3 }, T0 + 4.2);
  ping(".h-si", T0 + 4.4);
  tl.to(S + " .h-si", { opacity: 0, duration: 0.3 }, T0 + 6.2);
  ping(".h-wr", T0 + 6.4);
  exit(T0 + 10.5);
"""
    return css, body, js


def s10():
    css = f"""
#s10 .strip {{ position: absolute; left: 0; top: 13cqh; width: 300cqw; height: 723px; }}
#s10 .pane {{ position: absolute; top: 0; width: 1152px; height: 723px; border-radius: 1.1cqw; overflow: hidden; background: {INK}; border: 1px solid {LINE}; box-shadow: 0 4cqw 8cqw rgba(0,0,0,0.55); }}
#s10 .pane img {{ position: absolute; left: 0; top: 0; width: 1152px; height: 723px; }}
#s10 .q1 {{ left: 20cqw; }}
#s10 .q2 {{ left: 120cqw; }}
#s10 .q3 {{ left: 220cqw; }}
#s10 .q3 img {{ left: 266px; top: 40px; width: 620px; height: 477px; }}
#s10 .keys {{ position: absolute; left: 0; right: 0; bottom: 70px; display: flex; justify-content: center; gap: 12px; }}
#s10 .key {{ min-width: 64px; height: 64px; padding: 0 16px; border-radius: 12px; border: 1px solid #2A2A2E; background: {RAISED}; display: flex; align-items: center; justify-content: center; font-size: 26px; font-weight: 700; }}
#s10 .caps {{ position: absolute; left: 0; right: 0; top: 84cqh; text-align: center; font-family: "JetBrains Mono"; font-weight: 700; font-size: 1.15cqw; letter-spacing: 0.14em; color: {MUTE}; }}
#s10 .caps .w {{ display: inline-block; margin: 0 1cqw; }}
"""
    keys = "".join(f'<div class="key">{k}</div>' for k in ("⌥", "⌘", "Space"))
    body = ('<div class="glow" style="left:10cqw"></div>\n<div class="strip">'
            '<div class="pane q1"><img src="assets/shots/ideas.png" alt=""></div>'
            '<div class="pane q2"><img src="assets/shots/scheduled.png" alt=""></div>'
            f'<div class="pane q3"><img src="assets/shots/notch.png" alt=""><div class="keys">{keys}</div></div>'
            '</div>\n<div class="caps"><span class="w c1">IDEAS</span><span class="w c2">SCHEDULED TASKS</span>'
            '<span class="w c3">⌥⌘ SPACE · NOTCH</span></div>')
    js = """
  enter(12);
  winIn(".q1", T0 + 0.05);
  tl.to(S + " .strip", { x: -1920, duration: 0.55, ease: "power4.inOut" }, T0 + 2.2);
  tl.to(S + " .strip", { x: -3840, duration: 0.55, ease: "power4.inOut" }, T0 + 4.0);
  tl.fromTo(S + " .strip", { filter: "blur(0px)" }, { filter: "blur(14px)", duration: 0.27, ease: "power2.in", yoyo: true, repeat: 1 }, T0 + 2.2);
  tl.fromTo(S + " .strip", { filter: "blur(0px)" }, { filter: "blur(14px)", duration: 0.27, ease: "power2.in", yoyo: true, repeat: 1, immediateRender: false }, T0 + 4.0);
  tl.fromTo(S + " .q3 img", { scaleY: 0.2, opacity: 0, transformOrigin: "50% 0%" }, { scaleY: 1, opacity: 1, duration: 0.5, ease: "back.out(1.7)" }, T0 + 4.7);
  pop(".key", T0 + 4.6, 0.08);
  tl.set(S + " .caps .w", { opacity: 0.35 }, 0);
  rise(".caps", T0 + 0.4);
  tl.to(S + " .c1", { color: "#F2A3C9", opacity: 1, duration: 0.2 }, T0 + 0.5);
  tl.to(S + " .c1", { color: "#8B8B92", opacity: 0.35, duration: 0.2 }, T0 + 2.3);
  tl.to(S + " .c2", { color: "#F2A3C9", opacity: 1, duration: 0.2 }, T0 + 2.4);
  tl.to(S + " .c2", { color: "#8B8B92", opacity: 0.35, duration: 0.2 }, T0 + 4.1);
  tl.to(S + " .c3", { color: "#F2A3C9", opacity: 1, duration: 0.2 }, T0 + 4.2);
  exit(T0 + 7.0);
"""
    return css, body, js


def s11():
    css = f"""
#s11 .glow {{ left: 10cqw; top: -30cqh; }}
#s11 .mascot {{ position: absolute; left: 42cqw; top: 14cqh; width: 16cqw; }}
#s11 .word {{ position: absolute; left: 0; right: 0; top: 54cqh; text-align: center; font-weight: 900; font-size: 7.2cqw; letter-spacing: -0.035em; line-height: 1; }}
#s11 .word .w, #s11 .tag .w {{ display: inline-block; }}
#s11 .tag {{ position: absolute; left: 0; right: 0; top: 68cqh; text-align: center; font-size: 1.9cqw; color: {SOFT}; }}
"""
    body = f'''<div class="glow"></div>{MASCOT}
<div class="word"><span class="w">Frontbot</span></div>
<div class="tag">{hl("A team of agents that *learns* *with* *you,* on your Mac.")}</div>'''
    js = """
  enter(12);
  tl.fromTo(S + " .mascot", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.6, ease: "back.out(1.7)" }, T0 + 0.1);
  bob(".mascot", T0 + 0.7, T0 + 5.9);
  tl.fromTo(S + " .glow", { opacity: 0.6, scale: 0.95 }, { opacity: 1, scale: 1.05, duration: 1.6, ease: "sine.inOut", yoyo: true, repeat: 3 }, T0 + 0.2);
  words(".word", T0 + 0.95);
  words(".tag", T0 + 1.9);
"""
    return css, body, js


BUILDERS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11]


def scene_file(i, name, dur, builder):
    sid = f"s{i + 1}"
    t0 = 0.0 if i == 0 else OV
    host_dur = dur + (0 if i == 0 else OV)
    css, body, js = builder()
    return f"""<!doctype html>
<html lang="en">
  <head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>{common_css(sid)}{css}</style>
      <div id="root" data-composition-id="{sid}" data-duration="{host_dur:.2f}">
        <div id="{sid}"><div class="stage">{body}</div></div>
      </div>
      <script>{helpers(sid, t0)}{js}
  window.__timelines["{sid}"] = tl;
      </script>
    </template>
  </body>
</html>
"""


hosts, audios, start = [], [], 0.0
for i, (name, dur, lead) in enumerate(SCENES):
    with open(os.path.join(HERE, "compositions", f"{name}.html"), "w") as f:
        f.write(scene_file(i, name, dur, BUILDERS[i]))
    hstart = start - (0 if i == 0 else OV)
    hdur = dur + (0 if i == 0 else OV)
    hosts.append(f'      <div id="h-s{i + 1}" class="clip" data-composition-id="s{i + 1}" data-composition-src="compositions/{name}.html" '
                 f'data-start="{hstart:.2f}" data-duration="{hdur:.2f}" data-track-index="{1 + i % 2}" data-width="1920" data-height="1080"></div>')
    vlen = vo_len(i + 1)
    assert lead + vlen <= dur + 0.01, f"escena {i + 1}: la voz ({vlen:.2f}s) no cabe"
    audios.append(f'      <audio id="vo-{i + 1:02d}" src="assets/vo/{i + 1:02d}.mp3" data-start="{start + lead:.2f}" '
                  f'data-duration="{vlen:.2f}" data-track-index="10" data-volume="1"></audio>')
    start += dur

index = f"""<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: {INK}; }}
      #root {{ width: 100%; height: 100%; position: relative; background: {INK}; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.2f}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}
{chr(10).join(audios)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
with open(os.path.join(HERE, "index.html"), "w") as f:
    f.write(index)
print(f"✓ {len(SCENES)} escenas, {TOTAL:.1f}s")
