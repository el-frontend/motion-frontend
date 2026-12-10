import { constants } from 'node:fs';
import { lstat, mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import { join, relative, resolve, sep } from 'node:path';

const THEMES = { 'noticias-liquid-glass': 'glass', 'noticias-elfrontend-web': 'web', 'noticias-modern-editorial': 'modern', 'el-frontend': 'legacy' };
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' }[c]));
const num = value => Math.round(value * 1000) / 1000;
const lines = values => (Array.isArray(values) ? values : [values]).filter(v => v != null).map(v => `<span class="studio-line"><span>${esc(v)}</span></span>`).join('');
const safePath = value => typeof value === 'string' && /^assets\/[a-zA-Z0-9_./ -]+$/.test(value) && !value.split('/').includes('..') ? value : null;

function model(episode, captions, styleId) {
  if (!Object.hasOwn(THEMES, styleId)) throw new Error(`Estilo desconocido: ${styleId}`);
  if (!episode || !Array.isArray(episode.scenes) || !episode.scenes.length) throw new Error('El episodio necesita escenas.');
  let start = 0;
  const scenes = episode.scenes.map((scene, index) => {
    if (!['intro', 'metric', 'equation', 'diagram', 'alert', 'outro'].includes(scene.kind)) throw new Error(`Tipo de escena desconocido: ${scene.kind}`);
    const duration = Number(scene.duration);
    if (!Number.isFinite(duration) || duration <= 0) throw new Error('Duración de escena inválida.');
    const result = { ...scene, start: num(start), duration, id: `studio-${String(index + 1).padStart(2, '0')}-${scene.kind}`, index };
    const requested = Number(scene.secondAt ?? duration * .55);
    result.secondAt = num(Math.max(.01, Math.min(duration - .01, Number.isFinite(requested) ? requested : duration * .55)));
    result.headlineScale = Math.max(.7, Math.min(1.4, Number(scene.design?.headlineScale) || 1));
    result.headlineFit = THEMES[styleId] === 'modern' && !['intro','outro'].includes(scene.kind) ? Math.min(1,10 / Math.max(1,...(scene.titleLines || []).map(line => String(line).length))) : 1;
    start += duration;
    return result;
  });
  const duration = num(start);
  const cues = (Array.isArray(captions) ? captions : []).map((c, i) => ({ text: c.text, start: Math.max(0, Number(c.start)), end: Math.min(duration, Number(c.end)), id: `studio-caption-${i}` })).filter(c => Number.isFinite(c.start) && Number.isFinite(c.end) && c.end > c.start);
  return { episode, scenes, duration, captions: cues, theme: THEMES[styleId], styleId };
}

function fonts(base, theme) {
  const common = [['Geist', 'Geist-variable.woff2', '100 900'], ['Geist Mono', 'GeistMono-variable.woff2', '100 900']];
  const display = theme === 'legacy' ? [['Saira', 'Saira-variable.woff2', '100 900'], ['Saira Semi Condensed', 'SairaSemiCondensed-800.woff2', '800']] : theme === 'web' ? [['Bricolage Grotesque', 'Bricolage-800.woff2', '800']] : theme === 'modern' ? [['Archivo Black', 'ArchivoBlack-400.woff2', '400']] : [];
  const actual = theme === 'legacy' ? common.map(([name,,weight]) => [name,'Saira-variable.woff2',weight]) : common;
  return [...actual, ...display].map(([name, file, weight]) => `@font-face{font-family:"${name}";font-weight:${weight};src:url("${base}/fonts/${file}") format("woff2");font-display:block}`).join('');
}

const CSS = `
*{box-sizing:border-box;margin:0;padding:0}html,body{width:100%;height:100%;overflow:hidden;background:#131512}
.studio-canvas{position:relative;width:100%;height:100%;overflow:hidden;container-type:size;font-family:Geist,sans-serif;color:var(--fg);background:var(--bg)}
.glass{--bg:#E9EFF7;--fg:#102237;--accent:#2454A0;--muted:#46556B;--surface:rgba(255,255,255,.69);--border:rgba(255,255,255,.96);--display:Geist;--weight:700;--radius:65px}
.web{--bg:#F3F3EF;--fg:#121316;--accent:#A8350E;--muted:#575C66;--surface:#FFFFFF;--border:#DCDCD4;--display:"Bricolage Grotesque";--weight:800;--radius:48px}
.modern{--bg:#111411;--fg:#F2F5EC;--accent:#D6FF62;--muted:#C2CCB8;--surface:#1C221C;--border:#3F4938;--display:"Archivo Black";--weight:400;--radius:0px}
.legacy{--bg:#000000;--fg:#FFFFFF;--accent:#B98CFF;--muted:#AFC3C3;--surface:#002323;--border:#9641FA;--display:"Saira Semi Condensed";--body:Saira;--weight:800;--radius:0px;font-family:var(--body),sans-serif}
.clip,.studio-scene{position:absolute;inset:0}.studio-scene{overflow:hidden}
.studio-header{position:absolute;left:72px;right:72px;top:278px;z-index:20;min-height:116px}
.studio-brand{font-family:"Geist Mono",monospace;font-size:30px;line-height:1.2;letter-spacing:3px;color:var(--accent);max-width:570px;overflow-wrap:anywhere}
.web .studio-brand{font-family:var(--display),sans-serif;font-size:57px;letter-spacing:-3px;color:var(--fg);line-height:1}
.web .studio-brand:after{content:"";display:inline-block;width:17px;height:17px;background:#FF6A3D;border-radius:4px;margin-left:7px}
.legacy .studio-brand,.legacy .studio-date,.legacy .studio-section,.legacy .studio-kicker{font-family:var(--body),sans-serif}
.studio-date{position:absolute;right:0;top:10px;font-family:"Geist Mono",monospace;font-size:25px;color:var(--muted)}
.studio-section{position:absolute;left:0;right:0;top:83px;font-family:"Geist Mono",monospace;font-size:26px;line-height:1.3;letter-spacing:1px;color:var(--muted);display:flex;justify-content:space-between;gap:20px}
.studio-decor{position:absolute;inset:0;pointer-events:none;overflow:hidden}.studio-orb{position:absolute;border-radius:50%;filter:blur(50px);opacity:.9}.studio-orb.a{width:970px;height:970px;left:390px;top:260px;background:#A5C4FF}.studio-orb.b{width:740px;height:740px;left:-320px;top:800px;background:#B9E8D1}.studio-orb.c{width:650px;height:650px;left:390px;top:1290px;background:#C8BAF4}
.studio-orbit{position:absolute;width:650px;height:650px;border:2px solid var(--accent);border-radius:50%;left:740px;top:820px;opacity:.35}.studio-orbit:after{content:"";position:absolute;inset:42px;border:16px dotted var(--accent);border-radius:50%}
.studio-slant{position:absolute;left:850px;top:-200px;width:600px;height:2400px;background:#002323;transform:skewX(20deg)}
.studio-panel{position:absolute;left:72px;right:72px;top:460px;height:805px;background:var(--surface);border:2px solid var(--border);border-radius:var(--radius);overflow:hidden}
.glass .studio-panel{backdrop-filter:blur(32px) saturate(140%);box-shadow:0 38px 90px rgba(39,68,117,.13),inset 0 3px 2px rgba(255,255,255,.96)}
.studio-title{position:absolute;left:58px;right:58px;top:55px;font-family:var(--display),sans-serif;font-size:calc(96px * var(--headline-scale,1));line-height:1.04;font-weight:var(--weight);letter-spacing:-3px;overflow-wrap:anywhere}
.studio-line{display:block;overflow:hidden;padding-bottom:.13em;margin-bottom:-.13em}.studio-line>span{display:block}
.studio-phase{position:absolute;left:58px;right:58px;top:334px;height:425px}
.studio-hero{font-family:var(--display),sans-serif;font-size:250px;line-height:.93;font-weight:var(--weight);letter-spacing:-10px;color:var(--accent);overflow-wrap:anywhere}
.studio-hero.long{font-size:164px;letter-spacing:-5px}.studio-hero-label{font-size:37px;line-height:1.23;margin-top:29px;max-width:780px;overflow-wrap:anywhere}
.studio-kicker{font-family:"Geist Mono",monospace;font-size:27px;line-height:1.3;letter-spacing:1px;color:var(--accent);margin-bottom:23px;overflow-wrap:anywhere}
.studio-second{font-family:var(--display),sans-serif;font-weight:var(--weight);font-size:74px;line-height:1.08;letter-spacing:-2px;overflow-wrap:anywhere}
.studio-detail{font-size:32px;line-height:1.25;color:var(--muted);margin-top:21px;overflow-wrap:anywhere}
.studio-node{font-family:var(--display),sans-serif;font-weight:var(--weight);font-size:54px;line-height:1.1;border:2px solid var(--accent);border-radius:calc(var(--radius) / 2);padding:23px 28px;color:var(--accent);overflow-wrap:anywhere}
.studio-connector{font-size:26px;line-height:1.2;color:var(--muted);padding:24px 0 24px 45px;position:relative;min-height:90px}.studio-connector:before{content:"↓";position:absolute;left:0;top:14px;font-size:49px;color:var(--accent)}
.studio-source{position:absolute;left:84px;right:84px;top:1292px;font-size:26px;line-height:1.3;color:var(--muted);z-index:25;overflow-wrap:anywhere}
.studio-reading{position:absolute;left:84px;right:84px;top:1360px;height:3px;background:var(--border);z-index:25}.studio-progress{height:3px;background:var(--accent);transform-origin:left}
.studio-caption{position:absolute;left:84px;right:84px;top:1390px;min-height:132px;max-height:146px;display:flex;align-items:center;z-index:40;overflow:hidden}.studio-caption p{font-size:42px;line-height:1.22;font-weight:500;overflow-wrap:anywhere;color:var(--fg)}
.studio-intro .studio-title{font-size:calc(150px * var(--headline-scale,1));line-height:.96;top:58px}.studio-count{position:absolute;left:58px;right:58px;top:427px;display:flex;align-items:center;gap:30px;font-size:50px;line-height:1;font-family:var(--display),sans-serif;font-weight:var(--weight)}.studio-count strong{font-size:180px;letter-spacing:-8px;color:var(--accent);font-weight:inherit}.studio-deck{position:absolute;left:58px;right:58px;bottom:50px;font-size:36px;line-height:1.2;color:var(--muted)}
.studio-outro .studio-title{font-size:calc(109px * var(--headline-scale,1));line-height:1.03;top:95px}.studio-outro-mark{position:absolute;left:58px;bottom:140px;font-family:var(--display),sans-serif;font-size:75px;letter-spacing:-3px;color:var(--accent);font-weight:var(--weight)}.studio-outro-note{position:absolute;left:58px;right:58px;bottom:56px;font-size:29px;letter-spacing:1px;color:var(--muted)}
.web .studio-panel{height:358px}.web .studio-phase{top:382px;left:-2px;right:-2px;height:416px;padding:45px 50px;background:var(--surface);border:2px solid var(--border);border-radius:48px;overflow:hidden}.web .studio-panel{overflow:visible}.web .studio-phase-a{background:#FF6A3D;color:#140803;border-color:#FF6A3D}.web .studio-hero{color:#140803;font-size:220px}.web .studio-hero.long{font-size:145px}.web .studio-hero-label{margin-top:18px}.web .studio-node{font-size:46px;padding:17px 26px;border-color:#A8350E}.web .studio-connector{padding-top:15px;padding-bottom:15px;min-height:73px;color:#140803}.web .studio-phase-a:has(.studio-node){padding:24px 46px}.web .studio-intro .studio-panel,.web .studio-outro .studio-panel{height:805px;overflow:hidden}.web .studio-intro .studio-count{left:0;right:0;padding:34px 56px;top:379px;background:#FF6A3D;height:270px;color:#140803}.web .studio-count strong{color:#140803}.web .studio-deck{font-size:32px;bottom:42px}
.modern .studio-panel{left:0;right:0;border:0;background:transparent;overflow:visible}.modern .studio-title{left:72px;right:72px;top:0;background:#D6FF62;color:#111411;padding:35px 0;box-shadow:72px 0 #D6FF62,-72px 0 #D6FF62;font-size:calc(110px * var(--headline-scale,1) * var(--headline-fit,1));letter-spacing:-5px;line-height:1.02}.modern .studio-phase{left:84px;right:84px;top:385px;height:420px}.modern .studio-hero{font-size:275px;color:#F2F5EC}.modern .studio-hero.long{font-size:158px}.modern .studio-hero-label{font-family:"Geist Mono",monospace;font-size:28px;color:var(--accent)}.modern .studio-second{font-size:73px}.modern .studio-intro .studio-title{font-size:calc(155px * var(--headline-scale,1));padding:40px 0}.modern .studio-count{left:84px;top:450px}.modern .studio-deck{left:84px;right:84px}.modern .studio-outro .studio-title{font-size:calc(100px * var(--headline-scale,1));padding:45px 0}.modern .studio-outro-mark,.modern .studio-outro-note{left:84px}
.legacy .studio-panel{border:0;background:transparent;border-radius:0}.legacy .studio-title{font-size:calc(114px * var(--headline-scale,1))}.legacy .studio-hero{color:#9641FA}.legacy .studio-count strong{color:#9641FA}
`;

function decor(theme) {
  if (theme === 'glass') return '<div class="studio-decor" data-layout-ignore><div class="studio-orb a"></div><div class="studio-orb b"></div><div class="studio-orb c"></div></div>';
  if (theme === 'modern') return '<div class="studio-decor" data-layout-ignore><div class="studio-orbit"></div></div>';
  if (theme === 'legacy') return '<div class="studio-decor" data-layout-ignore><div class="studio-slant"></div></div>';
  return '';
}

function sceneHtml(s, m) {
  let content;
  if (s.kind === 'intro') content = `<h1 class="studio-title">${lines(s.titleLines?.length ? s.titleLines : [s.headline || m.episode.series])}</h1><div class="studio-count"><strong>${m.scenes.filter(v => !['intro','outro'].includes(v.kind)).length}</strong><span>NOTICIAS</span></div><p class="studio-deck">${esc(s.deck)}</p>`;
  else if (s.kind === 'outro') content = `<h1 class="studio-title">${lines(s.titleLines?.length ? s.titleLines : s.headline ? [s.headline] : ['Inteligencia','artificial','al día.'])}</h1><div class="studio-outro-mark">${esc(m.episode.series || 'IA AL DÍA')}</div><p class="studio-outro-note">${esc(s.detail || 'FUENTES EN LA DESCRIPCIÓN')}</p>`;
  else {
    const first = s.kind === 'diagram' ? `<div class="studio-node">${esc(s.nodeA)}</div><div class="studio-connector">${esc(s.connector)}</div><div class="studio-node">${esc(s.nodeB)}</div>` : `<div class="studio-hero${String(s.hero ?? '').length > 4 ? ' long' : ''}">${esc(s.hero)}</div><div class="studio-hero-label">${esc(s.heroLabel)}</div>`;
    const second = `<div class="studio-kicker">${esc(s.secondLabel)}</div><div class="studio-second">${lines(s.secondLines)}</div>${s.detail ? `<p class="studio-detail">${esc(s.detail)}</p>` : ''}`;
    content = `<h1 class="studio-title">${lines(s.titleLines)}</h1><div id="${s.id}-a" class="clip" data-start="0" data-duration="${s.secondAt}" data-track-index="2"><div class="studio-phase studio-phase-a">${first}</div></div><div id="${s.id}-b" class="clip" data-start="${s.secondAt}" data-duration="${num(s.duration - s.secondAt)}" data-track-index="2"><div class="studio-phase studio-phase-b">${second}</div></div>`;
  }
  const captions = m.captions.filter(c => c.start < s.start+s.duration && c.end > s.start).map(c => `<div id="${s.id}-${c.id}" class="clip studio-caption" data-start="${num(Math.max(0,c.start-s.start))}" data-duration="${num(Math.min(s.duration,c.end-s.start)-Math.max(0,c.start-s.start))}" data-track-index="${5 + Number(c.id.split('-').at(-1)) % 3}"><p>${esc(c.text)}</p></div>`).join('');
  return `<div id="${s.id}" class="studio-scene studio-${s.kind}" data-kind="${s.kind}" data-composition-id="${s.id}" data-duration="${s.duration}" data-width="1080" data-height="1920" style="--headline-scale:${s.headlineScale};--headline-fit:${s.headlineFit}"><div class="studio-header"><div class="studio-brand">${esc(m.theme === 'web' ? 'elfrontend' : m.episode.series || 'IA AL DÍA')}</div><div class="studio-date">${esc(m.episode.dateLabel)}</div><div class="studio-section"><span>${esc(s.section || '')}</span>${!['intro','outro'].includes(s.kind) ? `<span>${String(s.index).padStart(2,'0')} / ${String(m.scenes.length-2).padStart(2,'0')}</span>` : ''}</div></div><div class="studio-panel">${content}</div>${s.source || s.sourceDate ? `<p class="studio-source">${esc([s.source,s.sourceDate].filter(Boolean).join(' · '))}</p>` : ''}${captions}</div>`;
}

function sceneScript(s, m) {
  const base = `#${s.id}`;
  const enter = m.theme === 'glass' ? '{y:42,scale:.965,opacity:0}' : m.theme === 'modern' ? '{y:60,opacity:0}' : '{y:36,opacity:0}';
  const duration = m.theme === 'glass' ? .9 : m.theme === 'modern' ? .3 : .4;
  const anim = (selector, at) => `tl.fromTo(${JSON.stringify(`${base} ${selector}`)},${enter},{y:0,scale:1,opacity:1,duration:${duration},ease:"${m.theme === 'glass' ? 'power3.out' : 'expo.out'}"},${at});`;
  let code = 'const tl=gsap.timeline({paused:true});';
  code += anim('.studio-title', 0);
  if (s.kind === 'intro') code += anim('.studio-count', .2);
  else if (s.kind === 'outro') code += anim('.studio-outro-mark', .2);
  else code += anim('.studio-phase-a', .12) + anim('.studio-phase-b', s.secondAt);
  return code + `window.__timelines[${JSON.stringify(s.id)}]=tl;`;
}

function overlays(m) {
  return `<div class="studio-reading"><div id="studio-progress" class="studio-progress"></div></div>`;
}
function rootScript(m) {
  const ambient = m.theme === 'glass' ? `tl.fromTo(".studio-orb.a",{x:-55,y:35},{x:25,y:-20,duration:${m.duration},ease:"power2.inOut"},0);tl.fromTo(".studio-orb.b",{x:0,y:0},{x:60,y:-40,duration:${m.duration},ease:"power2.inOut"},0);` : m.theme === 'modern' ? `tl.fromTo(".studio-orbit",{rotation:0},{rotation:24,duration:${m.duration},ease:"none",transformOrigin:"center"},0);` : '';
  return `const tl=gsap.timeline({paused:true});tl.fromTo("#studio-progress",{scaleX:0},{scaleX:1,duration:${m.duration},ease:"none"},0);${ambient}window.__timelines["main"]=tl;`;
}
function themeCss(theme) {
  // Ship only the active theme: unused font names can otherwise make the compiler
  // attempt remote font resolution, even when their selectors never match.
  return CSS.replace(/([^{}]+)\{([^{}]*)\}/g, (rule, selector) => {
    const themes = [...selector.matchAll(/\.(glass|web|modern|legacy)\b/g)].map(match => match[1]);
    return themes.length && !themes.includes(theme) ? '' : rule;
  });
}
function head(m, assetBase, gsap) {
  return `<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(m.episode.series || 'Motion Studio')}</title><script src="${esc(gsap)}"></script><style>${fonts(assetBase,m.theme)}${themeCss(m.theme)}</style></head>`;
}

// Browser inspection belongs only to the editable preview, never exported HTML.
const PREVIEW_LAYOUT = `
let studioLayoutSignature="";
function studioLayout(){
  if(document.fonts.status!=="loaded")return;
  const canvas=document.getElementById("root"),box=canvas.getBoundingClientRect(),scale=box.width/1080;
  if(!scale)return;
  const issues=[],seen=new Set(),walker=document.createTreeWalker(canvas,NodeFilter.SHOW_TEXT);
  function local(rect){return {left:(rect.left-box.left)/scale,top:(rect.top-box.top)/scale,right:(rect.right-box.left)/scale,bottom:(rect.bottom-box.top)/scale};}
  function add(code,text,element,bounds,message){const scene=element.closest(".studio-scene"),sceneId=scene?scene.id:null,key=code+"|"+sceneId+"|"+text;if(seen.has(key)||issues.length>=40)return;seen.add(key);issues.push({code,sceneId,text,selector:element.id?"#"+element.id:"."+String(element.className||"text").trim().split(" ").join("."),bounds:Object.fromEntries(Object.entries(bounds).map(([k,v])=>[k,Math.round(v)])),message:"El texto «"+text.slice(0,65)+"»: "+message});}
  for(let node=walker.nextNode();node;node=walker.nextNode()){
    const element=node.parentElement,text=node.textContent.trim();if(!text||!element||element.closest("[data-layout-ignore],script,style"))continue;
    let visible=true;for(let el=element;el&&el!==canvas.parentElement;el=el.parentElement){const style=getComputedStyle(el);if(style.display==="none"||style.visibility==="hidden"||Number(style.opacity)<.01){visible=false;break;}}if(!visible)continue;
    const range=document.createRange();range.selectNodeContents(node);
    const container=element.closest(".studio-phase,.studio-caption,.studio-panel,.studio-header,.studio-source"),limit=container?local(container.getBoundingClientRect()):null;
    for(const rect of range.getClientRects()){
      if(!rect.width||!rect.height)continue;const bounds=local(rect),lineBox=local(element.getBoundingClientRect()),tol=5;
      // Range rectangles include font ascent/descent beyond CSS line boxes.
      // Restrict their vertical metric padding so large display fonts do not
      // create false reports while wrapped/clipped text remains detectable.
      bounds.top=Math.max(bounds.top,lineBox.top);bounds.bottom=Math.min(bounds.bottom,lineBox.bottom);
      if(bounds.left < -tol||bounds.right>1080+tol||bounds.top < -tol||bounds.bottom>1920+tol)add("canvas-overflow",text,element,bounds,"sale del lienzo.");
      else if(bounds.top<1920*.14-tol||bounds.bottom>1920*.8+tol)add("safe-area-overflow",text,element,bounds,"sale de la zona segura superior/inferior.");
      if(limit&&(bounds.left<limit.left-tol||bounds.right>limit.right+tol||bounds.top<limit.top-tol||bounds.bottom>limit.bottom+tol))add("container-overflow",text,element,bounds,"rebasa su tarjeta o contenedor.");
    }
  }
  const signature=JSON.stringify(issues);if(signature!==studioLayoutSignature){studioLayoutSignature=signature;parent.postMessage({type:"studio:layout",issues,time:studioTime},"*");}
}
`;

/** Preview-only DOM transport. Animation scripts and scene HTML are shared with export. */
export function createPreviewHtml({ episode, captions = [], styleId = 'noticias-elfrontend-web', projectId }) {
  styleId ??= 'el-frontend';
  const m = model(episode, captions, styleId);
  const styleBase = `/files/styles/${encodeURIComponent(styleId)}/assets`;
  const scenes = m.scenes.map(s => `<div class="clip studio-scene-host" data-start="${s.start}" data-duration="${s.duration}" data-track-index="1">${sceneHtml(s,m)}</div>`).join('');
  const scripts = m.scenes.map(s => `{${sceneScript(s,m)}}`).join('') + `{${rootScript(m)}}`;
  const timing = JSON.stringify(m.scenes.map(s => ({ id:s.id, start:s.start, duration:s.duration })));
  return head(m,styleBase,'/files/runtime/gsap.min.js') + `<body><style>body{display:flex;align-items:center;justify-content:center}#studio-viewport{position:relative;flex:none}#root{width:1080px;height:1920px;transform-origin:top left;position:absolute;top:0;left:0}</style><div id="studio-viewport"><div id="root" class="studio-canvas ${m.theme}">${decor(m.theme)}${scenes}${overlays(m)}</div></div><script>window.__timelines={};${scripts}
const studioScenes=${timing};let studioTime=0;${PREVIEW_LAYOUT}
function studioSeek(value){studioTime=Math.max(0,Math.min(${Math.max(0,m.duration-.001)},Number(value)||0));for(const scene of studioScenes){const el=document.getElementById(scene.id);const local=studioTime-scene.start;el.parentElement.style.display=local>=0&&local<scene.duration?"block":"none";window.__timelines[scene.id].seek(Math.max(0,Math.min(scene.duration,local)),false);for(const phase of el.querySelectorAll(".clip[data-start]")){const start=Number(phase.dataset.start);phase.style.display=local>=start&&local<start+Number(phase.dataset.duration)?(phase.classList.contains("studio-caption")?"flex":"block"):"none";}}window.__timelines.main.seek(studioTime,false);studioLayout();}
function studioResize(){const scale=Math.min(innerWidth/1080,innerHeight/1920);const viewport=document.getElementById("studio-viewport");viewport.style.width=1080*scale+"px";viewport.style.height=1920*scale+"px";document.getElementById("root").style.transform="scale("+scale+")";}
addEventListener("message",event=>{if(event.source!==parent)return;const data=event.data||{};if(data.type==="studio:seek"||data.type==="studio:play"){studioSeek(data.time??studioTime);}});new ResizeObserver(studioResize).observe(document.body);studioResize();studioSeek(0);document.fonts.ready.then(()=>{studioLayout();parent.postMessage({type:"studio:ready",duration:${m.duration}},"*");});</script></body></html>`;
}

// Reject every symlink component, including dangling links and links that happen
// to point back inside the boundary. Recursive copies never inherit links.
async function guardPath(boundary, path, tree = false) {
  boundary = resolve(boundary); path = resolve(path);
  const rel = relative(boundary, path);
  if (rel === '..' || rel.startsWith('..'+sep) || resolve(boundary,rel) !== path) throw new Error('Ruta no segura fuera del directorio permitido.');
  const parts = rel ? rel.split(sep) : [];
  let current = boundary, info;
  for (let i=0; i<=parts.length; i++) {
    if (i) current = join(current,parts[i-1]);
    try { info = await lstat(current); }
    catch (error) { if (error.code === 'ENOENT') return false; throw error; }
    if (info.isSymbolicLink()) throw new Error(`Ruta no segura: enlace simbólico (symlink): ${current}`);
    if (i<parts.length && !info.isDirectory()) throw new Error(`Ruta no segura: ${current} no es un directorio.`);
  }
  if (tree && info.isDirectory()) for (const entry of await readdir(path)) await guardPath(boundary,join(path,entry),true);
  return info;
}
async function isFile(boundary, path) { const info=await guardPath(boundary,path); return Boolean(info && info.isFile()); }
async function safeWrite(boundary, path, content) {
  await guardPath(boundary,path);
  await writeFile(path,content,{flag:constants.O_WRONLY|constants.O_CREAT|constants.O_TRUNC|constants.O_NOFOLLOW});
}
async function safeCopy(sourceRoot, source, targetRoot, target) {
  const info = await guardPath(sourceRoot,source);
  if (!info) throw new Error(`Falta el asset local: ${source}`);
  await guardPath(targetRoot,target);
  if (info.isDirectory()) {
    await mkdir(target,{recursive:true});
    for (const entry of await readdir(source)) await safeCopy(sourceRoot,join(source,entry),targetRoot,join(target,entry));
  } else if (info.isFile()) {
    const data = await readFile(source,{flag:constants.O_RDONLY|constants.O_NOFOLLOW});
    await safeWrite(targetRoot,target,data);
  } else throw new Error(`Ruta no segura: tipo de asset no permitido: ${source}`);
}
async function audioHtml(m, projectDir) {
  const master = safePath(m.episode.audioMaster);
  const dirty = m.episode.audioDirty || m.episode.narrationDirty || m.episode.voiceDirty || m.episode.scenes.some(s => s.audioDirty || s.narrationDirty || s.voiceDirty);
  if (master && !dirty && await isFile(projectDir,join(projectDir, master))) return `<audio id="studio-audio-master" src="${esc(master)}" data-start="0" data-duration="${m.duration}" data-track-index="10" data-volume="1"></audio>`;
  const clips = [];
  for (const s of m.scenes) {
    const audio = safePath(s.audio), voiceDuration = Number(s.voiceDuration);
    if (!audio || !(voiceDuration > 0) || !await isFile(projectDir,join(projectDir,audio))) continue;
    const offset = Math.max(0, Number(s.audioOffset) || 0);
    const length = Math.min(voiceDuration, s.duration-offset);
    if (length > 0) clips.push(`<audio id="${s.id}-audio" src="${esc(audio)}" data-start="${num(s.start+offset)}" data-duration="${num(length)}" data-track-index="10" data-volume="1"></audio>`);
  }
  return clips.join('');
}

/** Write only the generated composition, its own scene files and required local style/runtime assets. */
export async function writeComposition({ root, projectDir, episode, captions = [], styleId = 'noticias-elfrontend-web' }) {
  styleId ??= 'el-frontend';
  root = resolve(root); projectDir = resolve(projectDir);
  const m = model(episode, captions, styleId);
  const assetSource = join(root,'styles',styleId,'assets');
  await guardPath(root,assetSource,true);
  // Preflight all output trees before any mutation, including existing fonts,
  // runtime, audio and generated HTML files that a recursive copy could touch.
  for (const path of ['assets','compositions','index.html','timeline.json']) await guardPath(projectDir,join(projectDir,path),true);
  const vendor = [join(root,'videos/noticias-ia-2026-11-16/assets/vendor/gsap.min.js'),join(root,'vendor/gsap.min.js'),join(root,'node_modules/gsap/dist/gsap.min.js')];
  let gsap;
  for (const path of vendor) if (await isFile(root,path)) { gsap=path;break; }
  if (!gsap) throw new Error('Falta la biblioteca GSAP local.');
  await mkdir(join(projectDir,'compositions'), {recursive:true});
  await mkdir(join(projectDir,'assets/vendor'), {recursive:true});
  await safeCopy(root,assetSource,projectDir,join(projectDir,'assets/brand'));
  if (resolve(gsap) !== join(projectDir,'assets/vendor/gsap.min.js')) await safeCopy(root,gsap,projectDir,join(projectDir,'assets/vendor/gsap.min.js'));
  const hosts = [];
  for (const s of m.scenes) {
    const filename = `${s.id}.html`;
    const page = `<!doctype html><html lang="es"><body><template>${sceneHtml(s,m)}<script>${sceneScript(s,m)}</script></template></body></html>`;
    await safeWrite(projectDir,join(projectDir,'compositions',filename),page);
    hosts.push(`<div id="host-${s.id}" class="clip" data-composition-id="${s.id}" data-composition-src="compositions/${filename}" data-start="${s.start}" data-duration="${s.duration}" data-track-index="1" data-width="1080" data-height="1920"></div>`);
  }
  const html = head(m,'assets/brand','assets/vendor/gsap.min.js') + `<body><div id="root" class="studio-canvas ${m.theme}" data-composition-id="main" data-start="0" data-duration="${m.duration}" data-width="1080" data-height="1920">${decor(m.theme)}${hosts.join('')}${overlays(m)}${await audioHtml(m,projectDir)}</div><script>${rootScript(m)}</script></body></html>`;
  await safeWrite(projectDir,join(projectDir,'index.html'),html);
  await safeWrite(projectDir,join(projectDir,'timeline.json'),JSON.stringify({ duration:m.duration,scenes:m.scenes },null,2)+'\n');
  return {duration:m.duration,sceneCount:m.scenes.length,styleId,indexPath:join(projectDir,'index.html')};
}
