import {createHash, randomUUID} from 'node:crypto';
import {mkdir, readFile, writeFile, rename, readdir, lstat, stat, rm, copyFile} from 'node:fs/promises';
import {resolve, join, relative, sep, extname, basename} from 'node:path';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
const execFileAsync=promisify(execFile);
const SUPPORTED_STYLES=['noticias-liquid-glass','noticias-elfrontend-web','noticias-modern-editorial'];
const clone=value=>structuredClone(value);
const problem=(message,status=400)=>Object.assign(new Error(message),{status});
export function validateId(id) {
 if(typeof id!=='string'|| !/^[a-z0-9][a-z0-9_-]{0,119}$/.test(id)) throw problem('Identificador de proyecto o estilo inválido.');
 return id;
}
export async function safePath(root,...parts) {
 const base=resolve(root), target=resolve(base,...parts);
 const rel=relative(base,target);
 if(rel==='..'||rel.startsWith(`..${sep}`)||rel.startsWith(sep)) throw problem('La ruta sale del proyecto.');
 let current=base;
 for(const part of rel.split(sep).filter(Boolean)) {
  current=join(current,part);
  try {if((await lstat(current)).isSymbolicLink()) throw problem('No se permiten enlaces simbólicos en los archivos del estudio.');}
  catch(error){if(error.code==='ENOENT') break; throw error;}
 }
 return target;
}
const jsonText=data=>`${JSON.stringify(data,null,2)}\n`;
async function readJson(path,fallback) {
 try{return JSON.parse(await readFile(path,'utf8'));}catch(error){if(error.code==='ENOENT') return fallback; if(error instanceof SyntaxError) throw problem(`JSON inválido en ${basename(path)}.`); throw error;}
}
async function exists(path){try{await stat(path);return true;}catch(error){if(error.code==='ENOENT') return false;throw error;}}
export async function atomicJson(root,parts,data) {
 const path=await safePath(root,...parts); await mkdir(await safePath(root,...parts.slice(0,-1)),{recursive:true});
 const temp=`${path}.${randomUUID()}.tmp`;
 try{await writeFile(temp,jsonText(data),{flag:'wx'}); await rename(temp,path);}finally{await rm(temp,{force:true});}
}
function canonical(value) {
 if(Array.isArray(value))return value.map(canonical);
 if(value&&typeof value==='object')return Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])]));
 return value;
}
function revisionOf(state){return createHash('sha256').update(JSON.stringify(canonical(state))).digest('hex').slice(0,24);}
function timeline(episode){let start=0;return {duration:episode.scenes.reduce((sum,s)=>sum+s.duration,0),scenes:episode.scenes.map(s=>{const scene={...s,start};start+=s.duration;return scene;})};}
function validateModel(episode,captions) {
 if(!episode||!Array.isArray(episode.scenes)||!episode.scenes.length||episode.scenes.length>100)throw problem('El episodio debe contener entre 1 y 100 escenas.');
 for(const [i,s] of episode.scenes.entries()) {
  if(!s||!Number.isFinite(s.duration)||s.duration<=0||s.duration>3600)throw problem(`La duración de la escena ${i+1} debe ser positiva y finita.`);
  if(s.narration!==undefined&&typeof s.narration!=='string')throw problem(`Narración inválida en la escena ${i+1}.`);
  if(s.audio&&(typeof s.audio!=='string'||s.audio.includes('\\')||s.audio.startsWith('/')||s.audio.split('/').some(p=>p==='..'||p==='.'||!p)||!s.audio.startsWith('assets/')))throw problem(`La ruta de audio de la escena ${i+1} debe estar dentro de assets/.`);
  for(const field of ['audioOffset','voiceDuration'])if(s[field]!==undefined&&(!Number.isFinite(s[field])||s[field]<0))throw problem(`Tiempo de audio inválido en la escena ${i+1}.`);
 }
 const duration=timeline(episode).duration;
 if(duration>7200)throw problem('La duración total supera dos horas.');
 if(!Array.isArray(captions)||captions.length>10000)throw problem('Los captions deben ser una lista.');
 let end=0;
 for(const [i,c] of captions.entries()) {
  if(!c||typeof c.text!=='string'||!Number.isFinite(c.start)||!Number.isFinite(c.end)||c.start<0||c.start>=c.end||c.end>duration+0.000001)throw problem(`Caption ${i+1}: se requiere 0 ≤ inicio < fin ≤ duración (${duration}s).`);
  if(c.start<end-0.000001)throw problem(`Caption ${i+1}: los tiempos deben estar ordenados y sin solapamientos.`);
  end=c.end;
 }
}
function remapCaptions(captions,previous,next) {
 const before=timeline(previous).scenes,after=timeline(next).scenes;
 if(before.length!==after.length) {
  if(captions.length)throw problem('Al añadir o eliminar escenas, actualiza también los tiempos de los captions.');
  return [];
 }
 return captions.map((c,i)=>{
  const sceneIndex=before.findIndex(s=>c.start>=s.start-0.000001&&c.end<=s.start+s.duration+0.000001);
  if(sceneIndex<0)throw problem(`Caption ${i+1} cruza escenas: ajusta sus tiempos antes de cambiar la duración.`);
  const old=before[sceneIndex],now=after[sceneIndex],ratio=now.duration/old.duration;
  return {...c,start:Number((now.start+(c.start-old.start)*ratio).toFixed(6)),end:Number((now.start+(c.end-old.start)*ratio).toFixed(6))};
 });
}

