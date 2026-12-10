#!/usr/bin/env python3
"""Montaje reproducible. La voz aprobada determina todos los tiempos."""
import json, html, math, shutil
from pathlib import Path

P = Path(__file__).resolve().parents[1]
timeline = json.loads((P/'timeline-audio.json').read_text())
media = {}
for name in ['viaje','conf']:
    for m in json.loads((P/f'assets/seleccion-{name}.json').read_text()):
        media[Path(m['path']).stem] = m
chapters = timeline['chapters']
TOTAL = timeline['duration']
CAPTIONS = json.loads((P/'subtitulos-enfasis.json').read_text()) if (P/'subtitulos-enfasis.json').exists() else []
NARRATION = timeline.get('narration','assets/vo/aprobado/v2/voz-completa-v2.mp3')
# Beat boundaries are in each approved voice file's local time.
# Several shots in a beat divide its span evenly without exceeding source length.
beats = [
 [(0,['d1-3497']), (3.4,['v000']), (6.3,['v004']), (10.3,['v001']), (14.3,['d2-3663'])],
 [(0,['d1-3377','d1-3381']), (7.8,['d2-3579']), (11.2,['v000','v004']), (17.2,['v006'])],
 [(0,['v000']), (2.8,['v013']), (8.4,['v001']), (12.9,['v004']), (19.3,['v006']), (24.5,['v007']), (27.8,['v011']), (31.4,['v012','v016'])],
 [(0,['v017','v021']), (9.4,['v018']), (15.1,['v041']), (19.9,['v049']), (24.5,['v043']), (28.5,['v050','v044']), (35.9,['v024','v025']), (42.3,['v045']), (45.1,['v046']), (47.7,['v029']), (50.9,['v031']), (55.1,['v026']), (58.5,['v032','v028','v034']), (67.6,['v019']), (71.2,['v035']), (74.8,['v020']), (79.6,['v037']), (83.3,['v040']), (87.9,['v036']), (92.8,['v039']), (96.3,['v049','v029','v040'])],
 [(0,['d1-3350']), (3,['d1-3357']), (6.4,['d1-3365']), (9.2,['d1-3377']), (12.5,['d1-3381']), (16.5,['d1-3398']), (22.5,['d1-3391']), (27,['d1-3419']), (31.1,['d1-3455']), (35.6,['d1-3457']), (40.2,['d1-3466']), (43,['d1-3480']), (45.7,['d1-3462']), (49.5,['d1-3488']), (53.8,['d1-3491']), (58.5,['d1-3497']), (63.2,['d1-3512'])],
 [(0,['d1-3377','d2-3579']), (6.7,['d2-3554','d2-3556']), (12.7,['d2-3562','d2-3564']), (17.8,['d2-3565','d2-3566']), (25.7,['d2-3598']), (29.1,['d2-3597']), (34.3,['d2-3601']), (38,['d2-3606']), (42.3,['d2-3608']), (47,['d2-3606']), (51.4,['d2-3620']), (55.2,['d2-3622']), (59.4,['d2-3627']), (63.4,['d2-3613']), (67.8,['d2-3628']), (72.5,['d2-3629']), (76,['d2-3636'])],
 [(0,['d2-3579']), (4.8,['d2-3661']), (8.8,['d2-3662']), (14,['d2-3663']), (19.8,['d2-3662']), (24.9,['d2-3660']), (28.3,['d2-3581']), (32.5,['d2-3586']), (36.5,['d2-3663']), (41,['d2-3670'])],
 [(0,['v051']), (3.8,['v054']), (8.1,['v061']), (12.3,['v063']), (16.1,['v064']), (21.2,['v028']), (25.5,['v026']), (30.5,['v058']), (35.5,['v059']), (40.7,['v068']), (46,['v070']), (50.3,['v065']), (54.6,['v071'])],
 [(0,['d2-3663']), (5.6,['d1-3497']), (10.5,['v071']), (16.0,['v059'])]
]
# Short contextual labels, not an automatic transcription.
labels = [
 [(9.3,4.8,'sticker','¿Valió la pena volver?','')],
 [(19.3,3.9,'title','De La Habana<br>a JSConf México','UN VIAJE DE IDA Y VUELTA')],
 [(0.3,4.6,'pill','La Habana','27 OCTUBRE'),(19.6,4.7,'pill','Ciudad de México','ESCALA'),(31.2,4.8,'pill','Guadalajara','YA DE NOCHE')],
 [(0.4,4.6,'pill','El día antes','28 OCTUBRE'),(15.3,6.2,'pill','Tech Run','7:00 · NOTION × AWS'),(42.5,6,'pill','Raycast Cafe','10:00'),(67.8,6,'pill','OpenAI Build Day','16:00 · HACKERGARAGE'),(92.8,2.8,'sticker','Me gané un premio','')],
 [(0.3,4.6,'pill','Día 1','29 OCTUBRE'),(16.8,5.4,'pill','Keynote de apertura','DANIEL ROE'),(31.3,5,'pill','De escuchar a construir','WORKSHOPS'),(49.7,4,'pill','Google Cloud','WORKSHOP'),(54,5,'pill','Keynote de cierre','MARK THOMPSON')],
 [(0.3,4.5,'pill','Día 2','30 OCTUBRE'),(6.8,5.3,'speaker','Estefany Aguilar','NODESOURCE'),(12.9,4.5,'speaker','Thor Schaeff','GEMINI LIVE'),(18,6,'speaker','Hazel Saenz','UN DJ CON IA'),(29.2,4.7,'speaker','Eva Ferreira','INTERNACIONALIZACIÓN'),(34.4,3.4,'speaker','Devlin Duldulao','MICROFRONTENDS · REACT 19'),(38.2,3.8,'speaker','Alfredo Pérez','ARQUITECTURA'),(42.4,5.8,'quote','Tu organigrama<br>es tu arquitectura','ALFREDO PÉREZ'),(51.6,3.4,'speaker','Erik Porroa','LOCAL-FIRST'),(55.4,3.7,'speaker','Nicolas Schurmann','PATRONES DE DISEÑO'),(59.6,3.4,'speaker','Juan Pablo Flores','DEL PROMPT AL MERGE'),(68,5.5,'speaker','Ana Cunha','SIDE PROJECTS EN PRODUCCIÓN')],
 [(0.3,4.3,'pill','La gente','FUERA DEL ESCENARIO'),(8.9,4.8,'pill','Happy hour','LA COMUNIDAD'),(25,3,'speaker','Nicolas Schurmann',''),(28.5,3.5,'speaker','Erasmo Hernández',''),(40.4,4.8,'sticker','Era por la gente','')],
 [(0.3,4.4,'pill','La vuelta','31 OCTUBRE'),(8.3,3.8,'pill','Ciudad de México','ESCALA'),(45.1,4.5,'sticker','La distancia no es un muro',''),(55.2,3.2,'pill','De vuelta en La Habana','')],
 [(0.3,5.3,'pill','Gracias, JSConf México',''),(11.4,4.3,'sticker','No está tan lejos como parece','')]
]

