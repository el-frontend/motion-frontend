#!/usr/bin/env python3
"""Tres muestras comparables: mismo guion, voz, duración y noticias verificadas."""
from pathlib import Path
import html
import json
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT/'videos/noticias-ia-2026-11-16'
DURATION, SPLIT = 12.4, 7.323
OPTIONS = [
    ('noticias-liquid-glass', '01', 'Liquid Glass', 'glass'),
    ('noticias-elfrontend-web', '02', 'ElFrontend.com', 'web'),
    ('noticias-modern-editorial', '03', 'Moderno editorial', 'modern'),
]
NARRATION = 'Alibaba lanza Qwen cuatro Max por API: entiende imágenes y admite un millón de tokens de contexto. Los modelos pequeños con pesos abiertos siguen pendientes.'
CAPTIONS = [dict(text=c['text'], start=round(c['start']-4.2,3), end=round(c['end']-4.2,3)) for c in json.loads((PILOT/'captions.json').read_text()) if 4.2 <= c['start'] < 16.6]

FONT_CSS = '''
@font-face{font-family:"Archivo Black";font-weight:400;src:url("assets/brand/fonts/ArchivoBlack-400.woff2") format("woff2")}
@font-face{font-family:Geist;font-weight:100 900;src:url("assets/brand/fonts/Geist-variable.woff2") format("woff2")}
@font-face{font-family:"Geist Mono";font-weight:100 900;src:url("assets/brand/fonts/GeistMono-variable.woff2") format("woff2")}
@font-face{font-family:"Bricolage Grotesque";font-weight:800;src:url("assets/brand/fonts/Bricolage-800.woff2") format("woff2")}
@font-face{font-family:"Bricolage Grotesque";font-weight:500;src:url("assets/brand/fonts/Bricolage-500.woff2") format("woff2")}
'''
CSS = '''
*{margin:0;padding:0;box-sizing:border-box}
html,body{overflow:hidden}
#root{position:relative;width:100%;height:100%;overflow:hidden;container-type:size;font-family:Geist,sans-serif}
.clip{position:absolute;inset:0}
.sample-scene{position:absolute;inset:0;overflow:hidden}
.header{position:absolute;left:72px;right:72px;top:286px;height:106px;z-index:10}
.series{font-family:"Geist Mono",monospace;font-size:29px;letter-spacing:2px;font-weight:500}
.date{position:absolute;right:0;top:3px;font-family:"Geist Mono",monospace;font-size:27px}
.option{position:absolute;left:0;top:73px;font-family:"Geist Mono",monospace;font-size:26px;letter-spacing:1px;text-transform:uppercase}
.source{position:absolute;left:84px;right:84px;top:1298px;font-size:27px;line-height:1.2;z-index:10}
.caption{position:absolute;left:84px;right:84px;top:1400px;min-height:130px;display:flex;align-items:center;opacity:0;z-index:20}
.caption p{font-size:44px;line-height:1.23;font-weight:500;max-width:912px}
.read-line{position:absolute;left:84px;right:84px;top:1360px;height:3px;opacity:.45;z-index:15}
.read-line>div{height:3px;transform-origin:left}
.line{display:block;overflow:hidden;padding-bottom:.13em;margin-bottom:-.13em}
.line>span{display:block}
.glass{color:#102237;background:#E9EFF7}
.glass .series,.glass .option{color:#2454A0}
.glass .source{color:#46556B}
.glass .read-line{background:#BCCBDD}.glass .read-line>div{background:#2454A0}
.orb{position:absolute;border-radius:50%;filter:blur(50px);opacity:.9}
.orb-one{width:970px;height:970px;left:390px;top:260px;background:#A5C4FF}
.orb-two{width:740px;height:740px;left:-320px;top:800px;background:#B9E8D1}
.orb-three{width:650px;height:650px;left:390px;top:1290px;background:#C8BAF4}
.glass-ring{position:absolute;width:780px;height:780px;border:35px solid rgba(255,255,255,.40);border-radius:50%;left:590px;top:570px;box-shadow:inset 3px 5px 14px rgba(255,255,255,.8)}
.glass-panel{position:absolute;left:72px;right:72px;top:460px;height:804px;border-radius:72px;background:rgba(255,255,255,.63);border:2px solid rgba(255,255,255,.94);box-shadow:0 38px 90px rgba(39,68,117,.13),inset 0 3px 2px rgba(255,255,255,.96),inset 0 -2px 3px rgba(255,255,255,.66);backdrop-filter:blur(32px) saturate(140%);overflow:hidden}
.glass-reflect{position:absolute;left:-180px;top:-400px;width:900px;height:900px;background:radial-gradient(ellipse,rgba(255,255,255,.9),rgba(255,255,255,0) 64%);opacity:.65;pointer-events:none}
.glass-panel h1{position:absolute;left:62px;right:62px;top:68px;font-size:100px;font-weight:700;line-height:1.05;letter-spacing:-5px}
.glass-stat{position:absolute;left:58px;top:332px;font-size:278px;line-height:.9;letter-spacing:-18px;font-weight:700;color:#2454A0}
.glass-stat-label{position:absolute;left:64px;top:602px;font-size:41px;letter-spacing:-1px;font-weight:500}
.glass-pill{position:absolute;left:62px;bottom:48px;padding:16px 26px;border-radius:99px;border:2px solid rgba(36,84,160,.2);background:rgba(255,255,255,.74);font-size:29px;color:#2454A0}
.glass-small{position:absolute;left:64px;top:263px;font-size:42px;font-weight:500;color:#46556B}
.glass-open{position:absolute;left:62px;right:62px;top:355px;font-size:110px;line-height:1.02;letter-spacing:-4px;font-weight:700;color:#2454A0}
.web{color:#121316;background:#F3F3EF}
.web .series{font-family:"Bricolage Grotesque",sans-serif;font-size:59px;letter-spacing:-3px;font-weight:800;line-height:1}
.web .series:after{content:"";display:inline-block;width:17px;height:17px;margin-left:5px;border-radius:4px;background:#FF6A3D}
.web .date{top:14px;font-size:25px;color:#575C66}
.web .option,.web .source{color:#575C66}
.web .read-line{background:#DCDCD4}.web .read-line>div{background:#A8350E}
.web-title-card{position:absolute;left:72px;right:72px;top:460px;height:358px;border:2px solid #DCDCD4;border-radius:48px;background:#FFFFFF;padding:48px 52px}
.web-title-card h1{font-family:"Bricolage Grotesque",sans-serif;font-size:97px;font-weight:800;line-height:1.04;letter-spacing:-4px}
.web-topic{position:absolute;right:52px;bottom:34px;font-family:"Geist Mono",monospace;font-size:25px;color:#A8350E;letter-spacing:1px}
.web-stat-card{position:absolute;left:72px;top:842px;width:554px;height:416px;border-radius:48px;background:#FF6A3D;padding:45px 48px;color:#140803}
.web-stat{font-family:"Bricolage Grotesque",sans-serif;font-size:225px;line-height:.95;letter-spacing:-10px;font-weight:800}
.web-stat-label{margin-top:23px;font-size:35px;line-height:1.2;font-weight:500}
.web-vision-card{position:absolute;left:650px;right:72px;top:842px;height:416px;border:2px solid #DCDCD4;border-radius:48px;background:#FFFFFF;padding:44px 36px}
.web-eye{width:104px;height:76px;margin-bottom:50px;color:#A8350E}
.web-vision-card p{font-family:"Bricolage Grotesque",sans-serif;font-size:58px;font-weight:800;line-height:1.03;letter-spacing:-2px}
.web-open-card{position:absolute;left:72px;right:72px;top:842px;height:416px;border:2px solid #DCDCD4;border-radius:48px;background:#FFFFFF;padding:45px 52px}
.web-small{font-size:39px;color:#575C66;margin-bottom:24px}
.web-open{font-family:"Bricolage Grotesque",sans-serif;font-size:91px;letter-spacing:-4px;line-height:1;font-weight:800;color:#A8350E}
.web-soon{position:absolute;left:52px;bottom:38px;padding:15px 24px;border-radius:99px;background:#FF6A3D;color:#140803;font-size:30px;font-weight:500}
.modern{color:#F2F5EC;background:#111411}
.modern .series{letter-spacing:5px;font-size:30px;color:#D6FF62}
.modern .option{color:#C2CCB8;font-size:25px;letter-spacing:2px}
.modern .source{color:#C2CCB8}
.modern .read-line{background:#333B2F}.modern .read-line>div{background:#D6FF62}
.modern-band{position:absolute;left:0;right:0;top:454px;height:340px;background:#D6FF62;transform-origin:left}
.modern-title{position:absolute;left:72px;right:72px;top:491px;font-family:"Archivo Black",sans-serif;font-weight:400;font-size:133px;line-height:1.01;letter-spacing:-7px;color:#111411}
.modern-title .small-line{font-size:108px;letter-spacing:-5px}
.modern-stat{position:absolute;left:72px;top:867px;font-family:"Archivo Black",sans-serif;font-size:290px;line-height:.93;font-weight:400;letter-spacing:-18px}
.modern-stat-label{position:absolute;left:84px;top:1178px;font-family:"Geist Mono",monospace;font-size:28px;letter-spacing:1px;color:#D6FF62}
.modern-orbit{position:absolute;left:720px;top:850px;width:570px;height:570px;color:#D6FF62;opacity:.58}
.modern-note{position:absolute;left:84px;top:858px;font-family:"Geist Mono",monospace;font-size:27px;color:#D6FF62;letter-spacing:1px}
.modern-open{position:absolute;left:72px;right:72px;top:928px;font-family:"Archivo Black",sans-serif;font-size:105px;line-height:1.05;letter-spacing:-5px;font-weight:400}
.modern-soon{position:absolute;left:84px;top:1194px;font-family:"Geist Mono",monospace;font-size:30px;letter-spacing:3px;color:#D6FF62}
'''

