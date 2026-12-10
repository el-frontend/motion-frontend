import {EventEmitter} from 'node:events';
import {spawn} from 'node:child_process';
import {existsSync} from 'node:fs';
import {mkdir,readFile,writeFile,rename,rm} from 'node:fs/promises';
import {resolve,join,delimiter} from 'node:path';
import {randomUUID} from 'node:crypto';
import {safePath} from './store.mjs';

const problem=(message,status=400)=>Object.assign(new Error(message),{status});
export function findCodex(){
 const candidates=[process.env.CODEX_BIN,'/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex',...(process.env.PATH||'').split(delimiter).map(p=>join(p,'codex'))];
 return candidates.find(p=>p&&existsSync(p))||null;
}
export class JsonRpcClient extends EventEmitter{
 constructor({spawnProcess,command=findCodex(),args=['app-server','--stdio']}={}){super();this.spawnProcess=spawnProcess||(()=>spawn(command,args,{stdio:['pipe','pipe','pipe'],env:process.env}));this.command=command;this.pending=new Map();this.sequence=0;this.buffer='';this.child=null;}
 async start(){
  if(this.child)return;this.buffer='';this.child=this.spawnProcess();const child=this.child;
  this.child.stdout.on('data',chunk=>{this.buffer+=chunk.toString();let end;while((end=this.buffer.indexOf('\n'))>=0){const line=this.buffer.slice(0,end);this.buffer=this.buffer.slice(end+1);let msg;try{msg=JSON.parse(line);}catch{continue;}
   if(msg.method){this.emit(Object.hasOwn(msg,'id')?'request':'notification',msg);continue;}
   const pending=this.pending.get(msg.id);if(!pending)continue;clearTimeout(pending.timer);this.pending.delete(msg.id);msg.error?pending.reject(problem(msg.error.message||'Codex rechazó la solicitud.',502)):pending.resolve(msg.result);
  }});
  this.child.stderr.on('data',()=>{});
  const ended=()=>{if(this.child!==child)return;const error=problem('Codex se desconectó. Puedes enviar el mensaje de nuevo.',503);for(const p of this.pending.values()){clearTimeout(p.timer);p.reject(error);}this.pending.clear();this.child=null;this.emit('disconnected',error);};
  this.child.stdin.on('error',ended);
  this.child.on('error',ended);this.child.on('exit',ended);
 }
 request(method,params={},timeout=45000){
  if(!this.child)return Promise.reject(problem('Codex no está conectado.',503));const id=++this.sequence;
  return new Promise((resolveRequest,reject)=>{const timer=setTimeout(()=>{this.pending.delete(id);reject(problem(`Codex no respondió a ${method}.`,504));},timeout);timer.unref?.();this.pending.set(id,{resolve:resolveRequest,reject,timer});this.child.stdin.write(JSON.stringify({id,method,params})+'\n');});
 }
 notify(method,params={}){this.child?.stdin.write(JSON.stringify({method,params})+'\n');}
 respond(id,result){this.child?.stdin.write(JSON.stringify({id,result})+'\n');}
 close(){for(const p of this.pending.values()){clearTimeout(p.timer);p.reject(problem('Conexión Codex cerrada.',503));}this.pending.clear();this.child?.kill();this.child=null;}
}

