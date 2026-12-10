#!/usr/bin/env python3
"""Construye el boletín HyperFrames desde episode.json y captions.json locales."""
import html
import json
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit('Uso: python3 templates/noticias-ia/build.py videos/<slug>')
project = Path(sys.argv[1]).resolve()
episode = json.loads((project / 'episode.json').read_text())
scenes = episode['scenes']
if len(scenes) not in (5, 6) or scenes[0]['kind'] != 'intro' or scenes[-1]['kind'] != 'outro':
    raise SystemExit('Se requiere apertura, tres o cuatro noticias y cierre.')
duration = round(sum(s['duration'] for s in scenes), 3)
if not 45 <= duration <= 60:
    raise SystemExit(f'El boletín debe durar 45–60 s; duración: {duration}')
for scene in scenes:
    if not (project/scene['audio']).is_file():
        raise SystemExit(f'Falta el audio local: {scene["audio"]}')
    if scene.get('secondAt', 1) <= 0 or scene.get('secondAt', 1) >= scene['duration']:
        raise SystemExit('El segundo golpe visual debe estar dentro de su escena.')
def esc(value):
    return html.escape(str(value), quote=True)
def lines(values):
    return ''.join(f'<span class="line"><span>{esc(v)}</span></span>' for v in values)

fonts = '''
@font-face {font-family:"Saira Semi Condensed";font-weight:700;src:url("assets/brand/fonts/SairaSemiCondensed-700.woff2") format("woff2")}
@font-face {font-family:"Saira Semi Condensed";font-weight:800;src:url("assets/brand/fonts/SairaSemiCondensed-800.woff2") format("woff2")}
@font-face {font-family:"Saira";font-weight:100 900;src:url("assets/brand/fonts/Saira-variable.woff2") format("woff2")}
'''
css = '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#000000;overflow:hidden}
#root{position:relative;width:100%;height:100%;overflow:hidden;container-type:size;background:#000000;color:#FFFFFF;font-family:"Saira",sans-serif}
.clip{position:absolute;inset:0}
.news-scene{position:absolute;inset:0;overflow:hidden}
.news-slant{position:absolute;top:-200px;height:2400px;width:600px;left:850px;transform:skewX(20deg);background:#002323}
.news-slant-small{position:absolute;top:-200px;height:2400px;width:110px;left:-450px;transform:skewX(20deg);background:#002323}
.news-edge{position:absolute;top:420px;right:0;width:16px;height:680px;background:#9641FA;transform:skewX(20deg)}
.news-rail{position:absolute;left:80px;right:80px;top:288px;height:90px;z-index:20}
.news-brand{font-family:"Saira Semi Condensed",sans-serif;font-size:34px;font-weight:700;letter-spacing:4px;color:#B98CFF}
.news-date{position:absolute;right:0;top:2px;font-size:31px;font-weight:500;color:#FFFFFF}
.news-rule{position:absolute;left:0;right:0;bottom:0;height:3px;background:#002323}
.news-progress{height:3px;background:#B98CFF;transform-origin:left}
.news-label{position:absolute;left:80px;right:80px;top:414px;display:flex;justify-content:space-between;font-size:31px;font-weight:500;letter-spacing:3px;color:#B98CFF}
.news-title{position:absolute;top:478px;left:80px;right:80px;font-family:"Saira Semi Condensed",sans-serif;font-size:118px;line-height:.98;font-weight:800;letter-spacing:-2px}
.line{display:block;overflow:hidden;padding-bottom:.15em;margin-bottom:-.15em}
.line>span{display:block}
.news-stage{position:absolute;left:80px;right:80px;top:790px;height:400px}
.news-hero{font-family:"Saira Semi Condensed",sans-serif;font-size:294px;font-weight:800;line-height:.88;color:#9641FA;letter-spacing:-9px}
.news-hero.medium{font-size:214px;letter-spacing:-4px}
.news-hero-label{font-size:42px;line-height:1.2;margin-top:28px;color:#FFFFFF}
.news-second-label{font-size:29px;letter-spacing:3px;font-weight:500;color:#B98CFF;margin-bottom:22px}
.news-second{font-family:"Saira Semi Condensed",sans-serif;font-size:83px;line-height:1.03;font-weight:700}
.news-detail{font-size:37px;line-height:1.25;margin-top:27px;color:#FFFFFF;max-width:880px}
.news-source{position:absolute;left:80px;right:80px;top:1260px;height:58px;display:flex;align-items:center;gap:18px;font-size:27px;line-height:1.1;color:#8FA3A3}
.news-source:before{content:"";width:22px;height:3px;background:#B98CFF;flex:none}
.news-caption{position:absolute;inset:auto 80px auto 80px;top:1390px;min-height:132px;display:flex;justify-content:flex-start;align-items:center;z-index:40;opacity:0}
.news-caption-text{font-size:47px;line-height:1.22;font-weight:500;color:#FFFFFF;background:#000000;max-width:920px;padding:4px 0}
.news-wipe{position:absolute;top:-20%;left:-60%;width:220%;height:140%;background:#9641FA;transform:skewX(20deg);z-index:50}
.news-intro-title{position:absolute;left:80px;top:490px;font-family:"Saira Semi Condensed",sans-serif;font-size:186px;line-height:.88;font-weight:800;letter-spacing:-4px}
.news-intro-count{position:absolute;left:80px;top:910px;display:flex;gap:32px;align-items:flex-end}
.news-intro-count strong{font-family:"Saira Semi Condensed",sans-serif;font-size:230px;line-height:.8;font-weight:800;color:#9641FA}
.news-intro-count span{font-family:"Saira Semi Condensed",sans-serif;font-size:67px;line-height:1;font-weight:700;padding-bottom:5px}
.news-intro-deck{position:absolute;left:80px;right:80px;top:1190px;font-size:38px;line-height:1.2;color:#B98CFF}
.news-equation{font-size:59px;line-height:1.14;font-weight:700;font-family:"Saira Semi Condensed",sans-serif}
.news-equation b{display:block;color:#B98CFF;font-size:101px;margin-top:20px;line-height:1}
.news-node{height:112px;display:flex;align-items:center;padding:0 36px;background:#002323;border:3px solid #B98CFF;font-family:"Saira Semi Condensed",sans-serif;font-size:58px;font-weight:700}
.news-connector{position:relative;height:82px;margin-left:68px}
.news-connector:before{content:"";position:absolute;left:0;top:0;width:4px;height:82px;background:#B98CFF}
.news-connector:after{content:"";position:absolute;left:-9px;bottom:0;width:22px;height:22px;border-bottom:4px solid #B98CFF;border-right:4px solid #B98CFF;transform:rotate(45deg)}
.news-connector span{position:absolute;left:32px;top:19px;font-size:29px;color:#B98CFF}
.news-outro-title{position:absolute;left:80px;top:460px;font-family:"Saira Semi Condensed",sans-serif;font-size:116px;line-height:1;font-weight:800}
.news-outro-note{position:absolute;left:80px;right:80px;top:1315px;font-size:31px;letter-spacing:1px;color:#B98CFF}
'''
captions = json.loads((project / 'captions.json').read_text()) if (project/'captions.json').exists() else []
start = 0
hosts, audios, root_tweens = [], [], []
comps = project / 'compositions'
comps.mkdir(exist_ok=True)
for number, s in enumerate(scenes, 1):
    sid = f'news-{number:02}'
    sd = s['duration']
    second = s.get('secondAt', sd * .55)
    common = '<div class="news-slant" data-layout-ignore></div><div class="news-slant-small" data-layout-ignore></div><div class="news-edge" data-layout-ignore></div>'
    if s['kind'] == 'intro':
        content = f'<div class="news-intro-title">{lines(s["titleLines"])}</div><div class="news-intro-count"><strong>{len(scenes)-2}</strong><span>NOTICIAS</span></div><div class="news-intro-deck">{esc(s["deck"])}</div>'
    elif s['kind'] == 'outro':
        content = f'<div class="news-outro-title">{esc(episode["series"])}</div><div class="news-outro-note">FUENTES EN LA DESCRIPCIÓN</div>'
    else:
        head = f'<div class="news-label"><span>{esc(s["section"])}</span><span>{number-1:02} / {len(scenes)-2:02}</span></div><div class="news-title">{lines(s["titleLines"])}</div>'
        if s['kind'] == 'diagram':
            first = f'<div class="news-node">{esc(s["nodeA"])}</div><div class="news-connector"><span>{esc(s["connector"])}</span></div><div class="news-node">{esc(s["nodeB"])}</div>'
        else:
            size = ' medium' if len(s.get('hero','')) > 4 else ''
            first = f'<div class="news-hero{size}">{esc(s["hero"])}</div><div class="news-hero-label">{esc(s["heroLabel"])}</div>'
        second_content = f'<div class="news-second-label">{esc(s["secondLabel"])}</div><div class="news-second">{lines(s["secondLines"])}</div>'
        if s.get('detail'):
            second_content += f'<div class="news-detail">{esc(s["detail"])}</div>'
        content = head + f'<div id="{sid}-phase-a" class="clip" data-start="0" data-duration="{second:.3f}" data-track-index="1"><div class="news-stage news-phase-a">{first}</div></div><div id="{sid}-phase-b" class="clip" data-start="{second:.3f}" data-duration="{sd-second:.3f}" data-track-index="1"><div class="news-stage news-phase-b">{second_content}</div></div>'
        content += f'<div class="news-source">{esc(s["source"])} · {esc(s["sourceDate"])}</div>'
    caption_tweens = []
    for ci,c in enumerate(captions):
        if start <= c['start'] < start+sd:
            local = c['start']-start
            content += f'<div id="{sid}-cap-{ci}" class="news-caption"><div class="news-caption-text">{esc(c["text"])}</div></div>'
            caption_tweens.append(f'tl.set("#{sid}-cap-{ci}",{{opacity:1}},{local:.3f});tl.set("#{sid}-cap-{ci}",{{opacity:0}},{c["end"]-start:.3f});')
    tweens = [f'const tl=gsap.timeline({{paused:true}});',f'tl.fromTo("#{sid} .news-slant",{{x:32}},{{x:-12,duration:{sd:.3f},ease:"none"}},0);']
    if s['kind'] == 'intro':
        tweens += [f'tl.fromTo("#{sid} .line>span",{{yPercent:120}},{{yPercent:0,duration:.4,stagger:.05,ease:"expo.out"}},0);',f'tl.fromTo("#{sid} .news-intro-count",{{x:29,y:80,opacity:0}},{{x:0,y:0,opacity:1,duration:.4,ease:"expo.out"}},.22);']
    elif s['kind'] != 'outro':
        tweens += [f'tl.fromTo("#{sid} .news-title .line>span",{{yPercent:120}},{{yPercent:0,duration:.4,stagger:.05,ease:"expo.out"}},.12);',f'tl.fromTo("#{sid} .news-phase-a",{{x:22,y:60,opacity:0}},{{x:0,y:0,opacity:1,duration:.4,ease:"expo.out"}},.28);',f'tl.to("#{sid} .news-phase-a",{{x:-14,y:-38,opacity:0,duration:.24,ease:"power3.in"}},{second-.24:.3f});',f'tl.fromTo("#{sid} .news-phase-b",{{x:22,y:60,opacity:0}},{{x:0,y:0,opacity:1,duration:.4,ease:"expo.out"}},{second:.3f});']
    else:
        tweens += [f'tl.fromTo("#{sid} .news-outro-title",{{x:14,y:38,opacity:0}},{{x:0,y:0,opacity:1,duration:.4,ease:"expo.out"}},.15);']
    tweens += caption_tweens
    tweens += [f'window.__timelines["{sid}"]=tl;']
    (comps / f'{number:02}-{s["kind"]}.html').write_text('<!doctype html><html lang="es"><body><template><div id="'+sid+'" class="news-scene" data-composition-id="'+sid+'" data-duration="'+str(sd)+'">'+common+content+'</div><script>'+''.join(tweens)+'</script></template></body></html>')
    hosts.append(f'<div id="host-{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{number:02}-{s["kind"]}.html" data-start="{start:.3f}" data-duration="{sd:.3f}" data-track-index="1" data-width="1080" data-height="1920"></div>')
    audios.append(f'<audio id="vo-{sid}" src="{esc(s["audio"])}" data-start="{start+s.get("audioOffset",.2):.3f}" data-duration="{s["voiceDuration"]:.3f}" data-track-index="10" data-volume="1"></audio>')
    if number > 1:
        root_tweens.append(f'tl.fromTo("#news-wipe",{{xPercent:-110}},{{xPercent:110,duration:.9,ease:"power4.inOut",immediateRender:false}},{start-.45:.3f});')
    if s['kind'] == 'outro':
        hosts.append(f'<div id="host-logo" class="clip" data-composition-id="ef-logo-sting" data-composition-src="assets/brand/blocks/logo-sting.html" data-start="{start+.35:.3f}" data-duration="{sd-.35:.3f}" data-track-index="2" data-width="1080" data-height="1920"></div>')
    s['start'] = round(start,3)
    start += sd

if episode.get('audioMaster'):
    audios = [f'<audio id="vo-master" src="{esc(episode["audioMaster"])}" data-start="0" data-duration="{duration}" data-track-index="10" data-volume="1"></audio>']
rail = f'<div class="news-rail"><div class="news-brand">EL FRONTEND</div><div class="news-date">{esc(episode["dateLabel"])}</div><div class="news-rule"><div id="news-progress" class="news-progress"></div></div></div>'
body = ''.join(hosts)+rail+f'<div id="news-wipe" class="news-wipe" data-layout-ignore></div>'+''.join(audios)
script = 'const tl=gsap.timeline({paused:true});gsap.set("#news-wipe",{xPercent:-110});tl.fromTo("#news-progress",{scaleX:0},{scaleX:1,duration:'+str(duration)+',ease:"none"},0);'+''.join(root_tweens)+'window.__timelines["main"]=tl;'
page = '<!doctype html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080,height=1920"><title>'+esc(episode['series'])+'</title><script src="assets/vendor/gsap.min.js"></script><style>'+fonts+css+'</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="'+str(duration)+'" data-width="1080" data-height="1920">'+body+'</div><script>'+script+'</script></body></html>'
(project/'index.html').write_text(page)
(project/'timeline.json').write_text(json.dumps({'duration':duration,'scenes':scenes},ensure_ascii=False,indent=2)+'\n')
print(f'Generadas {len(scenes)} escenas, {len(captions)} subtítulos; duración {duration:.3f} s.')