def background(theme):
    if theme == 'glass':
        return '<div class="orb orb-one" data-layout-ignore></div><div class="orb orb-two" data-layout-ignore></div><div class="orb orb-three" data-layout-ignore></div><div class="glass-ring" data-layout-ignore></div>'
    if theme == 'modern':
        return '<svg class="modern-orbit" viewBox="0 0 600 600" data-layout-ignore><circle cx="300" cy="300" r="240" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="300" cy="300" r="204" fill="none" stroke="currentColor" stroke-width="18" stroke-dasharray="2 30"/><path d="M0 300H600M300 0V600" stroke="currentColor" stroke-width="2"/></svg>'
    return ''

def content(theme, second):
    if theme == 'glass':
        if second:
            return '<div class="glass-panel panel"><div class="glass-reflect" data-layout-ignore></div><h1>Lo que viene.</h1><div class="glass-small">Modelos pequeños</div><div class="glass-open"><span class="line"><span>Pesos</span></span><span class="line"><span>abiertos.</span></span></div><div class="glass-pill">Próximamente</div></div>'
        return '<div class="glass-panel panel"><div class="glass-reflect" data-layout-ignore></div><h1><span class="line"><span>Qwen4-Max</span></span><span class="line"><span>ya tiene API.</span></span></h1><div class="glass-stat">1M</div><div class="glass-stat-label">tokens de contexto</div><div class="glass-pill">Visión nativa</div></div>'
    if theme == 'web':
        if second:
            return '<div class="web-title-card panel"><h1><span class="line"><span>El siguiente</span></span><span class="line"><span>paso.</span></span></h1><div class="web-topic">QWEN4-MAX</div></div><div class="web-open-card panel"><div class="web-small">Modelos pequeños.</div><div class="web-open">Pesos abiertos.</div><div class="web-soon">Próximamente</div></div>'
        return '<div class="web-title-card panel"><h1><span class="line"><span>Qwen4-Max.</span></span><span class="line"><span>Ya está por API.</span></span></h1><div class="web-topic">MODELOS</div></div><div class="web-stat-card panel"><div class="web-stat">1M</div><div class="web-stat-label"><span style="display:block">tokens de</span><span style="display:block">contexto</span></div></div><div class="web-vision-card panel"><svg class="web-eye" viewBox="0 0 104 76" aria-hidden="true"><path d="M4 38Q52 -19 100 38Q52 95 4 38Z" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="52" cy="38" r="16" fill="none" stroke="currentColor" stroke-width="4"/></svg><p><span style="display:block">Visión</span><span style="display:block">nativa.</span></p></div>'
    if second:
        return '<div class="modern-band panel" data-layout-ignore></div><div class="modern-title"><span class="line"><span>LO QUE</span></span><span class="line"><span>VIENE.</span></span></div><div class="modern-note">MODELOS PEQUEÑOS</div><div class="modern-open"><span class="line"><span>PESOS</span></span><span class="line"><span>ABIERTOS.</span></span></div><div class="modern-soon">PRÓXIMAMENTE</div>'
    return '<div class="modern-band panel" data-layout-ignore></div><div class="modern-title"><span class="line"><span>QWEN4</span></span><span class="line small-line"><span>MAX / API</span></span></div><div class="modern-stat">1M</div><div class="modern-stat-label">TOKENS DE CONTEXTO · VISIÓN NATIVA</div>'