CSS = '''
@font-face{font-family:Chango;src:url("assets/brand/fonts/Chango-400.woff2")}
@font-face{font-family:Righteous;src:url("assets/brand/fonts/Righteous-400.woff2")}
@font-face{font-family:Poppins;src:url("assets/brand/fonts/Poppins-500.woff2");font-weight:500}
@font-face{font-family:Poppins;src:url("assets/brand/fonts/Poppins-700.woff2");font-weight:700}
#root{position:absolute;inset:0;overflow:hidden;container-type:size;background:#0B0F3A;color:white}
.floor{position:absolute;inset:0;background:#0B0F3A}
.shot-wrap{position:absolute;inset:0;overflow:hidden}
.backdrop,.foreground{position:absolute;inset:0;width:100%;height:100%}
.backdrop{object-fit:cover;opacity:.42}
.foreground{object-fit:contain}
.landscape{object-fit:cover}
.label-slot{position:absolute;left:5.8%;bottom:8%;max-width:86%;z-index:40}
.label-slot.pill,.label-slot.speaker{top:6.5%;bottom:auto}
.caption-slot{position:absolute;left:8%;right:8%;bottom:8.5%;height:100px;display:flex;justify-content:center;align-items:center;z-index:50;pointer-events:none}
.caption-text{box-sizing:border-box;max-width:1500px;padding:16px 30px 18px;background:#0B0F3A;border:3px solid #FF2D95;border-radius:22px;box-shadow:7px 7px 0 #2630C3;font:700 48px/1.2 Poppins;color:#FFFFFF;text-align:center;white-space:nowrap}
.caption-text strong{color:#F3BA20;font-weight:700;display:inline-block}
.card{box-sizing:border-box;display:inline-block;padding:24px 38px;border:7px solid #101452;border-radius:32px;background:#FFFFFF;color:#101452;box-shadow:14px 14px 0 #AC1C1C;transform:rotate(-3deg);font:46px/1.16 Righteous;max-width:1550px}
.eyebrow{display:block;font:700 23px/1.4 Poppins;letter-spacing:.075em;margin-bottom:8px;color:#101452}
.pill .card{background:#0B0F3A;color:#FFFFFF;border-color:#FF2D95;border-radius:70px;box-shadow:12px 12px 0 #2630C3;font-size:43px;padding:20px 36px}
.pill .eyebrow{color:#F3BA20;font-size:23px}
.speaker .card{font-size:42px;border-radius:24px;padding:20px 34px}
.speaker .eyebrow{font-size:21px;color:#AC1C1C}
.sticker .card{font:52px/1.15 Chango;padding:29px 38px}
.title .card{font:66px/1.1 Chango;padding:32px 44px}
.quote .card{font:60px/1.15 Chango;padding:32px 42px}
.quote{bottom:13%}
.end-screen{position:absolute;inset:0;background:#0B0F3A;z-index:30}
.end-brand{position:absolute;left:150px;top:150px;width:520px;height:410px;object-fit:contain}
.end-copy{position:absolute;left:800px;right:130px;top:250px}
.end-question{font:60px/1.15 Righteous;margin:0 0 50px}
.end-cta{display:inline-block;background:#F22727;border-radius:65px;box-shadow:15px 15px 0 #FFD700;padding:24px 48px;font:700 50px/1.2 Poppins}
.end-note{position:absolute;left:160px;bottom:135px;font:700 27px Poppins;letter-spacing:.08em;color:#F3BA20}
.end-line{position:absolute;left:120px;right:120px;bottom:240px;height:7px;background:#FF2D95}
'''

