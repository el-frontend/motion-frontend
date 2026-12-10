import {spawn} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {mkdir,open,readdir,rename,rm,stat} from 'node:fs/promises';
import {resolve} from 'node:path';
import {safePath,validateId} from './store.mjs';
const TYPES=new Set(['check','render','snapshot','voice']);
const TERMINAL=new Set(['succeeded','failed','cancelled']);
const problem=(message,status=400)=>Object.assign(new Error(message),{status});
const publicJob=job=>structuredClone(Object.fromEntries(Object.entries(job).filter(([key])=>!key.startsWith('_'))));

export function createJobs({root,store,prepareProject=async()=>{},onEvent=()=>{},generateVoice}) {
 root=resolve(root);const jobs=new Map(),queues=new Map();let closing=false,closePromise;
 function clean(value) {
  return String(value).replaceAll(root,'<proyecto>').replace(/\x1b\[[0-9;]*m/g,'').replace(/(?:sk-|xi-)[A-Za-z0-9_-]{16,}/g,'[clave oculta]').replace(/(authorization|api[_-]?key)\s*[:=]\s*[^\s,}]+/gi,'$1: [oculto]').slice(0,4000);
 }
 function emit(job) {try{onEvent({type:'job',job:publicJob(job)});}catch{/* A disconnected viewer cannot interrupt a render. */}}
 function log(job,message) {job.logs.push(clean(message));if(job.logs.length>500)job.logs.splice(0,job.logs.length-500);emit(job);}
 function cancelled(job){if(job._cancelled)throw problem('Trabajo detenido.',499);}
 async function sameRevision(job,project) {
  cancelled(job);const current=await store.getProject(job.projectId);
  if(current.revision!==project.revision)throw problem('El proyecto cambió durante el trabajo. Ejecuta de nuevo con la revisión guardada.',409);
 }
 async function validateVoice(project) {
  for(const [i,scene] of project.episode.scenes.entries()) {
   if(scene.voiceDirty)throw problem(`Escena ${i+1}: la narración cambió. Actualiza o reemplaza la voz antes de exportar.`,422);
   if(scene.narration?.trim()) {
    if(!scene.audio)throw problem(`Escena ${i+1}: falta el audio de la narración.`,422);
    const path=await safePath(root,'videos',project.id,scene.audio);
    try{if(!(await stat(path)).isFile())throw new Error('not-file');}catch{throw problem(`Escena ${i+1}: no se encuentra el archivo de voz.`,422);}
    if(Number.isFinite(scene.voiceDuration)&&scene.voiceDuration+(scene.audioOffset||0)>scene.duration+0.001)throw problem(`Escena ${i+1}: el audio excede su duración. Amplía la escena antes de exportar.`,422);
   }
  }
 }
 function updateProgress(job,line,begin,end) {
  const marker=line.indexOf('@hf-progress');if(marker<0)return;
  const value=line.slice(marker+'@hf-progress'.length).trim().replace(/^:\s*/,'');
  let progress,explicitPercent=false;
  try{
   const event=JSON.parse(value);
   const percentage=typeof event==='object'&&event!==null?(event.pct??event.percent??event.percentage):undefined;
   explicitPercent=percentage!==undefined;
   progress=typeof event==='number'?event:percentage??event.progress;
   const completed=event.completed??event.done;
   if(progress===undefined&&completed!==undefined&&event.total)progress=completed/event.total;
  }catch{progress=Number(value.match(/([\d.]+)%?/)?.[1]);}
  if(Number.isFinite(progress)) {
   const percent=!explicitPercent&&progress<=1?progress*100:progress;
   job.progress=Math.max(job.progress,Math.min(end,begin+(end-begin)*Math.max(0,Math.min(100,percent))/100));emit(job);
  }
 }
 async function runCommand(job,command,args,begin,end) {
  cancelled(job);log(job,`Ejecutando ${command}…`);
  const script=await safePath(root,'scripts','run.mjs');
  await new Promise((resolveRun,reject)=>{
   const child=spawn(process.execPath,[script,command,job.projectId,...args],{cwd:root,shell:false,detached:process.platform!=='win32',stdio:['ignore','pipe','pipe']});
   job._child=child;let pendingOut='',pendingErr='';
   const consume=(chunk,isError)=>{
    let pending=(isError?pendingErr:pendingOut)+chunk.toString('utf8');
    const lines=pending.split(/\r?\n|\r/g);pending=lines.pop();
    for(const line of lines){if(line.trim()){log(job,line);updateProgress(job,line,begin,end);}}
    if(pending.length>8192){log(job,pending.slice(0,8192));pending='';}
    if(isError)pendingErr=pending;else pendingOut=pending;
   };
   child.stdout.on('data',chunk=>consume(chunk,false));child.stderr.on('data',chunk=>consume(chunk,true));
   child.on('error',error=>reject(problem(`No se pudo iniciar ${command}: ${clean(error.message)}`,500)));
   child.on('close',(code,signal)=>{
    job._checkStopped?.();job._child=null;
    if(pendingOut.trim())log(job,pendingOut);if(pendingErr.trim())log(job,pendingErr);
    if(job._cancelled)return reject(problem('Trabajo detenido.',499));
    if(code!==0)return reject(problem(`${command} terminó con ${signal?`señal ${signal}`:`código ${code}`}. Revisa el registro del trabajo.`,422));
    job.progress=end;emit(job);resolveRun();
   });
   if(job._cancelled)stopProcess(job);
  });
 }
 async function snapshotFiles(id) {
  const roots=['.hyperframes/artifacts/snapshots','qa/snapshots'];let files=[];
  async function walk(path,depth=0) {
   if(depth>3)return;
   let entries;try{entries=await readdir(await safePath(root,'videos',id,path),{withFileTypes:true});}catch(error){if(error.code==='ENOENT')return;throw error;}
   for(const entry of entries) {
    if(entry.isSymbolicLink())continue;const child=`${path}/${entry.name}`;
    if(entry.isDirectory())await walk(child,depth+1);
    else if(/\.(png|jpe?g)$/i.test(entry.name)){const file=await safePath(root,'videos',id,child);files.push({path:child,mtime:(await stat(file)).mtimeMs});}
   }
  }
  for(const path of roots)await walk(path);
  // HyperFrames gives each run a directory. Return the newest run only.
  const newest=files.sort((a,b)=>b.mtime-a.mtime)[0];if(!newest)return [];
  const parent=newest.path.slice(0,newest.path.lastIndexOf('/'));
  return files.filter(f=>f.path.startsWith(`${parent}/`)).sort((a,b)=>a.path.localeCompare(b.path)).map(f=>`/files/videos/${id}/${f.path.split('/').map(encodeURIComponent).join('/')}`);
 }
 function snapshotTimes(project) {
  let start=0;return project.episode.scenes.map(s=>{const t=start+Math.min(s.duration/2,2);start+=s.duration;return Number(t.toFixed(3));}).join(',');
 }
 async function execute(job) {
  if(job._cancelled)return;
  job.status='running';emit(job);
  try {
   const project=await store.getProject(job.projectId);cancelled(job);
   if(!project.editable)throw problem('El proyecto heredado no tiene un modelo editable para este trabajo.',422);
   if(job.type==='voice') {
    if(typeof generateVoice!=='function')throw problem('La generación de voz no está conectada. Configura ElevenLabs o reemplaza el audio.',503);
    const index=job._options.sceneIndex;
    if(!Number.isInteger(index)||!project.episode.scenes[index])throw problem('Selecciona una escena válida para generar la voz.');
    job.progress=10;log(job,`Generando voz de la escena ${index+1}…`);
    const voice=await generateVoice(project,index,{signal:job._controller.signal});cancelled(job);
    let saved;
    if(voice?.base64&&voice?.filename)saved=await store.replaceAudio(project.id,{...voice,sceneIndex:index,baseRevision:project.revision});
    else if(voice?.revision&&voice?.episode)saved=voice;
    else throw problem('El proveedor de voz no devolvió un archivo de audio válido.',502);
    job.result={revision:saved.revision,project:saved,sceneIndex:index};
   } else {
    if(job.type==='render')await validateVoice(project);
    await prepareProject(project,{signal:job._controller.signal});await sameRevision(job,project);
    if(job.type==='check') {
     await runCommand(job,'check',['--strict'],0,100);job.result={revision:project.revision,checked:true};
    } else if(job.type==='snapshot') {
     await runCommand(job,'snapshot',['--at',snapshotTimes(project)],0,100);job.result={revision:project.revision,snapshots:await snapshotFiles(project.id)};
    } else {
     await runCommand(job,'check',['--strict'],0,20);await sameRevision(job,project);
     await runCommand(job,'snapshot',['--at',snapshotTimes(project)],20,30);await sameRevision(job,project);
     // Render into a file owned by this job. A stale or stopped render must never
     // replace the last successful export visible at the stable download URL.
     await safePath(root,'out',`${project.id}.mp4`);
     await mkdir(await safePath(root,'out'),{recursive:true});
     const staging=await safePath(root,'out',`.studio-${job.id}.mp4`);
     const handle=await open(staging,'wx');await handle.close();job._staging=staging;
     await runCommand(job,'render',['--output',staging],30,99);
     await safePath(root,'out',`.studio-${job.id}.mp4`);
     const rendered=await stat(staging);
     if(!rendered.isFile()||rendered.size===0)throw problem('HyperFrames terminó sin crear el MP4 esperado.',500);
     const result={revision:project.revision,mediaUrl:`/files/out/${project.id}.mp4`,snapshots:await snapshotFiles(project.id)};
     const output=await safePath(root,'out',`${project.id}.mp4`);
     await sameRevision(job,project);cancelled(job);
     // Promotion is the commit point; a cancellation received after this point
     // is too late to stop the already completed export.
     job._committing=true;
     await rename(staging,output);job._staging=null;
     job.result=result;
     if(store.recordExport)await store.recordExport(project.id,result);
    }
   }
   cancelled(job);job.status='succeeded';job.progress=100;
  }catch(error){job.status=job._cancelled||error.status===499?'cancelled':'failed';job.error=job.status==='cancelled'?null:clean(error.message||'El trabajo falló.');}
  finally{
   if(job._staging)try{await rm(job._staging,{force:true});}catch(error){log(job,`No se pudo eliminar el archivo temporal: ${error.message}`);}
   job._staging=null;job._child=null;emit(job);
  }
 }
 function start(projectId,type,options={}) {
  if(closing)throw problem('El servidor se está cerrando; no se pueden iniciar trabajos nuevos.',503);
  validateId(projectId);if(!TYPES.has(type))throw problem('Tipo de trabajo no válido.');
  const job={id:randomUUID(),projectId,type,status:'queued',progress:0,logs:[],result:null,error:null,createdAt:new Date().toISOString(),_options:structuredClone(options),_controller:new AbortController(),_cancelled:false,_child:null};
  jobs.set(job.id,job);emit(job);
  const queue=(queues.get(projectId)||Promise.resolve()).catch(()=>{}).then(()=>execute(job));
  queues.set(projectId,queue);queue.finally(()=>{if(queues.get(projectId)===queue)queues.delete(projectId);}).catch(()=>{});
  return publicJob(job);
 }
 function get(id) {const job=jobs.get(id);if(!job)throw problem('Trabajo no encontrado.',404);return publicJob(job);}
 function stopProcess(job) {
  if(job._stopPromise)return job._stopPromise;
  const child=job._child;if(!child?.pid)return Promise.resolve();
  const pid=child.pid;
  const alive=()=>{
   try{process.kill(process.platform==='win32'?pid:-pid,0);return true;}catch(error){return error.code!=='ESRCH';}
  };
  const kill=signal=>{try{if(process.platform==='win32')child.kill(signal);else process.kill(-pid,signal);}catch(error){if(error.code!=='ESRCH')log(job,`No se pudo detener el proceso: ${error.message}`);}};
  let finish;
  job._stopPromise=new Promise(resolveStop=>{finish=()=>{if(job._killTimer)clearTimeout(job._killTimer);job._killTimer=null;job._checkStopped=null;resolveStop();};});
  job._checkStopped=()=>{if(!alive())finish();};
  kill('SIGTERM');
  if(!alive()){finish();return job._stopPromise;}
  // The group leader can exit before a descendant that ignores SIGTERM. Keep
  // escalation alive until the entire group has gone away, even after close.
  job._killTimer=setTimeout(async()=>{
   kill('SIGKILL');
   for(let attempt=0;attempt<25&&alive();attempt++)await new Promise(resolveWait=>setTimeout(resolveWait,20));
   finish();
  },1500);
  if(!closing)job._killTimer.unref();
  return job._stopPromise;
 }
 function cancel(id) {
  const job=jobs.get(id);if(!job)throw problem('Trabajo no encontrado.',404);
  if(TERMINAL.has(job.status)||job._committing)return publicJob(job);
  job._cancelled=true;job._controller.abort();stopProcess(job);
  if(job.status==='queued')job.status='cancelled';
  log(job,'Deteniendo trabajo…');return publicJob(job);
 }
 function close() {
  if(closePromise)return closePromise;
  closing=true;
  for(const job of jobs.values()) {
   if(!TERMINAL.has(job.status))cancel(job.id);
   job._killTimer?.ref();
  }
  closePromise=(async()=>{
   await Promise.allSettled([...queues.values()]);
   await Promise.allSettled([...jobs.values()].map(job=>job._stopPromise).filter(Boolean));
  })();
  return closePromise;
 }
 return {start,get,cancel,close};
}
