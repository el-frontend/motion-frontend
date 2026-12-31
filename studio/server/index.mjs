import {createServer} from 'node:http';
import {createReadStream} from 'node:fs';
import {stat,readFile} from 'node:fs/promises';
import {resolve,join,extname} from 'node:path';
import {createStore,safePath,validateId} from './store.mjs';
import {createJobs} from './jobs.mjs';
import {createReelLibrary} from './reels.mjs';
import {createCompanionBridge} from './companion.mjs';
import {createPreviewHtml,writeComposition} from '../shared/render.mjs';
const problem=(message,status=400)=>Object.assign(new Error(message),{status});
const TYPES={'.mp4':'video/mp4','.mp3':'audio/mpeg','.wav':'audio/wav','.m4a':'audio/mp4','.aac':'audio/aac','.ogg':'audio/ogg','.flac':'audio/flac','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.svg':'image/svg+xml','.ttf':'font/ttf','.woff2':'font/woff2','.woff':'font/woff','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.html':'text/html; charset=utf-8'};
const json=(res,status,data)=>{res.writeHead(status,{'content-type':'application/json; charset=utf-8','cache-control':'no-store'});res.end(JSON.stringify(data));};
const local=host=>['127.0.0.1','localhost','[::1]'].includes(host);
function checkOrigin(req){
 let host;try{host=new URL('http://'+req.headers.host).hostname;}catch{throw problem('Host inválido.',403);}
 if(!local(host))throw problem('El estudio solo acepta conexiones locales.',403);
 if(req.headers.origin){let origin;try{origin=new URL(req.headers.origin);}catch{throw problem('Origen inválido.',403);}if(origin.protocol!=='http:'||!local(origin.hostname))throw problem('Origen no autorizado.',403);}
 if(req.headers['sec-fetch-site']==='cross-site')throw problem('Origen no autorizado.',403);
}
async function body(req){
 if(!/^application\/json(?:;|$)/i.test(req.headers['content-type']||''))throw problem('Usa contenido JSON para esta acción.',415);
 const chunks=[];let size=0;for await(const chunk of req){size+=chunk.length;if(size>142000000)throw problem('La petición supera el límite de 100 MB de audio.',413);chunks.push(chunk);}
 try{const data=JSON.parse(Buffer.concat(chunks).toString());if(!data||typeof data!=='object'||Array.isArray(data))throw new Error();return data;}catch{throw problem('JSON inválido.');}
}
async function sendFile(req,res,file,type=TYPES[extname(file).toLowerCase()]){
 let info;try{info=await stat(file);}catch(e){if(e.code==='ENOENT')throw problem('Archivo no encontrado.',404);throw e;}
 if(!info.isFile())throw problem('Archivo no encontrado.',404);
 if(!type)throw problem('Tipo de archivo no disponible.',403);
 const headers={'content-type':type,'accept-ranges':'bytes','cache-control':'no-cache','x-content-type-options':'nosniff'};
 let start=0,end=info.size-1,status=200;
 if(req.headers.range){const match=/^bytes=(\d*)-(\d*)$/.exec(req.headers.range);if(!match||(!match[1]&&!match[2])){res.writeHead(416,{'content-range':`bytes */${info.size}`});res.end();return;}
  if(!match[1])start=Math.max(0,info.size-Number(match[2]));else start=Number(match[1]);
  if(match[1]&&match[2])end=Math.min(end,Number(match[2]));
  if(!Number.isSafeInteger(start)||!Number.isSafeInteger(end)||start>end||start>=info.size){res.writeHead(416,{'content-range':`bytes */${info.size}`});res.end();return;}
  status=206;headers['content-range']=`bytes ${start}-${end}/${info.size}`;
 }
 headers['content-length']=Math.max(0,end-start+1);res.writeHead(status,headers);if(req.method==='HEAD'||info.size===0){res.end();return;}
 const stream=createReadStream(file,{start,end});stream.on('error',()=>res.destroy());res.on('close',()=>stream.destroy());stream.pipe(res);
}
function previewInput(input){
 validateId(input.projectId);if(!input.episode||!Array.isArray(input.episode.scenes)||!input.episode.scenes.length||input.episode.scenes.length>100)throw problem('Selecciona un episodio editable.');
 if(input.episode.scenes.some(s=>!s||!Number.isFinite(s.duration)||s.duration<=0||s.duration>7200))throw problem('Las escenas necesitan una duración válida.');
 if(!Array.isArray(input.captions)||input.captions.length>5000)throw problem('Captions inválidos.');
 if(input.styleId!==null&&input.styleId!==undefined&&!['noticias-liquid-glass','noticias-elfrontend-web','noticias-modern-editorial','el-frontend'].includes(input.styleId))throw problem('Estilo no disponible.');
 return input;
}
export function createStudioServer({root=resolve(import.meta.dirname,'../..'),store=createStore(root),bridge,voice,jobs}={}){
 const reels=createReelLibrary(root);
 const viewers=new Set(),observed=new Map();let closed=false,polling=false;
 const emit=event=>{const message=`data: ${JSON.stringify(event)}\n\n`;for(const res of viewers)res.write(message);};
 bridge??=createCompanionBridge({root,store,onEvent:emit});
 const companionMode=bridge.mode==='companion';
 async function observe(id){const p=await store.getProject(id);observed.set(id,{revision:p.revision,requests:null});return p;}
 const watch=setInterval(async()=>{if(closed||polling)return;polling=true;try{for(const[id,before]of observed){try{const p=await store.getProject(id);if(p.revision!==before.revision){before.revision=p.revision;emit({type:'project',projectId:id});}if(companionMode){const chat=await bridge.get(id),signature=JSON.stringify(chat.messages.map(m=>[m.id,m.status]));if(before.requests!==null&&before.requests!==signature)emit({type:'chat',projectId:id});before.requests=signature;}}catch{}}}finally{polling=false;}},1400);watch.unref();
 let voicePromise;async function voiceService(){if(voice)return voice;return voicePromise??=(import('./voice.mjs').then(({createVoiceService})=>voice=createVoiceService({root,store})));}
 jobs??=createJobs({root,store,onEvent:emit,prepareProject:async project=>{await writeComposition({root,projectDir:await safePath(root,'videos',project.id),episode:project.episode,captions:project.captions,styleId:project.styleId});},generateVoice:async(...args)=>(await voiceService()).generateVoice(...args)});
 const server=createServer(async(req,res)=>{
 try{
  checkOrigin(req);res.setHeader('x-content-type-options','nosniff');res.setHeader('referrer-policy','no-referrer');
  const decoded=decodeURIComponent(req.url.split('?')[0]);if(decoded.includes('\\')||decoded.split('/').some(p=>p==='..'||p==='.')||decoded.includes('\0'))throw problem('Ruta inválida.');
  const parts=decoded.split('/').filter(Boolean),method=req.method;
  if(parts[0]==='api' && parts[1]==='reels'){
   if(parts.length===2 && method==='GET'){json(res,200,await reels.list());return;}
   if(parts.length===3 && method==='PUT'){json(res,200,await reels.save(parts[2],await body(req)));return;}
   if(parts.length===4 && ['GET','HEAD'].includes(method)){
    await sendFile(req,res,await reels.media(parts[2],parts[3]));return;
   }
   throw problem('Ruta de reels no disponible.',404);
  }
  if(parts[0]==='files'&&(method==='GET'||method==='HEAD')){
   let file;const [,kind,id,...rest]=parts;
   if(kind==='runtime'&&id==='gsap.min.js'&&rest.length===0)file=await safePath(root,'videos','noticias-ia-2026-11-16','assets','vendor','gsap.min.js');
   else if(kind==='out'&&id&&rest.length===0&&!id.startsWith('.'))file=await safePath(await safePath(root,'out'),id);
   else if(['videos','styles'].includes(kind)&&id&&rest.length){validateId(id);if(rest.some(s=>s.startsWith('.'))&&!(kind==='videos'&&(rest[0]==='.thumbnails'||(rest[0]==='.hyperframes'&&rest[1]==='artifacts'&&rest[2]==='snapshots'))))throw problem('Archivo privado.',403);file=await safePath(await safePath(root,kind,id),...rest);}
   else throw problem('Archivo no disponible.',404);
   let downloadType;
   if(kind==='videos' && /^edc-\d{3,}-/.test(id) && rest.length===1 && rest[0]==='subtitulos.srt')
    downloadType='application/x-subrip; charset=utf-8';
   if(kind==='out' && /^Encuentro-\d{4}-reels-\d+\.zip$/.test(id)) downloadType='application/zip';
   await sendFile(req,res,file,downloadType);return;
  }
  if(parts[0]!=='api')throw problem('Ruta no encontrada.',404);
  if(parts[1]==='companion'&&parts.length===2&&method==='GET'){json(res,200,await bridge.status());return;}
  if(parts[1]==='companion'&&parts[2]==='context'&&parts.length===3&&method==='GET'&&companionMode){json(res,200,{context:await bridge.readContext()});return;}
  if(parts[1]==='events'&&parts.length===2&&method==='GET'){
   res.writeHead(200,{'content-type':'text/event-stream','cache-control':'no-cache','connection':'keep-alive','x-accel-buffering':'no'});res.write(': conectado\n\n');viewers.add(res);req.on('close',()=>viewers.delete(res));return;
  }
  if(['settings','status'].includes(parts[1])&&parts.length===2){
   if(companionMode){if(method!=='GET')throw problem('Las conexiones de este editor se gestionan desde el chat de Codex.',405);const connection=await bridge.status();json(res,200,{...connection,codex:connection,local:true,voiceProvider:'chat',keyRequired:false,voiceId:'LqnEYgJLHSN1Z5tioaXr',voiceModel:'eleven_v4'});return;}
   if(method==='GET'){const [settings,codex]=await Promise.all([(await voiceService()).getSettings(),bridge.status()]);json(res,200,{...settings,codex,local:true});return;}
   if(parts[1]==='settings'&&method==='PUT'){const settings=await(await voiceService()).updateSettings(await body(req));json(res,200,{...settings,codex:await bridge.status()});return;}
  }
  if(parts[1]==='preview'&&parts.length===2&&method==='POST'){
   const input=previewInput(await body(req));await store.getProject(input.projectId);json(res,200,{html:createPreviewHtml(input)});return;
  }
  if(parts[1]==='styles'&&parts.length===2&&method==='GET'){json(res,200,{styles:await store.listStyles()});return;}
  if(parts[1]==='jobs'&&parts[2]){
   if(parts.length===3&&method==='GET'){json(res,200,jobs.get(parts[2]));return;}
   if(parts.length===4&&parts[3]==='cancel'&&method==='POST'){await body(req);json(res,200,jobs.cancel(parts[2]));return;}
  }
  if(parts[1]==='projects'){
   if(parts.length===2){
    if(method==='GET'){json(res,200,{projects:await store.listProjects()});return;}
    if(method==='POST'){const project=await store.createProject(await body(req));emit({type:'project',projectId:project.id});json(res,201,project);return;}
   }
   const id=validateId(parts[2]);
   if(parts.length===3){
    if(method==='GET'){json(res,200,await observe(id));return;}
    if(method==='PUT'){const saved=await store.saveProject(id,await body(req));emit({type:'project',projectId:id});json(res,200,saved);return;}
   }
   if(parts.length===4&&parts[3]==='preview'&&method==='GET'){const p=await store.getProject(id);const html=createPreviewHtml(previewInput({projectId:id,episode:p.episode,captions:p.captions,styleId:p.styleId}));res.writeHead(200,{'content-type':'text/html; charset=utf-8','cache-control':'no-store'});res.end(html);return;}
   if(parts.length===4&&parts[3]==='jobs'&&method==='POST'){await observe(id);const input=await body(req);if(companionMode&&input.type==='voice')throw problem('Pide la voz desde Este chat; se utiliza la conexión de ElevenLabs existente.',422);json(res,202,jobs.start(id,input.type,{sceneIndex:input.sceneIndex}));return;}
   if(parts.length===5&&parts[3]==='companion'&&method==='POST'){
    if(!companionMode)throw problem('El modo acompañante no está disponible.',503);await observe(id);const input=await body(req);
    if(parts[4]==='context'){json(res,200,await bridge.saveContext(id,input));return;}
    if(parts[4]==='voice'){json(res,202,await bridge.requestVoice(id,input));return;}
   }
   if(parts.length===6&&parts[3]==='companion'&&parts[4]==='requests'&&method==='POST'&&companionMode){const input=await body(req);json(res,200,await bridge.markRequest(id,parts[5],input.status,input.note));return;}
   if(parts[3]==='history'){
    if(parts.length===4&&method==='GET'){json(res,200,{versions:await store.history(id)});return;}
    if(parts.length===6&&parts[5]==='restore'&&method==='POST'){const input=await body(req);const p=await store.restore(id,parts[4],input.baseRevision);emit({type:'project',projectId:id});json(res,200,p);return;}
   }
   if(parts.length===4&&parts[3]==='audio'&&method==='POST'){const p=await store.replaceAudio(id,await body(req));emit({type:'project',projectId:id});json(res,200,p);return;}
   if(parts[3]==='chat'){
    if(parts.length===4&&method==='GET'){json(res,200,await bridge.get(id));return;}
    if(parts.length===4&&method==='POST'){json(res,202,await bridge.send(id,await body(req)));return;}
    if(parts.length===5&&parts[4]==='interrupt'&&method==='POST'){await body(req);json(res,200,await bridge.interrupt(id));return;}
    if(parts.length===5&&parts[4]==='respond'&&method==='POST'){json(res,200,await bridge.respond(id,await body(req)));return;}
   }
  }
  throw problem('Ruta no encontrada.',404);
 }catch(error){if(res.headersSent){res.end();return;}const status=error.status||(['ENOENT','ENOTDIR'].includes(error.code)?404:error instanceof URIError?400:500);json(res,status,{error:status===500?'No se pudo completar la operación local. Revisa la terminal del estudio.':error.message,...(error.current?{current:error.current}:{})});if(status===500)console.error('[Motion Studio]',error.code||error.name,error.message?.replaceAll(root,'<proyecto>'));}
 });
 return {server,store,jobs,bridge,async close(){if(closed)return;closed=true;clearInterval(watch);await jobs.close?.();for(const viewer of viewers)viewer.end();bridge.close();await new Promise((r,e)=>server.close(err=>err&&err.code!=='ERR_SERVER_NOT_RUNNING'?e(err):r()));server.closeAllConnections();}};
}