all_shots=[]
rendered_captions=[]
for c, chapter in enumerate(chapters):
    # Visual hand-off is at the covered midpoint of the 0.7s iris.
    absolute_start = chapter['start'] - (0.35 if c else 0)
    visual_end = chapters[c+1]['start']-0.35 if c<8 else TOTAL
    dur = visual_end-absolute_start
    offset = chapter['start']-absolute_start
    markup=['<div class="floor" aria-hidden="true"></div>']
    anim=[]
    chapter_shots=[]
    for b,(start,ids) in enumerate(beats[c]):
        end = beats[c][b+1][0] if b+1<len(beats[c]) else dur-offset
        segment=(end-start)/len(ids)
        for k,ident in enumerate(ids):
            m=media[ident]; t=max(0,start+offset+k*segment)
            if b==0 and k==0:t=0
            d=start+offset+(k+1)*segment-t
            # Sources shorter than a beat hold only the remaining final frame via a still.
            # Most clips fit the spoken beat naturally; no speed changes to source footage.
            sid=f'c{c}-s{len(chapter_shots):02d}'
            is_video=m['kind']=='video'
            poster=f'assets/posters/{ident}.jpg'
            if not is_video and not (P/poster).exists(): shutil.copyfile(P/m['path'],P/poster)
            attrs=f'data-start="{t:.6f}" data-duration="{d:.6f}" data-track-index="1"'
            markup.append(f'<div id="{sid}-wrap" class="shot-wrap"><img id="{sid}-bg" class="clip backdrop" src="{poster}" {attrs} data-color-grading=\'{json.dumps({"effects":{"blur":0.45}},separators=(",",":"))}\' alt="" data-layout-allow-occlusion="true">')
            fit=' landscape' if m['width']/m['height']>=1.75 else ''
            if is_video:
                vd=min(d,m['duration']-0.04)
                markup.append(f'<video id="{sid}-media" class="clip foreground{fit}" src="{m["path"]}" muted playsinline preload="metadata" data-hf-media-start-basis="local" data-start="{t:.6f}" data-duration="{vd:.6f}" data-media-start="0" data-track-index="2" data-layout-allow-occlusion="true"></video>')
                if vd<d:
                    # Planned media selection uses a visually matching poster for <=0.1s rounding only.
                    if d-vd>0.15: raise ValueError(f'{ident}: source {vd} < slot {d}')
                    markup.append(f'<img class="clip foreground{fit}" src="{poster}" data-start="{t+vd:.6f}" data-duration="{d-vd:.6f}" data-track-index="2" alt=""/>')
            else:
                markup.append(f'<img id="{sid}-media" class="clip foreground{fit}" src="{m["path"]}" {attrs} alt="{html.escape(m["description"])}" data-layout-allow-occlusion="true">')
            markup.append('</div>')
            if not is_video:
                anim.append(f'tl.fromTo("#{sid}-wrap",{{scale:1}},{{scale:1.025,duration:{d:.6f},ease:"none"}},{t:.6f});')
            shot={'chapter':c,'start':absolute_start+t,'duration':d,'media':m['path'],'description':m['description'],'source':m['source']}
            chapter_shots.append(shot)
    for i,(t,d,kind,title,sub) in enumerate(labels[c]):
        t+=offset; d=min(d,dur-t)
        ident=f'c{c}-label{i}'
        markup.append(f'<div id="{ident}-slot" class="clip label-slot {kind}" data-start="{t:.6f}" data-duration="{d:.6f}" data-track-index="5" data-layout-allow-occlusion="true"><div id="{ident}" class="card">'+(f'<span class="eyebrow">{sub}</span>' if sub else '')+f'{title}</div></div>')
        anim.append(f'tl.fromTo("#{ident}",{{scale:1.35,rotation:-10,opacity:0}},{{scale:1,rotation:-3,opacity:1,duration:.5,ease:"elastic.out(1,0.55)"}},{t:.6f});')
        anim.append(f'tl.to("#{ident}",{{scale:.85,rotation:3,opacity:0,duration:.22,ease:"power2.in"}},{t+d-.22:.6f});')
    for i,cap in enumerate(CAPTIONS):
        if cap['chapter']!=c: continue
        local_start=cap['start']-chapter['start']; local_end=cap['end']-chapter['start']
        if any(kind in ('sticker','title','quote') and local_start < lt+ld+.12 and local_end > lt-.12 for lt,ld,kind,_,_ in labels[c]): continue
        if c==8 and local_end>16.2: continue
        rendered_captions.append(cap)
        t=cap['start']-absolute_start; d=cap['end']-cap['start']
        ident=f'c{c}-caption{i}'
        text=html.escape(cap['text'])
        if cap.get('emphasis'): text=text.replace(html.escape(cap['emphasis']),'<strong>'+html.escape(cap['emphasis'])+'</strong>')
        markup.append(f'<div id="{ident}-slot" class="clip caption-slot" data-start="{t:.6f}" data-duration="{d:.6f}" data-track-index="7" data-layout-allow-occlusion="true"><div id="{ident}" class="caption-text">{text}</div></div>')
        anim.append(f'tl.fromTo("#{ident}",{{y:24,scale:1.035,opacity:0,visibility:"visible"}},{{y:0,scale:1,opacity:1,duration:.25,ease:"back.out(1.8)"}},{t:.6f});')
        anim.append(f'tl.to("#{ident}",{{y:-8,opacity:0,duration:.15,ease:"power2.in"}},{t+d-.15:.6f});tl.set("#{ident}",{{opacity:0,visibility:"hidden"}},{t+d:.6f});')
    if c==8:
        t=16.2+offset
        markup.append(f'<div id="c8-end" class="clip end-screen" data-start="{t:.6f}" data-duration="{dur-t:.6f}" data-track-index="6" data-layout-allow-occlusion="true"><img id="c8-brand" class="end-brand" src="assets/brand/logo/el-frontend.svg" alt="El Frontend"><div class="end-copy"><p id="c8-question" class="end-question">¿A qué conferencia voy<br>el próximo año?</p><div id="c8-cta" class="end-cta">Suscríbete</div></div><div class="end-line"></div><div class="end-note">DE LA HABANA A JSCONF MÉXICO</div></div>')
        anim.extend([f'tl.fromTo("#c8-brand",{{scale:.9,opacity:0}},{{scale:1,opacity:1,duration:.5,ease:"back.out(1.8)"}},{t});',f'tl.fromTo("#c8-cta",{{y:60,opacity:0}},{{y:0,opacity:1,duration:.5,ease:"back.out(1.8)"}},{t+.25});',f'tl.fromTo("#c8-question",{{y:35,opacity:0}},{{y:0,opacity:1,duration:.5,ease:"back.out(1.8)"}},{t+2});'])
    cid=f'capitulo-{c}'
    doc=f'<!doctype html><html lang="es"><head><meta charset="UTF-8"></head><body><template><style>{CSS}</style><div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080" data-duration="{dur:.6f}">'+''.join(markup)+f'</div><script>const tl=gsap.timeline({{paused:true}});'+''.join(anim)+f'window.__timelines=window.__timelines||{{}};window.__timelines["{cid}"]=tl;</script></template></body></html>'
    (P/f'compositions/{cid}.html').write_text(doc)
    chapter['visual_start']=absolute_start;chapter['visual_duration']=dur
    all_shots+=chapter_shots

