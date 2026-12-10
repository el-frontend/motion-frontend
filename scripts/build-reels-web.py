#!/usr/bin/env python3
"""Build the approved ElFrontend Internet/HTTP reels. No network or clocks at render time."""
from pathlib import Path
import html
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
P, L, W, M, N, T = '#9641FA', '#B98CFF', '#FFFFFF', '#8FA3A3', '#000000', '#002323'
FONTS = '''
@font-face{font-family:"Saira Semi Condensed";font-weight:700;src:url("assets/brand/fonts/SairaSemiCondensed-700.woff2") format("woff2")}
@font-face{font-family:"Saira Semi Condensed";font-weight:800;src:url("assets/brand/fonts/SairaSemiCondensed-800.woff2") format("woff2")}
@font-face{font-family:"Saira";font-weight:400 500;src:url("assets/brand/fonts/Saira-variable.woff2") format("woff2")}
@font-face{font-family:"JetBrains Mono";font-weight:400;src:url("assets/brand/fonts/JetBrainsMono-Regular.woff2") format("woff2")}
'''

def txt(s, x, y, size=42, color=W, anchor='start', cls='', weight=500):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" class="{cls}">{html.escape(s)}</text>'

def rect(x,y,w,h,fill=T,stroke='none',r=0,cls=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="3" class="{cls}"/>'

def play_card(x,y,w,h,shadow=T):
    dx=round(h*.364)
    points=f'{x},{y} {x+w-dx},{y} {x+w},{y+h} {x+dx},{y+h}'
    return f'<polygon points="{points}" fill="{shadow}" transform="translate(10 10)"/><polygon points="{points}" fill="{P}"/>'

def line(x1,y1,x2,y2,color=L,cls='draw',width=5):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{width}" fill="none" class="{cls}"/>'

def path(d,color=L,width=6,cls='draw'):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="square" stroke-linejoin="round" class="{cls}"/>'

def svg(body):
    return '<svg class="diagram" viewBox="0 0 900 600" xmlns="http://www.w3.org/2000/svg">'+body+'</svg>'

def browser(x=40,y=40,w=820,h=470,loaded=False):
    body=rect(x+20,y+20,w,h,T)+rect(x,y,w,h,N,L,12)+line(x,y+80,x+w,y+80,L,'')
    body+=txt('elfrontend.com',x+35,y+53,36,L)
    if loaded:
        body+=rect(x+35,y+130,30,225,P)+txt('EL FRONTEND',x+95,y+185,65,W,weight=800)
        body+=txt('La web ya está aquí.',x+95,y+260,40,W)
        for i in range(3):body+=rect(x+95,y+310+i*26,w-170-i*65,7,L)
    return body

def packet(x,y,label,cls='',fill=P):
    return f'<g class="packet {cls}">'+rect(x,y,96,80,fill,L,4)+txt(str(label),x+48,y+55,46,W,'middle',weight=800)+'</g>'

def network(routes=False):
    pts=[(90,300),(300,100),(300,475),(570,130),(570,460),(810,300)]
    edges=[(0,1),(0,2),(1,3),(2,4),(1,4),(3,5),(4,5),(3,4)]
    b=''.join(line(*pts[a],*pts[c],M,'netline',4) for a,c in edges)
    for i,(x,y) in enumerate(pts):
        if i in [0,5]:
            b+=f'<g class="node">'+rect(x-70,130,140,340,T,L,8)+txt('TÚ' if i==0 else 'WEB',x,80,34,L,'middle')+'</g>'
        else:
            b+=f'<g class="node">'+rect(x-35,y-28,70,56,T,L,8)+line(x-20,y-8,x+20,y-8,L,'',3)+line(x-20,y+8,x+20,y+8,L,'',3)+'</g>'
    if routes:
        b+=path('M90 300L300 100L570 130L810 210',P,12,'route route-a')
        b+=path('M90 400L300 475L570 460L810 400',L,8,'route route-b')
        b+=packet(42,260,1,'route-p1')+packet(42,360,2,'route-p2',T)
    else:b+=packet(42,260,1,'route-p1')
    return svg(b)

def code(lines, active=0, label='EJEMPLO HTTP/1.1'):
    b='<div class="codebox"><div class="code-label">'+label+'</div>'
    for i,s in enumerate(lines):
        b+=f'<div class="code-row {"active" if i==active else ""}"><span class="line-no">{i+1:02}</span><span class="code-type">{html.escape(s) if s else "&nbsp;"}</span></div>'
    return b+'</div>'

def add_scene(project, prefix, num, start, end, label, title, sub, visual, note='', js='', progress=-1):
    sid=f'{prefix}{num:02}'
    duration=end-start
    bg=N if num%2 else T
    panel=T if num%2 else N
    title_html=''.join('<span class="mask"><span>'+html.escape(t)+'</span></span>' for t in title)
    title_size=min(124, int(900/(max(map(len,title))*.48)))
    progress_html=''
    if progress>=0:
        names=['IP','DNS','PAQUETES','RUTAS','TCP'] if prefix=='i' else ['MÉTODO','URL','HEADERS','BODY']
        progress_html='<div class="steps">'+''.join(f'<span class="{"selected" if i==progress else ""}">{n}</span>' for i,n in enumerate(names))+'</div>'
    css=FONTS+f'''
*{{box-sizing:border-box}}
#root{{position:absolute;inset:0;container-type:size;overflow:hidden}}
#{sid}-content{{position:absolute;inset:0;background:{bg};overflow:hidden;color:{W};font-family:"Saira",sans-serif}}
#{sid}-content .slant{{position:absolute;width:230px;height:2400px;top:-200px;left:780px;background:{panel};transform:skewX(20deg)}}
#{sid}-content .slant.second{{left:-300px;width:300px;opacity:.65}}
#{sid}-content .eyebrow{{position:absolute;left:90px;top:294px;font:700 32px "Saira Semi Condensed";letter-spacing:5px;color:{L}}}
#{sid}-content .brand{{position:absolute;right:90px;top:298px;font:700 28px "Saira Semi Condensed";letter-spacing:2px;color:{M}}}
#{sid}-content h1{{position:absolute;left:90px;right:75px;top:363px;margin:0;font:800 {title_size}px/.98 "Saira Semi Condensed";letter-spacing:-1.2px}}
#{sid}-content .mask{{display:block;overflow:hidden;padding-bottom:20px;margin-bottom:-20px}}
#{sid}-content .mask>span{{display:block}}
#{sid}-content .subtitle{{position:absolute;left:94px;right:90px;top:656px;margin:0;font-size:40px;line-height:1.25;color:{L}}}
#{sid}-content .visual{{position:absolute;left:90px;top:770px;width:900px;height:600px}}
#{sid}-content .diagram{{display:block;width:900px;height:600px;font-family:"Saira",sans-serif}}
#{sid}-content .note{{position:absolute;left:94px;right:90px;top:1396px;font-size:32px;line-height:1.3;color:{M}}}
#{sid}-content .steps{{position:absolute;left:94px;right:90px;top:1480px;display:flex;gap:34px;font:700 26px "Saira Semi Condensed";letter-spacing:2px;color:{M}}}
#{sid}-content .steps .selected{{color:{L};border-bottom:5px solid {P};padding-bottom:10px}}
#{sid}-content .codebox{{position:absolute;top:15px;left:0;width:900px;padding:32px 30px 42px;background:{panel};border:3px solid {L};border-radius:8px}}
#{sid}-content .code-label{{font:700 27px "Saira Semi Condensed";letter-spacing:3px;color:{L};margin-bottom:34px}}
#{sid}-content .code-row{{font:42px/1.75 "JetBrains Mono",monospace;white-space:pre;display:flex;gap:22px}}
#{sid}-content .code-row.active{{color:{L};background:{bg}}}
#{sid}-content .line-no{{font-size:24px;color:{M};width:38px;flex-shrink:0;line-height:3}}
#{sid}-content .code-type{{display:block;overflow:hidden}}
'''
    head=f'<div class="eyebrow">{label}</div><div class="brand">EL FRONTEND</div><h1>{title_html}</h1><p class="subtitle">{sub}</p>'
    body=f'<div class="slant" data-layout-allow-overflow></div><div class="slant second" data-layout-allow-overflow></div>{head}<div class="visual">{visual}</div><div class="note">{note}</div>{progress_html}'
    basejs=f'''
const tl=gsap.timeline({{paused:true}});
tl.fromTo("#{sid}-content .eyebrow",{{x:15,y:40,opacity:0}},{{x:0,y:0,opacity:1,duration:.4,ease:"expo.out"}},.06);
tl.fromTo("#{sid}-content .mask>span",{{yPercent:120}},{{yPercent:0,duration:.4,stagger:.05,ease:"expo.out"}},.1);
tl.fromTo("#{sid}-content .subtitle",{{x:15,y:40,opacity:0}},{{x:0,y:0,opacity:1,duration:.4,ease:"expo.out"}},.28);
tl.fromTo("#{sid}-content .visual",{{x:20,y:55,opacity:0}},{{x:0,y:0,opacity:1,duration:.6,ease:"expo.out"}},.25);
tl.fromTo("#{sid}-content .note",{{opacity:0}},{{opacity:1,duration:.3,ease:"expo.out"}},.7);
tl.fromTo("#{sid}-content .slant",{{x:24}},{{x:-8,duration:{duration},ease:"none"}},0);
document.querySelectorAll("#{sid}-content .draw").forEach((p,i)=>{{const len=p.getTotalLength();tl.fromTo(p,{{strokeDasharray:len,strokeDashoffset:len}},{{strokeDashoffset:0,duration:.65,ease:"expo.out"}},.6+i*.08);}});
if(document.querySelector("#{sid}-content .code-type")){{tl.fromTo("#{sid}-content .code-type",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.6,stagger:.12,ease:"none"}},.65);}}
'''
    custom=js.replace('$',f'#{sid}-content')
    page=f'''<!doctype html><html lang="es"><body><template><style>{css}</style>
<div id="root" data-composition-id="{sid}" data-duration="{duration}"><div id="{sid}-content">{body}</div></div>
<script>{{{basejs}{custom}
window.__timelines["{sid}"]=tl;}}</script></template></body></html>'''
    name=f'{num:02}-{sid}.html'
    (project/'compositions'/name).write_text(page)
    return dict(id=sid,file=name,start=start,end=end,label=label,title=' '.join(title))

def finish(project, scenes, total, outro):
    timing_path=project/'voice-timing.json'
    timing=json.loads(timing_path.read_text()) if timing_path.exists() else None
    if timing:
        boundaries=timing['scene_starts']+[timing['outro_start']]
        if len(boundaries)!=len(scenes)+1:
            raise ValueError('Voice timing does not match scene count')
        for i,s in enumerate(scenes):
            s['start']=boundaries[i]
            s['end']=boundaries[i+1]
        total=timing['total_duration']
        outro=timing['outro_start']
    mounts=''
    for s in scenes:
        mounts+=f'<div id="{s["id"]}" class="clip" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["file"]}" data-start="{s["start"]}" data-duration="{s["end"]-s["start"]}" data-track-index="1" data-width="1080" data-height="1920"></div>\n'
    mounts+=f'<div id="outro-bg" class="clip" data-composition-id="ef-bg-slants" data-composition-src="assets/brand/blocks/bg-slants.html" data-start="{outro}" data-duration="4" data-track-index="0" data-width="1080" data-height="1920"></div>'
    mounts+=f'<div id="outro-logo" class="clip" data-composition-id="ef-logo-sting" data-composition-src="assets/brand/blocks/logo-sting.html" data-start="{outro}" data-duration="4" data-track-index="2" data-width="1080" data-height="1920"></div>'
    mounts+=f'''<div id="outro-cta" class="clip" data-composition-id="ef-cta-subscribe" data-composition-src="assets/brand/blocks/cta-subscribe.html" data-start="{outro+1.4}" data-duration="2.6" data-track-index="3" data-width="1080" data-height="1920" data-variable-values='{{"label":"Sígueme","done":"Siguiendo"}}'></div>'''
    # Brand cover wipe, with its mid-point exactly on the timed cut.
    wipes=[]
    for t in [s['start'] for s in scenes[1:]]+[outro]:
        wipes.append(f'tl.fromTo("#wipe-inner",{{x:-2400}},{{x:2400,duration:.9,ease:"power4.inOut",immediateRender:false}},{t-.45});')
    audio=project/'assets/vo/narracion.mp3'
    if audio.exists():
        audio_duration=timing['audio_duration'] if timing else total
        mounts+=f'<audio id="narracion" src="assets/vo/narracion.mp3" data-start="0" data-duration="{audio_duration}" data-track-index="10" data-volume="1"></audio>'
    page=f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=1080,height=1920">
<script src="assets/gsap.min.js"></script><style>{FONTS}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{margin:0;overflow:hidden;background:{N}}}
#root{{position:relative;width:100%;height:100%;overflow:hidden;background:{N}}}.clip{{position:absolute;inset:0;width:100%;height:100%}}
#wipe{{position:absolute;inset:0;pointer-events:none;z-index:50;overflow:hidden}}#wipe-inner{{position:absolute;left:-360px;top:-600px;width:1800px;height:3120px;background:{P};transform:skewX(20deg)}}
/* Keep the existing CTA in the stricter Instagram safe area. */
#outro-cta #ef-cta-wrap{{top:68%}}#outro-cta #ef-btn{{left:-390px;width:780px;height:130px}}#outro-cta #ef-btn-face,#outro-cta #ef-btn-done{{font-size:56px}}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
{mounts}<div id="wipe"><div id="wipe-inner" data-layout-allow-overflow></div></div></div>
<script>{{const tl=gsap.timeline({{paused:true}});gsap.set("#wipe-inner",{{x:-2400}});{''.join(wipes)}window.__timelines["main"]=tl;}}</script></body></html>'''
    (project/'index.html').write_text(page)
    (project/'scene-plan.json').write_text(json.dumps(dict(total=total,outro=outro,scenes=scenes,audio='assets/vo/narracion.mp3' if audio.exists() else None),ensure_ascii=False,indent=2)+'\n')

def internet():
    d=ROOT/'videos/reel-como-funciona-internet';(d/'compositions').mkdir(exist_ok=True)
    scenes=[]
    def S(a,b,label,title,sub,visual,note='',js='',progress=-1):
        scenes.append(add_scene(d,'i',len(scenes)+1,a,b,label,title,sub,visual,note,js,progress))
    S(0,4,'ASÍ FUNCIONA INTERNET',['¿Cómo llega','una web?'],'De tu navegador al otro lado de la red.',
      svg(browser()+rect(80,220,640,90,T)+txt('elfrontend.com',110,280,48,L)+rect(650,350,140,100,P)+txt('↵',720,420,65,W,'middle')+packet(340,390,1,'sent')),
      'Un viaje que empieza al pulsar Enter.',
      'tl.fromTo("$ .sent",{x:0,y:0},{x:280,y:-100,duration:.8,ease:"power4.inOut"},1.4);')
    nodes=[(150,130,'CASA'),(700,130,'MÓVIL'),(450,430,'SERVIDOR')]
    b=''.join(line(*nodes[i][:2],*nodes[(i+1)%3][:2],L,'draw',6) for i in range(3))
    for x,y,t in nodes:b+=f'<g class="node">'+rect(x-100,y-60,200,120,T,L,10)+txt(t,x,y+15,35,W,'middle')+'</g>'
    b+=txt('INTERNET',450,285,74,W,'middle',weight=800)
    S(4,9,'LA IDEA PRINCIPAL',['Una red','de redes.'],'Millones de conexiones, un mismo sistema.',svg(b),
      'Dispositivos y redes que se comunican.',
      'tl.fromTo("$ .node",{x:20,y:55,opacity:0},{x:0,y:0,opacity:1,duration:.4,stagger:.14,ease:"expo.out"},.5);')
    b=path('M70 180H830',L,10)+path('M70 360H830',L,10)+txt('CABLES',70,120,40,L)+txt('FIBRA',70,310,40,L)
    b+=path('M260 520Q450 350 640 520',L,7)+path('M330 520Q450 420 570 520',W,5)+txt('ANTENAS',660,535,36,L)+packet(110,140,1,'signal')
    S(9,14,'LA INFRAESTRUCTURA',['Conexiones','de verdad.'],'Cables, fibra y antenas.',svg(b),'Internet tiene una infraestructura física.',
      'tl.fromTo("$ .signal",{x:0},{x:580,duration:2.4,ease:"power4.inOut"},.8);')
    b=rect(230,20,440,300,T,L,12)+rect(275,60,350,200,N)+line(450,320,450,370,L)+line(320,370,580,370,L)
    b+=f'<g class="ip">'+play_card(85,410,730,135,N)+txt('203.0.113.7',450,500,75,W,'middle',weight=800)+'</g>'
    S(14,19,'PASO 1 · IP',['Necesitas una','dirección.'],'IP: la dirección en la red.',svg(b),'IP ilustrativa · rango reservado para documentación.',
      'tl.fromTo("$ .ip",{scale:.6,opacity:0,transformOrigin:"50% 50%"},{scale:1,opacity:1,duration:.4,ease:"back.out(1.7)"},1);',0)
    b=rect(30,20,820,140,T,L,8)+txt('elfrontend.com',440,110,65,W,'middle')+path('M440 180V320',L,8)+txt('DNS',510,270,40,L)
    b+=f'<g class="answer">'+play_card(30,360,820,150)+txt('203.0.113.7',440,460,76,W,'middle',weight=800)+'</g>'
    S(19,24,'PASO 2 · DNS',['Del nombre','a la IP.'],'DNS encuentra la dirección asociada.',svg(b),'Ejemplo · no es la dirección real de elfrontend.com.',
      'tl.fromTo("$ .answer",{x:20,y:55,opacity:0},{x:0,y:0,opacity:1,duration:.5,ease:"expo.out"},1.4);',1)
    b=rect(100,20,700,150,T,L,8)+txt('TU MENSAJE',450,115,62,W,'middle',weight=800)
    b+=path('M450 190V270M140 270H760',L,6)
    for i in range(6):b+=packet(65+i*135,360,i+1,f'p{i}')
    S(24,29,'PASO 3 · PAQUETES',['Un mensaje.','Muchas piezas.'],'Los datos se dividen para viajar.',svg(b),'Seis paquetes: ejemplo ilustrativo.',
      'tl.fromTo("$ .packet",{y:-120,opacity:0},{y:0,opacity:1,duration:.6,stagger:.12,ease:"expo.out"},1);',2)
    b=rect(60,40,780,470,T,L,8)+txt('PAQUETE 01',100,115,46,L)+line(100,155,800,155,L)
    b+=txt('ORIGEN',100,240,34,L)+txt('Tu dispositivo',100,300,58,W)+txt('DESTINO',100,395,34,L)+txt('El servidor',100,455,58,W)
    S(29,34,'PASO 3 · PAQUETES',['Cada pieza','sabe adónde va.'],'Información de origen y destino.',svg(b),'Representación simplificada de un paquete.',progress=2)
    S(34,39,'PASO 4 · RUTAS',['De red','en red.'],'Los routers pasan el paquete al siguiente salto.',network(),
      'Routers y distancias ilustrativos.',
      'tl.fromTo("$ .route-p1",{x:0,y:0},{x:210,y:-200,duration:.6,ease:"power4.inOut"},1);tl.to("$ .route-p1",{x:480,y:-170,duration:.7,ease:"power4.inOut"},1.8);tl.to("$ .route-p1",{x:720,y:-90,duration:.6,ease:"power4.inOut"},2.7);',3)
    S(39,44,'PASO 4 · RUTAS',['El camino','puede cambiar.'],'Los paquetes pueden seguir rutas distintas.',network(True),
      'Dos rutas posibles en una red de ejemplo.',
      'tl.fromTo("$ .route",{strokeDasharray:1200,strokeDashoffset:1200},{strokeDashoffset:0,duration:1.6,stagger:.3,ease:"none"},.6);tl.to("$ .route-p1",{x:210,y:-200,duration:.5,ease:"power4.inOut"},1);tl.to("$ .route-p1",{x:480,y:-170,duration:.6,ease:"power4.inOut"},1.6);tl.to("$ .route-p1",{x:720,y:-90,duration:.6,ease:"power4.inOut"},2.3);tl.to("$ .route-p2",{x:210,y:75,duration:.5,ease:"power4.inOut"},1.4);tl.to("$ .route-p2",{x:480,y:60,duration:.6,ease:"power4.inOut"},2);tl.to("$ .route-p2",{x:720,y:0,duration:.6,ease:"power4.inOut"},2.7);',3)
    b=path('M0 150Q100 115 200 150T400 150T600 150T900 150',L,5)+txt('OCÉANO',450,90,36,L,'middle')
    b+=path('M0 440L120 470L260 450L400 490L540 460L700 480L900 430',M,5)+path('M0 330C240 290 530 390 900 330',P,16,'cable')
    b+=packet(350,295,1,'undersea')+txt('FIBRA SUBMARINA',450,570,42,W,'middle')
    S(44,49,'BAJO EL MAR',['También cruza','océanos.'],'Parte del viaje ocurre por cables submarinos.',svg(b),'Esquema de infraestructura, no un mapa real.',
      'tl.fromTo("$ .undersea",{x:-350},{x:380,duration:3,ease:"none"},.6);',3)
    b=''
    for i,n in enumerate([3,1,5,2,6]):b+=packet(60+i*155,130,n,f'order{n}',T)
    for i in range(6):b+=rect(50+i*135,370,96,80,'none',L,4)
    b+=txt('FALTA EL 4',450,550,48,L,'middle')
    js=''
    for i,n in enumerate([3,1,5,2,6]):js+=f'tl.to("$ .order{n}",{{x:{50+(n-1)*135-(60+i*155)},y:240,duration:.7,ease:"power4.inOut"}},{.9+i*.25});'
    S(49,54,'PASO 5 · TCP',['Llegan fuera','de orden.'],'TCP mantiene los datos en orden.',svg(b),'Ejemplo de una comunicación que usa TCP.',js,4)
    b=''.join(packet(50+i*135,230,i+1,'missing' if i==3 else '',P if i==3 else T) for i in range(6))
    b+=txt('¿4?',450,110,84,L,'middle',cls='ask',weight=800)+txt('MENSAJE COMPLETO',450,490,54,W,'middle',cls='complete')
    S(54,59,'PASO 5 · TCP',['Si falta una,','se recupera.'],'La pieza que faltaba vuelve a llegar.',svg(b),'Ejemplo con TCP · datos completos y ordenados.',
      'tl.fromTo("$ .missing",{x:100,y:-220,opacity:0},{x:0,y:0,opacity:1,duration:.8,ease:"power4.inOut"},1.1);tl.to("$ .ask",{opacity:0,duration:.2},1.3);tl.fromTo("$ .complete",{opacity:0},{opacity:1,duration:.4,ease:"expo.out"},2);',4)
    S(59,62,'ASÍ FUNCIONA INTERNET',['La página','ya está aquí.'],'Nombre → IP → paquetes → destino.',svg(browser(40,30,820,500,True)),
      'El navegador construye la página con los datos recibidos.',js='')
    finish(d,scenes,66,62)

def http():
    d=ROOT/'videos/reel-que-es-un-request-http';(d/'compositions').mkdir(exist_ok=True)
    scenes=[]
    def S(a,b,label,title,sub,visual,note='',js='',progress=-1):
        scenes.append(add_scene(d,'h',len(scenes)+1,a,b,label,title,sub,visual,note,js,progress))
    def conversation(response=False):
        b=rect(20,150,260,240,T,L,8)+rect(620,150,260,240,T,L,8)
        b+=txt('NAVEGADOR',150,450,34,W,'middle')+txt('SERVIDOR',750,450,34,W,'middle')
        b+=path('M290 220H600',P,9)+txt('REQUEST',450,180,36,L,'middle')
        if response:b+=path('M600 340H290',L,6)+txt('RESPONSE',450,395,34,L,'middle')
        b+=packet(300,240,'→','message')
        return svg(b)
    S(0,4,'¿QUÉ ES HTTP?',['Tu navegador','envía un mensaje.'],'Cada vez que pide una página.',conversation(),
      'Ese mensaje se llama request HTTP.',
      'tl.fromTo("$ .message",{x:-100,y:-40},{x:220,y:-40,duration:1.2,ease:"power4.inOut"},.8);')
    S(4,9,'PETICIÓN Y RESPUESTA',['Tú pides.','El servidor responde.'],'Request → response.',conversation(True),'Una conversación entre cliente y servidor.',
      'tl.fromTo("$ .message",{x:-100,y:-80},{x:220,y:-80,duration:.9,ease:"power4.inOut"},.8);tl.to("$ .message",{x:-100,y:60,duration:1,ease:"power4.inOut"},2.2);')
    S(9,14,'1 · MÉTODO',['¿Qué quieres','hacer?'],'El verbo de la petición.',code(['GET /usuarios HTTP/1.1','Host: api.example.com','Accept: application/json'],0),
      'Ejemplo HTTP/1.1 · petición GET sin body.',progress=0)
    b=rect(0,40,900,190,T,L,8)+txt('GET',70,150,90,L,cls='get',weight=800)+txt('PEDIR DATOS',350,150,44,W)
    b+=rect(0,300,900,190,T,L,8)+txt('POST',70,410,90,L,cls='post',weight=800)+txt('ENVIAR DATOS',350,410,44,W)
    S(14,19,'1 · MÉTODO',['Pedir.','Enviar.'],'El método expresa la operación.',svg(b),'El comportamiento concreto lo define el servidor.',
      'tl.fromTo("$ .get",{x:15,y:40,opacity:0},{x:0,y:0,opacity:1,duration:.4,ease:"expo.out"},.5);tl.fromTo("$ .post",{x:15,y:40,opacity:0},{x:0,y:0,opacity:1,duration:.4,ease:"expo.out"},1.8);',0)
    b=rect(0,40,900,190,T,L,8)+txt('PUT',70,150,90,L,weight=800)+txt('REEMPLAZAR',350,150,44,W)
    b+=rect(0,300,900,190,T,L,8)+txt('DELETE',50,410,74,L,weight=800)+txt('BORRAR',450,410,44,W)
    S(19,23,'1 · MÉTODO',['Reemplazar.','Borrar.'],'Otras operaciones sobre el recurso.',svg(b),'PUT representa reemplazo; no actualización parcial.',progress=0)
    b=rect(0,40,900,200,T,L,8)+txt('https://api.example.com',40,125,52,W)+txt('/usuarios',40,205,58,L,weight=800)
    b+=line(300,260,160,390,L)+txt('SERVIDOR',20,460,40,W)+line(580,260,660,390,L)+txt('RECURSO',590,460,40,L)
    S(23,28,'2 · URL',['¿A qué recurso','le hablas?'],'Una dirección para tu petición.',svg(b),'example.com es un dominio reservado para ejemplos.',progress=1)
    S(28,33,'3 · HEADERS',['Información','extra.'],'Por ejemplo, el formato que aceptas.',code(['GET /usuarios HTTP/1.1','Host: api.example.com','Accept: application/json'],2),
      'Accept indica el tipo de respuesta que aceptas.',progress=2)
    S(33,38,'4 · BODY',['Los datos','que envías.'],'Un formulario, por ejemplo.',code(['POST /usuarios HTTP/1.1','Host: api.example.com','Content-Type: application/json','','{ "nombre": "Ana" }'],4),
      'El body es opcional: no todas las peticiones lo necesitan.',progress=3)
    S(38,42,'LA PETICIÓN COMPLETA',['Un mensaje,','varias partes.'],'Método · URL · headers · body opcional.',code(['POST /usuarios HTTP/1.1','Host: api.example.com','Content-Type: application/json','','{ "nombre": "Ana" }'],0),
      'Ejemplo ilustrativo de envío de datos.',progress=3)
    S(42,47,'LA RESPUESTA',['El servidor','contesta.'],'Un código indica el resultado.',code(['HTTP/1.1 200 OK','Content-Type: application/json','','[ { "nombre": "Ana" } ]'],0,'EJEMPLO: GET /usuarios'),
      '200 OK · la petición tuvo éxito.')
    b=rect(0,30,900,200,T,L,8)+txt('404',50,160,112,L,weight=800)+txt('NO ENCONTRADO',330,150,44,W)
    b+=rect(0,300,900,220,T,L,8)+txt('500',50,440,112,L,weight=800)+txt('ERROR DEL',330,400,44,W)+txt('SERVIDOR',330,465,44,W)
    S(47,52,'CÓDIGOS DE ESTADO',['No siempre','sale bien.'],'El código también explica errores.',svg(b),'Distintos resultados para distintas peticiones.')
    b=rect(0,20,900,540,T,L,8)+txt('HTML',50,110,72,L,weight=800)+txt('<h1>Hola</h1>',330,110,46,W)
    b+=line(40,165,860,165,L,'')+txt('JSON',50,275,72,L,weight=800)+txt('{ "ok": true }',330,275,46,W)
    b+=line(40,330,860,330,L,'')+txt('IMAGEN',50,440,60,L,weight=800)+path('M580 480V380H800V480Z M600 450L660 400L710 440L750 410L790 465',W,5)
    S(52,57,'EL CONTENIDO',['Y también,','los datos.'],'La respuesta puede devolver contenido.',svg(b),'HTML, JSON e imágenes son algunos ejemplos.')
    b=rect(20,170,860,300,T,L,8)+rect(295,170,310,300,P)+path('M360 285V225C360 110 540 110 540 225V285',W,16)
    b+=rect(345,280,210,140,P,W,8)+txt('HTTPS',450,550,76,W,'middle',weight=800)
    S(57,61,'HTTPS',['Contenido','cifrado en tránsito.'],'Entre el cliente y el servidor.',svg(b),'El cifrado protege el contenido durante el viaje.',
      '')
    b=rect(0,0,900,580,T,L,8)+txt('NETWORK',40,65,34,L)
    for i,(name,typ) in enumerate([('index.html','DOCUMENT'),('styles.css','CSS'),('app.js','SCRIPT'),('portada.jpg','IMAGEN')]):
        y=160+i*110;b+=f'<g class="request-row">'+txt(name,40,y,44,W)+txt(typ,840,y,30,L,'end')+line(40,y+28,860,y+28,M,'',2)+'</g>'
    S(61,64,'UNA PÁGINA · MUCHOS RECURSOS',['Una web.','Muchos requests.'],'Documento, estilos, scripts e imágenes.',svg(b),'Cada recurso puede requerir su propia petición.',
      'tl.fromTo("$ .request-row",{x:15,y:40,opacity:0},{x:0,y:0,opacity:1,duration:.35,stagger:.2,ease:"expo.out"},.5);')
    S(64,66,'ASÍ FUNCIONA HTTP',['Petición.','Respuesta.'],'El navegador pide. El servidor contesta.',conversation(True),'Sígueme para entender cómo funciona la web.')
    finish(d,scenes,70,66)

if __name__=='__main__':
    internet();http()
    for slug in ['reel-como-funciona-internet','reel-que-es-un-request-http']:
        d=ROOT/'videos'/slug
        print(slug, 'built',len(json.loads((d/'scene-plan.json').read_text())['scenes']),'scenes')