for style, number, label, theme in OPTIONS:
    project = ROOT/'videos'/('muestra-'+style)
    if not (project/'hyperframes.json').exists():
        raise SystemExit(f'Falta scaffold: npm run new -- muestra-{style} --style {style} --format portrait --duration 12.4')
    (project/'compositions').mkdir(exist_ok=True)
    (project/'assets/vo').mkdir(parents=True,exist_ok=True)
    (project/'assets/vendor').mkdir(exist_ok=True)
    (project/'qa').mkdir(exist_ok=True)
    shutil.copy2(PILOT/'assets/vendor/gsap.min.js',project/'assets/vendor/gsap.min.js')
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss','4.2','-i',str(PILOT/'assets/vo/narracion.wav'),'-t',str(DURATION),'-ar','48000','-c:a','pcm_s16le',str(project/'assets/vo/sample.wav')],check=True)
    hosts = []
    for second in (False,True):
        sid = 'sample-note' if second else 'sample-hero'
        start, length = (SPLIT,DURATION-SPLIT) if second else (0,SPLIT)
        if theme == 'glass':
            entrance = f'tl.fromTo("#{sid} .panel",{{y:42,scale:.965,rotation:-1.3,opacity:0}},{{y:0,scale:1,rotation:0,opacity:1,duration:1.2,ease:"power3.out"}},0);tl.fromTo("#{sid} .glass-reflect",{{x:-80}},{{x:120,duration:{length},ease:"none"}},0);'
        elif theme == 'web':
            entrance = f'tl.fromTo("#{sid} .panel",{{y:36,opacity:0}},{{y:0,opacity:1,duration:.4,stagger:.06,ease:"expo.out"}},0);'
        else:
            entrance = f'tl.fromTo("#{sid} .modern-band",{{scaleX:0}},{{scaleX:1,duration:.3,ease:"power4.inOut"}},0);tl.fromTo("#{sid} .line>span",{{yPercent:120}},{{yPercent:0,duration:.3,stagger:.04,ease:"expo.out"}},.12);'
            if not second:
                entrance += f'tl.fromTo("#{sid} .modern-stat",{{scale:1.12,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:"expo.out",transformOrigin:"left center"}},.42);'
        page = f'<!doctype html><html lang="es"><body><template><div id="{sid}" class="sample-scene" data-composition-id="{sid}" data-duration="{length}">{content(theme,second)}</div><script>const tl=gsap.timeline({{paused:true}});{entrance}window.__timelines["{sid}"]=tl;</script></template></body></html>'
        (project/'compositions'/f'{sid}.html').write_text(page)
        hosts.append(f'<div id="host-{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{start}" data-duration="{length}" data-track-index="1" data-width="1080" data-height="1920"></div>')
    header_label = 'elfrontend' if theme=='web' else 'IA AL DÍA'
    header = f'<div class="header"><div class="series">{header_label}</div><div class="date">16 NOV 2026</div><div class="option">{number} / {html.escape(label)}</div></div>'
    source = '<div class="source">Alibaba Cloud · 16 NOV</div><div class="read-line"><div id="reading-progress"></div></div>'
    caps, cues = [], []
    for i,c in enumerate(CAPTIONS):
        caps.append(f'<div id="caption-{i}" class="caption"><p>{html.escape(c["text"])}</p></div>')
        cues.append(f'tl.set("#caption-{i}",{{opacity:1}},{c["start"]});tl.set("#caption-{i}",{{opacity:0}},{c["end"]});')
    ambient = ''
    if theme == 'glass':
        ambient = f'tl.fromTo(".orb-one",{{x:-55,y:35}},{{x:25,y:-20,duration:{DURATION},ease:"power2.inOut"}},0);tl.fromTo(".orb-two",{{x:0,y:0}},{{x:60,y:-40,duration:{DURATION},ease:"power2.inOut"}},0);'
    if theme == 'modern':
        ambient = f'tl.fromTo(".modern-orbit",{{rotation:0}},{{rotation:24,duration:{DURATION},ease:"none",transformOrigin:"center"}},0);'
    main_script = 'const tl=gsap.timeline({paused:true});tl.fromTo("#reading-progress",{scaleX:0},{scaleX:1,duration:12.4,ease:"none"},0);'+ambient+''.join(cues)+'window.__timelines["main"]=tl;'
    page = f'<!doctype html><html lang="es"><head><meta charset="UTF-8"><title>{html.escape(label)} · IA al día</title><script src="assets/vendor/gsap.min.js"></script><style>{FONT_CSS}{CSS}</style></head><body><div id="root" class="{theme}" data-composition-id="main" data-start="0" data-duration="12.4" data-width="1080" data-height="1920">{background(theme)}'+''.join(hosts)+header+source+''.join(caps)+'<audio id="sample-voice" src="assets/vo/sample.wav" data-start="0" data-duration="12.4" data-track-index="10" data-volume="1"></audio></div><script>'+main_script+'</script></body></html>'
    (project/'index.html').write_text(page)
    (project/'brief.md').write_text(f'''# Muestra {number} — {label}

Comparativa solicitada expresamente por el usuario para escoger estilo antes de rehacer el boletín. Formato 1080×1920, 30 fps, 12.4 s. Guion y voz se reutilizan del piloto aprobado, con dirección cubana de ElevenLabs. No se genera voz nueva.

## Hechos / datos verificados

Qwen4-Max disponible por API, visión nativa y contexto de un millón de tokens. Los modelos pequeños de pesos abiertos están anunciados para más adelante. Fuente aportada por el usuario y contrastada en el piloto: https://www.alibabacloud.com/en/press-room/alibaba-unveils-qwen4-max?_p_lc=1

## Alcance y aprobación

La producción de esta muestra fue solicitada para decidir entre tres estilos. El estilo completo de la serie queda pendiente de elección. Se conserva el piloto anterior.
''')
    (project/'script.md').write_text(f'''# Guion de muestra — {label}

Narración existente aprobada: {NARRATION}

| Escena | Tiempo | En pantalla | Movimiento |
|---|---|---|---|
| Hecho | 0–7.323 s | Qwen4-Max por API · 1M tokens · visión nativa | Entrada y jerarquía propias de {label}. |
| Matiz | 7.323–12.4 s | Modelos pequeños · pesos abiertos · próximamente | Segundo golpe sincronizado con «Los modelos pequeños». |

## Beat sheet
0–1.2 s: asienta el titular; 1.2–7.323 s: lectura del hecho; 7.323 s: cambia al matiz; 11–12.4 s: respiro antes de terminar.

## Keyframes
0.8 s: primera composición asentándose. 3 s: titular y dato principal legibles. 6 s: lectura de contexto y visión. 9.5 s: matiz de los modelos pequeños y fuente estable.
''')
    (project/'captions.json').write_text(json.dumps(CAPTIONS,ensure_ascii=False,indent=2)+'\n')
    print(f'{number}: {project.name} · {label} · 12.4 s')