hosts=[]; animations=[]
for c,chapter in enumerate(chapters):
    hosts.append(f'<div id="host-{c}" class="clip host" data-composition-id="capitulo-{c}" data-composition-src="compositions/capitulo-{c}.html" data-start="{chapter["visual_start"]:.6f}" data-duration="{chapter["visual_duration"]:.6f}" data-track-index="1" data-width="1920" data-height="1080"></div>')
    if c:
        t=chapter['start']-.7
        hosts.append(f'<div id="iris-slot-{c}" class="clip iris-slot" data-start="{t:.6f}" data-duration=".7" data-track-index="9" data-layout-allow-occlusion="true"><div id="iris-{c}" class="iris"></div></div>')
        animations.append(f'tl.fromTo("#iris-{c}",{{scale:0}},{{scale:12,duration:.35,ease:"power3.inOut"}},{t:.6f});tl.to("#iris-{c}",{{scale:0,duration:.35,ease:"power3.inOut"}},{t+.35:.6f});')
root=f'''<!doctype html><html lang="es"><head><meta charset="UTF-8"><title>De La Habana a JSConf México 2026</title><script src="assets/vendor/gsap.min.js"></script><style>html,body{{margin:0;width:100%;height:100%;overflow:hidden;background:#0B0F3A}}#root{{position:absolute;inset:0;container-type:size;overflow:hidden}}.host{{position:absolute;inset:0}}.iris-slot{{position:absolute;inset:0;z-index:100;pointer-events:none}}.iris{{position:absolute;left:calc(50% - 100px);top:calc(50% - 100px);width:200px;height:200px;box-sizing:border-box;border:12px solid #FF2D95;border-radius:50%;background:#0B0F3A}}</style></head><body><div id="root" data-composition-id="resumen-jsconfmx-2026" data-width="1920" data-height="1080" data-duration="{TOTAL}" data-fps="30">{''.join(hosts)}<audio id="narracion" src="{NARRATION}" data-start="0" data-duration="{TOTAL}" data-track-index="10" data-volume="1"></audio></div><script>const tl=gsap.timeline({{paused:true}});{''.join(animations)}window.__timelines=window.__timelines||{{}};window.__timelines["resumen-jsconfmx-2026"]=tl;</script></body></html>'''
(P/'index.html').write_text(root)
if (P/'assets/music/bed-final.mp3').exists():
    music=f'<audio id="musica" src="assets/music/bed-final.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="11" data-volume="1"></audio>'
    root=root.replace('</audio></div>', '</audio>'+music+'</div>')
    (P/'index.html').write_text(root)
(P/'montaje-visual.json').write_text(json.dumps({'duration':TOTAL,'audio':f'V{timeline["audio_version"]} · inicio regrabado, capítulos 3–8 conservados','shots':all_shots,'chapters':chapters},ensure_ascii=False,indent=2))
(P/'hyperframes.json').write_text(json.dumps({'$schema':'https://hyperframes.heygen.com/schema/hyperframes.json','paths':{'blocks':'compositions','assets':'assets'},'media':{'autoProxy':True}},indent=2))
(P/'subtitulos-render.json').write_text(json.dumps(rendered_captions,ensure_ascii=False,indent=2)+'\n')
print(f'{len(rendered_captions)} subtítulos · {len(all_shots)} planos · {TOTAL:.3f} s · 9 capítulos')