export function createStore(root) {
 root=resolve(root); const locks=new Map();
 const locked=(id,fn)=>{
  const pending=(locks.get(id)||Promise.resolve()).catch(()=>{}).then(fn);
  locks.set(id,pending); pending.finally(()=>{if(locks.get(id)===pending)locks.delete(id);}).catch(()=>{});return pending;
 };
 const projectPath=(id,...parts)=>safePath(root,'videos',validateId(id),...parts);
 const metaPath=(id,...parts)=>safePath(root,'.studio','projects',validateId(id),...parts);
 async function listStyles() {
  const result=[];
  for(const id of SUPPORTED_STYLES) {
   const path=await safePath(root,'styles',id,'frame.md'); if(!await exists(path))continue;
   const text=await readFile(path,'utf8'); const field=name=>text.match(new RegExp(`^${name}:\\s*(.+)$`,'m'))?.[1]?.replace(/^["']|["']$/g,'')||'';
   const colors=Object.fromEntries([...text.matchAll(/^  ([\w-]+):\s*["']?(#[\da-f]{3,8})["']?\s*$/gmi)].map(m=>[m[1],m[2]]));
   const movie=`muestra-${id}.mp4`; const posterCandidates=[['styles',id,'poster.png'],['videos',`muestra-${id}`,'qa','render-2s.png'],['styles',id,'reference','page.png'],['videos',`muestra-${id}`,'qa','snapshots','frame-0000.png']];
   let posterUrl=null;for(const parts of posterCandidates)if(await exists(await safePath(root,...parts))){posterUrl=`/files/${parts.join('/')}`;break;}
   result.push({id,name:field('name')||id,description:field('description'),colors,previewUrl:await exists(await safePath(root,'out',movie))?`/files/out/${movie}`:null,posterUrl});
  }
  return result;
 }
 async function inferStyle(id,meta) {
  if(meta?.styleId)return meta.styleId;
  const frame=await projectPath(id,'frame.md'); if(!await exists(frame))return null;
  const text=await readFile(frame,'utf8'); const styles=await listStyles();
  return styles.find(s=>text.includes(`name: ${s.name}`))?.id||null;
 }
 async function getProject(id) {
  const dir=await projectPath(id);if(!await exists(dir))throw problem('Proyecto no encontrado.',404);
  const episode=await readJson(await projectPath(id,'episode.json'),null),captions=await readJson(await projectPath(id,'captions.json'),[]);
  const meta=await readJson(await metaPath(id,'state.json'),{});
  const editable=!!episode&&Array.isArray(episode.scenes);
  if(editable&&meta.audioBindings)for(const scene of episode.scenes) {
   if(scene?.audio&&Object.hasOwn(meta.audioBindings,scene.audio)&&meta.audioBindings[scene.audio]!==scene.narration)scene.voiceDirty=true;
  }
  const title=meta.title||episode?.title||episode?.series||id.replaceAll('-',' '),styleId=await inferStyle(id,meta);
  const state={title,styleId,episode,captions};const revision=editable?revisionOf(state):null;
  const output=await safePath(root,'out',`${id}.mp4`); const hasOutput=await exists(output);
  const mediaUrl=hasOutput?`/files/out/${id}.mp4`:null;
  let thumbnailUrl=null;
  for(const path of ['poster.png','thumbnail.png','qa/snapshots/frame-0000.png'])if(await exists(await projectPath(id,path))){thumbnailUrl=`/files/videos/${id}/${path}`;break;}
  if(!thumbnailUrl){
   const thumbs=await projectPath(id,'.thumbnails');
   if(await exists(thumbs)){const names=await readdir(thumbs);const file=names.find(n=>n.includes('_source_index.html_')&&/\.(png|jpe?g)$/.test(n));if(file&&await exists(await projectPath(id,'.thumbnails',file)))thumbnailUrl=`/files/videos/${id}/.thumbnails/${encodeURIComponent(file)}`;}
  }
  const sourceStat=await stat(await projectPath(id,editable?'episode.json':await exists(await projectPath(id,'index.html'))?'index.html':'.'));
  return {id,title,editable,styleId,episode,captions,revision,updatedAt:meta.updatedAt||sourceStat.mtime.toISOString(),mediaUrl,thumbnailUrl,lastExport:meta.lastExport||(hasOutput?{mediaUrl,revision:null,createdAt:(await stat(output)).mtime.toISOString()}:null)};
 }
 async function listProjects() {
  const dir=await safePath(root,'videos');if(!await exists(dir))return [];
  const entries=await readdir(dir,{withFileTypes:true});const projects=[];
  for(const e of entries)if(e.isDirectory()&&/^[a-z0-9][a-z0-9_-]{0,119}$/.test(e.name)) {
   try{projects.push(await getProject(e.name));}catch(error){if(error.status===400)continue;throw error;}
  }
  return projects.sort((a,b)=>b.updatedAt.localeCompare(a.updatedAt));
 }
 async function snapshot(project) {
  const record={id:randomUUID(),revision:project.revision,createdAt:new Date().toISOString(),title:project.title,styleId:project.styleId,episode:project.episode,captions:project.captions};
  await atomicJson(root,['.studio','projects',project.id,'history',`${record.id}.json`],record);return record;
 }
 async function saveUnlocked(id,input,{trustedAudio=false,trustedRestore=false,timedCaptions=false}={}) {
  const current=await getProject(id);
  if(!current.editable)throw problem('Este formato heredado no admite edición estructurada.',422);
  if(input.baseRevision!==current.revision)throw Object.assign(problem('El proyecto cambió. Recarga la revisión actual antes de guardar.',409),{current});
  const episode=clone(input.episode??current.episode);let captions=clone(input.captions??current.captions);
  const title=input.title===undefined?current.title:typeof input.title==='string'?input.title.trim():'';
  if(!title||title.length>240)throw problem('El título debe tener entre 1 y 240 caracteres.');
  const styleId=input.styleId===undefined?current.styleId:input.styleId;
  if(styleId!==null&&!(await listStyles()).some(s=>s.id===styleId))throw problem('Estilo no disponible.');
  validateModel(episode,[]);
  // Dirty flags belong to the audio take, and cannot be cleared by a text save.
  for(const [i,scene] of episode.scenes?.entries()||[]) {
   const prior=current.episode.scenes[i];
   if(!trustedRestore&&!trustedAudio) {
    if(!prior||scene.narration!==prior.narration||scene.audio!==prior.audio)scene.voiceDirty=true;
    else if(prior.voiceDirty)scene.voiceDirty=true;
   }
   if(scene.audio)await projectPath(id,scene.audio);
  }
  const audioLayout=source=>source.scenes.map(s=>[s.duration,s.start,s.audio,s.audioOffset,s.narration]);
  if(JSON.stringify(audioLayout(current.episode))!==JSON.stringify(audioLayout(episode)))delete episode.audioMaster;
  const timingChanged=JSON.stringify(current.episode.scenes.map(s=>s.duration))!==JSON.stringify(episode.scenes?.map(s=>s.duration));
  if(timingChanged&&!timedCaptions&&JSON.stringify(captions)===JSON.stringify(current.captions))captions=remapCaptions(captions,current.episode,episode);
  validateModel(episode,captions);
  const state={title,styleId,episode,captions};const revision=revisionOf(state);
  if(revision===current.revision)return current;
  await snapshot(current);
  await atomicJson(root,['videos',id,'episode.json'],episode);
  await atomicJson(root,['videos',id,'captions.json'],captions);
  await atomicJson(root,['videos',id,'timeline.json'],timeline(episode));
  const meta=await readJson(await metaPath(id,'state.json'),{});
  const audioBindings={...meta.audioBindings};
  for(const scene of [...current.episode.scenes,...episode.scenes])if(scene.audio&&!scene.voiceDirty)audioBindings[scene.audio]=scene.narration;
  await atomicJson(root,['.studio','projects',id,'state.json'],{...meta,title,styleId,revision,audioBindings,updatedAt:new Date().toISOString()});
  const result=await getProject(id);await snapshot(result);return result;
 }
 const saveProject=(id,input)=>{validateId(id);return locked(id,()=>saveUnlocked(id,input));};
 async function history(id) {
  await getProject(id);const dir=await metaPath(id,'history');if(!await exists(dir))return [];
  const records=[];
  for(const name of await readdir(dir))if(/^[a-f\d-]+\.json$/.test(name)) {const record=await readJson(await metaPath(id,'history',name),null);if(record)records.push(record);}
  return records.sort((a,b)=>b.createdAt.localeCompare(a.createdAt));
 }
 async function restore(id,versionId,baseRevision) {
  validateId(id);if(typeof versionId!=='string'||!/^[a-f\d-]{36}$/.test(versionId))throw problem('Revisión inválida.');
  return locked(id,async()=>{const state=await readJson(await metaPath(id,'history',`${versionId}.json`),null);if(!state)throw problem('Revisión no encontrada.',404);return saveUnlocked(id,{...state,baseRevision},{trustedRestore:true});});
 }
 async function createProject(input) {
  const title=typeof input.title==='string'?input.title.trim():'',brief=typeof input.brief==='string'?input.brief.trim():'';
  if(!title||title.length>240||!brief||brief.length>100000)throw problem('Incluye título y resumen para preparar el borrador.');
  if(!Number.isFinite(input.duration)||input.duration<=0||input.duration>7200)throw problem('Duración inválida.');
  const styleId=validateId(input.styleId);if(!(await listStyles()).some(s=>s.id===styleId))throw problem('Estilo no disponible.');
  const slug=title.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,80)||'video';
  let id=slug;while(await exists(await projectPath(id)))id=`${slug}-${randomUUID().slice(0,8)}`;
  const dir=await projectPath(id); await mkdir(dir,{recursive:true});await mkdir(await projectPath(id,'assets'),{recursive:true});
  const paragraphs=brief.split(/\n+/).map(s=>s.trim()).filter(Boolean).slice(0,100);
  const episode={title,series:title,scenes:paragraphs.map((text,i)=>({kind:i===0?'intro':'metric',titleLines:[text.split(/\s+/).slice(0,7).join(' ')],deck:text,narration:text,duration:input.duration/paragraphs.length,audioOffset:0.22,voiceDirty:true}))};
  validateModel(episode,[]);
  await copyFile(await safePath(root,'styles',styleId,'frame.md'),await projectPath(id,'frame.md'));
  await writeFile(await projectPath(id,'brief.md'),`${brief}\n`,{flag:'wx'});
  await atomicJson(root,['videos',id,'episode.json'],episode);await atomicJson(root,['videos',id,'captions.json'],[]);await atomicJson(root,['videos',id,'timeline.json'],timeline(episode));
  await atomicJson(root,['.studio','projects',id,'state.json'],{title,styleId,updatedAt:new Date().toISOString()});
  const project=await getProject(id);await snapshot(project);return project;
 }
 async function replaceAudio(id,input) {
  validateId(id);
  if(typeof input.filename!=='string'||!/^[\w][\w .-]{0,119}\.(mp3|wav|m4a|aac|ogg|flac)$/i.test(input.filename)||basename(input.filename)!==input.filename)throw problem('Nombre de audio inválido. Usa un archivo mp3, wav, m4a, aac, ogg o flac.');
  if(typeof input.base64!=='string'||input.base64.length>140000000||!input.base64.length||!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(input.base64))throw problem('El archivo de audio no es base64 válido o supera 100 MB.');
  return locked(id,async()=>{
   if(input.signal?.aborted)throw problem('Generación de voz detenida.',499);
   const current=await getProject(id);if(!current.editable)throw problem('Proyecto no editable.',422);
   if(input.baseRevision!==undefined&&input.baseRevision!==current.revision)throw Object.assign(problem('El proyecto cambió antes de reemplazar el audio.',409),{current});
   const index=input.sceneIndex;if(!Number.isInteger(index)||!current.episode.scenes[index])throw problem('Escena inválida.');
   const audio=`assets/vo/studio-${randomUUID()}${extname(input.filename).toLowerCase()}`;const path=await projectPath(id,audio);await mkdir(await projectPath(id,'assets/vo'),{recursive:true});await writeFile(path,Buffer.from(input.base64,'base64'),{flag:'wx'});
   try{
    const {stdout}=await execFileAsync('ffprobe',['-v','error','-select_streams','a:0','-show_entries','stream=duration:format=duration','-of','json',path],{timeout:30000,maxBuffer:100000});
    const probe=JSON.parse(stdout);const duration=Number(probe.streams?.[0]?.duration??probe.format?.duration);
    if(!probe.streams?.length||!Number.isFinite(duration)||duration<=0)throw problem('No se pudo medir una pista de audio válida.');
    const episode=clone(current.episode),scene=episode.scenes[index];scene.audio=audio;scene.voiceDuration=duration;scene.audioOffset=Number.isFinite(scene.audioOffset)?scene.audioOffset:0.22;scene.duration=Number(Math.max(scene.duration,duration+scene.audioOffset+0.18).toFixed(6));scene.voiceDirty=false;delete episode.audioMaster;
    if(input.narration!==undefined) {
     if(typeof input.narration!=='string'||input.narration.length>10000)throw problem('La narración de la toma no es válida.');
     scene.narration=input.narration;
    }
    if(input.voice!==undefined) {
     if(!input.voice||typeof input.voice!=='object'||['id','model','direction'].some(key=>typeof input.voice[key]!=='string'||input.voice[key].length>512))throw problem('Los datos de la voz no son válidos.');
     episode.voice={...episode.voice,provider:'ElevenLabs',id:input.voice.id,model:input.voice.model,direction:input.voice.direction,approved:true,pronunciation:'Inteligencia artificial al día'};
    }
    const hasSceneCaptions=input.sceneCaptions!==undefined;
    let captions;
    if(hasSceneCaptions) {
     // Provider word times are local to the audio waveform, before audioOffset.
     validateModel({scenes:[{duration}]},input.sceneCaptions);
     const start=current.episode.scenes.slice(0,index).reduce((total,s)=>total+s.duration,0),oldEnd=start+current.episode.scenes[index].duration,delta=scene.duration-current.episode.scenes[index].duration;
     const before=[],after=[];
     for(const caption of current.captions) {
      if(caption.end<=start+0.000001)before.push(caption);
      else if(caption.start>=oldEnd-0.000001)after.push({...caption,start:Number((caption.start+delta).toFixed(6)),end:Number((caption.end+delta).toFixed(6))});
      else if(caption.start<start-0.000001||caption.end>oldEnd+0.000001)throw problem('Un caption cruza el límite de la escena. Divídelo antes de reemplazar la voz.');
     }
     const measured=input.sceneCaptions.map(caption=>({...caption,start:Number((start+scene.audioOffset+caption.start).toFixed(6)),end:Number((start+scene.audioOffset+caption.end).toFixed(6))}));
     captions=[...before,...measured,...after];
    }
    if(input.signal?.aborted)throw problem('Generación de voz detenida.',499);
    return await saveUnlocked(id,{baseRevision:current.revision,episode,...(hasSceneCaptions?{captions}:{})},{trustedAudio:true,timedCaptions:hasSceneCaptions});
   }catch(error){await rm(path,{force:true});if(error.status)throw error;throw problem(error.code==='ENOENT'?'ffprobe no está instalado; no se puede medir el audio.':'El archivo no contiene audio válido.');}
  });
 }
 async function recordExport(id,exportInfo) {
  return locked(validateId(id),async()=>{
   const current=await getProject(id),meta=await readJson(await metaPath(id,'state.json'),{});
   await atomicJson(root,['.studio','projects',id,'state.json'],{...meta,title:current.title,styleId:current.styleId,lastExport:{...exportInfo,createdAt:new Date().toISOString()}});return getProject(id);
  });
 }
 return {listProjects,getProject,saveProject,listStyles,createProject,history,restore,replaceAudio,recordExport};
}