const STYLES=new Set(['noticias-liquid-glass','noticias-elfrontend-web','noticias-modern-editorial']);
const KINDS=new Set(['intro','metric','equation','diagram','alert','outro']);
const SCENE_FIELDS=new Set(['titleLines','headline','hero','heroLabel','secondLabel','secondLines','detail','source','sourceDate','narration','duration','secondAt','deck','nodeA','nodeB','connector','kind','section','design.headlineScale']);
function sceneValue(path,value){
 if(path==='design.headlineScale'){if(!Number.isFinite(value)||value<.7||value>1.4)throw problem('Escala de titular inválida.');}
 else if(['titleLines','secondLines'].includes(path)){if(!Array.isArray(value)||value.length>100||value.some(x=>typeof x!=='string'))throw problem('Las líneas deben ser una lista de textos.');}
 else if(['duration','secondAt'].includes(path)){if(!Number.isFinite(value)||value<=0||value>3600)throw problem('Tiempo inválido en la propuesta.');}
 else if(typeof value!=='string'||(path==='kind'&&!KINDS.has(value)))throw problem('Tipo de escena o texto inválido.');
 return structuredClone(value);
}
function replacementScenes(value,previous){
 if(!Array.isArray(value)||!value.length||value.length>30)throw problem('Escenas inválidas.');
 return value.map((input,index)=>{
  if(!input||typeof input!=='object'||Array.isArray(input)||!KINDS.has(input.kind)||!Number.isFinite(input.duration)||input.duration<=0)throw problem('Tipo o duración de escena inválidos.');
  const scene={};
  for(const [key,value] of Object.entries(input)){
   if(key==='design'){
    if(!value||typeof value!=='object'||Array.isArray(value)||Object.keys(value).some(k=>k!=='headlineScale'))throw problem('Diseño de escena inválido.');
    scene.design={};if(Object.hasOwn(value,'headlineScale'))scene.design.headlineScale=sceneValue('design.headlineScale',value.headlineScale);
   }else{
    if(!SCENE_FIELDS.has(key)||key==='design.headlineScale')throw problem('Campo no permitido en escenas nuevas; no incluyas rutas ni metadatos de audio.');
    scene[key]=sceneValue(key,value);
   }
  }
  const prior=previous[index];
  if(prior&&prior.kind===scene.kind&&prior.narration===scene.narration){
   for(const key of ['audio','audioOffset','voiceDuration','voiceDirty','audioDirty','narrationDirty'])if(Object.hasOwn(prior,key))scene[key]=structuredClone(prior[key]);
  }else scene.voiceDirty=true;
  return scene;
 });
}
export function applyChanges(project,changes){
 if(!Array.isArray(changes)||changes.length>100)throw problem('La propuesta de cambios no es válida.');
 const result={baseRevision:project.revision,title:project.title,styleId:project.styleId,episode:structuredClone(project.episode),captions:structuredClone(project.captions)};
 for(const change of changes){
  const {target,index,path}=change;let value;try{value=JSON.parse(change.valueJson);}catch{throw problem('El valor propuesto no es JSON válido.');}
  if(target==='scene'){
   const scene=result.episode.scenes[index];if(!Number.isInteger(index)||!scene)throw problem('Escena inválida en la propuesta.');
   if(!SCENE_FIELDS.has(path))throw problem('Campo no permitido para una escena.');
   value=sceneValue(path,value);
   if(path==='design.headlineScale')scene.design={...scene.design,headlineScale:value};else scene[path]=value;
  }else if(target==='caption'){
   if(path==='all'&&index===-1){if(!Array.isArray(value))throw problem('Captions inválidos.');result.captions=value;continue;}
   if(!Number.isInteger(index)||!result.captions[index])throw problem('Caption inválido.');
   if(!['text','start','end'].includes(path))throw problem('Campo de caption no permitido.');result.captions[index][path]=value;
  }else if(target==='style'){
   if(path!=='id'||!STYLES.has(value))throw problem('Estilo no disponible.');result.styleId=value;
  }else if(target==='project'){
   if(path!=='title'||typeof value!=='string')throw problem('Campo de proyecto no permitido.');result.title=value;
  }else if(target==='episode'){
   if(path==='scenes')result.episode.scenes=replacementScenes(value,project.episode.scenes);
   else if(['series','dateLabel','date'].includes(path)&&typeof value==='string')result.episode[path]=value;
   else throw problem('Campo de episodio no permitido.');
  }else throw problem('Destino de cambio no permitido.');
 }
 return result;
}

const OUTPUT_SCHEMA={type:'object',additionalProperties:false,required:['message','changes'],properties:{message:{type:'string'},changes:{type:'array',items:{type:'object',additionalProperties:false,required:['target','index','path','valueJson'],properties:{target:{type:'string',enum:['scene','caption','style','project','episode']},index:{type:'integer'},path:{type:'string'},valueJson:{type:'string'}}}}}};
const INSTRUCTIONS=`Eres el asistente de Motion Studio, un editor visual local de boletines de IA en español. Responde a peticiones de edición con propuestas estructuradas, no ejecutes comandos ni edites archivos. El servidor validará y aplicará tus cambios de forma reversible. No inventes hechos, cifras o noticias: solo usa el texto del usuario y los datos del proyecto adjuntos. Conserva lo no solicitado. Explica brevemente el resultado en message. Para cambiar una escena usa target scene, index (base cero), path entre titleLines, headline, hero, heroLabel, secondLabel, secondLines, detail, source, sourceDate, narration, duration, secondAt, deck, nodeA, nodeB, connector, section o design.headlineScale; valueJson contiene el JSON serializado del valor. titleLines y secondLines son arrays. headlineScale va de 0.7 a 1.4. Cambiar texto visual no cambia narration. Para cambiar captions usa target caption con index y path text/start/end, o index -1 y path all con lista completa. Para elegir estilo usa target style path id y uno de noticias-liquid-glass, noticias-elfrontend-web, noticias-modern-editorial. Para el título del proyecto target project path title. Para crear guion desde un resumen usa target episode path scenes con un array de escenas tipo intro/metric/equation/diagram/alert/outro, duraciones coherentes con la duración objetivo del usuario y contenido extraído del resumen; omite audio, audioOffset, voiceDuration, voiceDirty y cualquier otro metadato técnico de voz: el servidor conserva solo las tomas conocidas que siguen correspondiendo a la narración; narration en español con nombres pronunciables. Si cambias las escenas, actualiza también captions (pueden quedar vacíos hasta generar voz). Las cifras hero y hechos vienen SOLO del resumen. Usa target episode path series/date/dateLabel para datos generales. La voz preferida es cubana/latina. Di 'Inteligencia artificial al día' en la narración del cierre para evitar siglas ambiguas. Si el pedido es una pregunta, responde message y changes vacío. No afirme que se generó voz o MP4: son acciones distintas del estudio.`;
const partialMessage=raw=>{const m=raw.match(/"message"\s*:\s*"((?:\\.|[^"\\])*)/s);if(!m)return '';try{return JSON.parse('"'+m[1]+'"');}catch{return m[1].replace(/\\n/g,'\n').replace(/\\"/g,'"');}};

function approvalResult(method,params,accepted){
 if(method==='item/permissions/requestApproval')return {permissions:accepted?structuredClone(params.permissions||{}):{},scope:'turn'};
 if(method==='execCommandApproval'||method==='applyPatchApproval')return {decision:accepted?'approved':'denied'};
 return {decision:accepted?'accept':'decline'};
}

export function createCodexBridge({root,store,onEvent=()=>{},rpc=new JsonRpcClient(),ephemeral=false}){
 root=resolve(root);const states=new Map(),loads=new Map(),active=new Map(),runs=new Map(),locks=new Map(),writes=new Map(),tasks=new Set(),knownThreads=new Set();let ready,closed=false;
 function locked(id,fn){const task=(locks.get(id)||Promise.resolve()).catch(()=>{}).then(fn);locks.set(id,task);task.finally(()=>{if(locks.get(id)===task)locks.delete(id);}).catch(()=>{});return task;}
 function emit(id){try{onEvent({type:'chat',projectId:id});}catch{/* A disconnected viewer cannot abort a turn. */}}
 function background(promise,id){
  const answer=states.get(id)?.messages.at(-1);
  const task=promise.catch(error=>{
   const s=states.get(id);if(!s||closed)return;
   if(answer?.role==='assistant'){answer.status='error';answer.content+=(answer.content?'\n\n':'')+`Error de conexión o guardado del chat: ${error.message}`;}emit(id);
  });tasks.add(task);task.finally(()=>tasks.delete(task));return task;
 }
 async function connect(){if(closed)throw problem('Conexión Codex cerrada.',503);if(ready)return ready;ready=(async()=>{if(!rpc.command&&!rpc.spawnProcess)throw problem('Codex no está instalado.',503);await rpc.start();await rpc.request('initialize',{clientInfo:{name:'motion_studio',title:'Motion Studio',version:'0.1.0'},capabilities:{experimentalApi:true}});rpc.notify('initialized');return rpc;})().catch(e=>{ready=null;throw e;});return ready;}
 async function status(){try{await connect();const data=await rpc.request('account/read',{refreshToken:false});return {available:true,authenticated:!!data.account||data.requiresOpenaiAuth===false,authMode:data.account?.type||null};}catch(error){return {available:!!findCodex(),authenticated:false,error:error.message};}}
 const file=id=>safePath(root,'.studio','projects',id,'chat.json');
 async function state(id){
  await store.getProject(id);if(states.has(id))return states.get(id);if(loads.has(id))return loads.get(id);
  const load=(async()=>{
   let saved={messages:[],threadId:null};try{saved=JSON.parse(await readFile(await file(id),'utf8'));}catch(e){if(e.code!=='ENOENT')throw e;}
   if(!Array.isArray(saved.messages))throw problem('El archivo de conversación no contiene mensajes válidos.',422);
   const result={...saved,messages:saved.messages.map(m=>m.status==='streaming'?{...m,status:'cancelled'}:m),running:false,pendingRequests:[]};states.set(id,result);return result;
  })();loads.set(id,load);try{return await load;}finally{loads.delete(id);}
 }
 function persist(id){
  const task=(writes.get(id)||Promise.resolve()).catch(()=>{}).then(async()=>{
   const s=states.get(id),path=await file(id);await mkdir(await safePath(root,'.studio','projects',id),{recursive:true});
   const tmp=await safePath(root,'.studio','projects',id,`.chat-${randomUUID()}.tmp`);
   try{await writeFile(tmp,JSON.stringify({threadId:ephemeral?null:s.threadId,messages:s.messages.slice(-150)},null,2),{mode:0o600,flag:'wx'});await file(id);await rename(tmp,path);}finally{await rm(tmp,{force:true});}
  });writes.set(id,task);task.finally(()=>{if(writes.get(id)===task)writes.delete(id);}).catch(()=>{});return task;
 }
 async function get(id){const s=await state(id);return structuredClone({messages:s.messages,running:s.running,pendingRequests:s.pendingRequests});}
 function context(project,input){const sceneIndex=Number.isInteger(input?.sceneIndex)?Math.max(0,Math.min(project.episode.scenes.length-1,input.sceneIndex)):0;return {sceneIndex,time:Math.max(0,Number(input?.time)||0),captionIndex:Number.isInteger(input?.captionIndex)?input.captionIndex:null,baseRevision:project.revision};}
 function stopped(run){if(run.cancelled||closed)throw problem('Respuesta detenida.',499);}
 function cleanup(run){
  const s=states.get(run.id);run.done=true;if(active.get(run.threadId)===run)active.delete(run.threadId);if(runs.get(run.id)===run)runs.delete(run.id);
  s.running=false;s.pendingRequests=s.pendingRequests.filter(request=>request.rpcId===undefined);emit(run.id);
 }
 async function send(id,{message,context:inputContext={}}){
  if(typeof message!=='string'||!message.trim()||message.length>40000)throw problem('Escribe un mensaje de hasta 40 000 caracteres.');
  return locked(id,async()=>{
   if(closed)throw problem('Conexión Codex cerrada.',503);
   const s=await state(id);if(s.running)throw problem('Espera o detén la respuesta actual antes de enviar otra.',409);
   const project=await store.getProject(id);if(!project.editable)throw problem('Abre un proyecto editable para usar el chat contextual.',422);
   const ctx=context(project,inputContext),answer={id:randomUUID(),role:'assistant',content:'',createdAt:new Date().toISOString(),status:'streaming'};
   const run={id,base:project,assistant:answer,raw:'',turnId:null,threadId:null,cancelled:false,done:false};
   s.messages.push({id:randomUUID(),role:'user',content:message.trim(),createdAt:new Date().toISOString(),context:ctx},answer);s.running=true;runs.set(id,run);emit(id);
   try{await persist(id);}catch(error){cleanup(run);answer.status='error';answer.content=`No se pudo guardar el mensaje: ${error.message}`;throw error;}
   background((async()=>{
    try{
     await connect();stopped(run);let response;
     if(s.threadId&&!knownThreads.has(s.threadId)){response=await rpc.request('thread/resume',{threadId:s.threadId,cwd:join(root,'videos',id),sandbox:'read-only',approvalPolicy:'on-request',approvalsReviewer:'user',developerInstructions:INSTRUCTIONS});knownThreads.add(s.threadId);stopped(run);}
     if(!s.threadId){response=await rpc.request('thread/start',{cwd:join(root,'videos',id),sandbox:'read-only',approvalPolicy:'on-request',approvalsReviewer:'user',ephemeral,developerInstructions:INSTRUCTIONS});s.threadId=response.thread.id;knownThreads.add(s.threadId);stopped(run);}
     run.threadId=s.threadId;active.set(run.threadId,run);await persist(id);stopped(run);
     const prompt=`Petición del usuario:\n${message.trim()}\n\nContexto seleccionado: ${JSON.stringify(ctx)}\nProyecto completo actual: ${JSON.stringify({title:project.title,styleId:project.styleId,episode:project.episode,captions:project.captions})}`;
     const result=await rpc.request('turn/start',{threadId:run.threadId,input:[{type:'text',text:prompt,text_elements:[]}],outputSchema:OUTPUT_SCHEMA});run.turnId=result.turn.id;
     if(run.cancelled&&!run.done)await rpc.request('turn/interrupt',{threadId:run.threadId,turnId:run.turnId});
    }catch(error){
     if(run.done)return;answer.content=run.cancelled||error.status===499?'Respuesta detenida.':`No pude completar la petición: ${error.message}`;answer.status=run.cancelled||error.status===499?'cancelled':'error';cleanup(run);await persist(id);
    }
   })(),id);return get(id);
  });
 }
 async function finish(run,turn){
  if(run.done||run.finishing)return;run.finishing=true;const s=states.get(run.id);if(!s)return;
  try{
   if(run.cancelled||turn?.status==='interrupted'){run.assistant.content=partialMessage(run.raw)||'Respuesta detenida.';run.assistant.status='cancelled';return;}
   if(turn?.status==='failed')throw problem(turn.error?.message||'Codex no pudo terminar esta respuesta.',502);
   let parsed;try{parsed=JSON.parse(run.raw);}catch{const clean=run.raw.replace(/^```(?:json)?\s*|\s*```$/g,'');try{parsed=JSON.parse(clean);}catch{parsed={message:run.raw||'No se recibió una respuesta.',changes:[]};}}
   if(typeof parsed.message!=='string'||!Array.isArray(parsed.changes))throw problem('Codex devolvió una propuesta inválida.',502);
   run.assistant.content=parsed.message||'Listo.';run.assistant.status='completed';
   if(parsed.changes.length){
    const update=applyChanges(run.base,parsed.changes);
    try{const saved=await store.saveProject(run.id,update);run.assistant.content+='\n\nCambios guardados. Puedes deshacerlos desde el historial.';run.assistant.revision=saved.revision;onEvent({type:'project',projectId:run.id});}
    catch(error){if(error.status!==409)throw error;run.assistant.proposal=parsed.changes;run.assistant.content+='\n\nEl proyecto cambió mientras respondía; la propuesta está conservada y no sobrescribí tus cambios.';s.pendingRequests.push({id:'proposal-'+randomUUID(),type:'approval',method:'studio/apply',title:'El proyecto cambió. ¿Aplicar esta propuesta a la revisión actual?',params:{changes:parsed.changes}});}
   }
  }catch(error){run.assistant.status='error';run.assistant.content=(run.assistant.content?run.assistant.content+'\n\n':'')+`No apliqué cambios: ${error.message}`;}
  finally{cleanup(run);await persist(run.id);}
 }
 rpc.on('notification',event=>{
  const p=event.params||{},run=active.get(p.threadId);if(!run||run.done)return;
  if(event.method==='turn/started'){run.turnId=p.turn?.id;if(run.cancelled&&run.turnId)background(rpc.request('turn/interrupt',{threadId:run.threadId,turnId:run.turnId}),run.id);}
  if(event.method==='item/agentMessage/delta'){run.raw+=p.delta||'';const text=partialMessage(run.raw);if(text)run.assistant.content=text;emit(run.id);}
  if(event.method==='item/completed'&&p.item?.type==='agentMessage'&&p.item.text){run.raw=p.item.text;run.assistant.content=partialMessage(run.raw)||run.raw;emit(run.id);}
  if(event.method==='turn/completed')background(finish(run,p.turn),run.id);
 });
 rpc.on('request',event=>{
  const p=event.params||{},run=active.get(p.threadId)||[...active.values()].find(r=>r.turnId===p.turnId);
  if(!run||run.done||run.cancelled){rpc.respond(event.id,event.method==='item/tool/requestUserInput'?{answers:{}}:approvalResult(event.method,p,false));return;}
  const s=states.get(run.id),type=/Approval|approval/.test(event.method)?'approval':'question';
  s.pendingRequests.push({id:String(event.id),rpcId:event.id,method:event.method,type,title:p.reason||p.message||(type==='approval'?'Codex solicita autorización':'Codex necesita una respuesta'),questions:p.questions||[],params:p});emit(run.id);
 });
 rpc.on('disconnected',()=>{
  ready=null;knownThreads.clear();for(const run of runs.values()){if(run.done)continue;run.assistant.content=closed?'Respuesta detenida.':'Codex se desconectó antes de terminar. Puedes intentarlo de nuevo.';run.assistant.status=closed?'cancelled':'error';cleanup(run);background(persist(run.id),run.id);}
 });
 async function interrupt(id){
  const s=await state(id),run=runs.get(id);if(run){run.cancelled=true;if(run.turnId&&!run.done)await rpc.request('turn/interrupt',{threadId:run.threadId,turnId:run.turnId});}return get(id);
 }
 async function respond(id,{requestId,response}){
  return locked(id,async()=>{
   const s=await state(id),request=s.pendingRequests.find(r=>r.id===String(requestId));if(!request)throw problem('Solicitud no encontrada.',404);
   if(request.method==='studio/apply'){
    if(response==='accept'){const current=await store.getProject(id);await store.saveProject(id,applyChanges(current,request.params.changes));onEvent({type:'project',projectId:id});}
   }else if(request.type==='approval')rpc.respond(request.rpcId,approvalResult(request.method,request.params,response==='accept'));
   else if(request.method==='item/tool/requestUserInput'){
    let result=response;
    if(typeof response==='string'&&request.questions.length===1)result={answers:{[request.questions[0].id]:{answers:[response]}}};
    if(!result||typeof result!=='object'||!result.answers||request.questions.some(question=>{const answers=result.answers[question.id]?.answers;return !Array.isArray(answers)||!answers.length||answers.some(answer=>typeof answer!=='string'||!answer.trim());}))throw problem('Incluye una respuesta para cada pregunta de Codex.');
    rpc.respond(request.rpcId,result);
   }else throw problem('Tipo de solicitud de Codex no compatible; detén el turno para continuar.',422);
   s.pendingRequests=s.pendingRequests.filter(r=>r!==request);emit(id);await persist(id);return get(id);
  });
 }
 async function close(){
  closed=true;for(const run of runs.values()){run.cancelled=true;run.assistant.status='cancelled';run.assistant.content=partialMessage(run.raw)||'Respuesta detenida.';cleanup(run);background(persist(run.id),run.id);}
  rpc.close();await Promise.allSettled([...tasks,...writes.values()]);
 }
 return {status,get,send,interrupt,respond,close};
}
