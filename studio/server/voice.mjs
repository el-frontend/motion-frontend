import {randomUUID} from 'node:crypto';
import {mkdir,readFile,writeFile,rename,rm} from 'node:fs/promises';
import {resolve} from 'node:path';
import {safePath,validateId} from './store.mjs';

const DEFAULT_VOICE='LqnEYgJLHSN1Z5tioaXr';
const DEFAULT_MODEL='eleven_v4';
const DIRECTION='[strong Cuban accent] [conversational]';
const problem=(message,status=400)=>Object.assign(new Error(message),{status});
const round=time=>Number(time.toFixed(6));
const stopped=signal=>{if(signal?.aborted)throw problem('Generación de voz detenida.',499);};

// API contracts verified against the official Create speech / Create transcript
// references: https://elevenlabs.io/docs/api-reference/text-to-speech/convert
// https://elevenlabs.io/docs/api-reference/speech-to-text/convert
function captionsFromWords(result) {
 if(!result||!Array.isArray(result.words))throw problem('ElevenLabs no devolvió palabras con tiempos para los captions. No se guardó la voz.',502);
 const words=result.words.filter(w=>w?.type==='word'&&typeof w.text==='string'&&w.text.trim());
 if(!words.length||words.length>20000)throw problem('La transcripción no contiene palabras con tiempos válidos. No se guardó la voz.',502);
 let previousEnd=0;
 for(const word of words) {
  if(!Number.isFinite(word.start)||!Number.isFinite(word.end)||word.start<0||word.end<=word.start||word.start<previousEnd-0.000001)throw problem('La transcripción contiene tiempos inválidos o solapados. No se guardó la voz.',502);
  previousEnd=word.end;
 }
 const captions=[];let group=null;
 const flush=()=>{if(group)captions.push({text:group.text,start:round(group.start),end:round(group.end)});group=null;};
 for(const word of words) {
  const text=word.text.trim();
  if(group&&(group.text.length+text.length+1>58||word.end-group.start>3.2||word.start-group.end>0.6||group.count>=9))flush();
  if(!group)group={text,start:word.start,end:word.end,count:1};
  else{group.text+=` ${text}`;group.end=word.end;group.count++;}
  if(/[.!?…]$/.test(text))flush();
 }
 flush();return captions;
}

export function createVoiceService({root,store,fetchImpl=fetch}) {
 root=resolve(root);let settingsQueue=Promise.resolve();
 async function readSettings() {
  const path=await safePath(root,'.studio','secrets.json');
  try {
   const value=JSON.parse(await readFile(path,'utf8'));
   if(!value||typeof value!=='object'||Array.isArray(value))throw new Error('invalid');
   return value;
  }catch(error){if(error.code==='ENOENT')return {};if(error instanceof SyntaxError||error.message==='invalid')throw problem('La configuración local de voz contiene JSON inválido.',500);throw error;}
 }
 const apiKey=settings=>process.env.XI_API_KEY?.trim()||process.env.ELEVENLABS_API_KEY?.trim()||(typeof settings.elevenlabsApiKey==='string'?settings.elevenlabsApiKey.trim():'');
 const publicSettings=settings=>({voiceConfigured:!!apiKey(settings),voiceId:settings.voiceId||DEFAULT_VOICE,voiceModel:settings.voiceModel||DEFAULT_MODEL});
 async function getSettings(){return publicSettings(await readSettings());}
 function updateSettings(input) {
  if(!input||typeof input!=='object'||Array.isArray(input))return Promise.reject(problem('Configuración de voz inválida.'));
  const update=async()=>{
   const settings=await readSettings();
   for(const field of ['voiceId','voiceModel'])if(input[field]!==undefined) {
    if(typeof input[field]!=='string'||! /^[A-Za-z0-9_-]{1,128}$/.test(input[field]))throw problem(`El identificador ${field==='voiceId'?'de voz':'del modelo'} no es válido.`);
    settings[field]=input[field];
   }
   if(input.elevenlabsApiKey!==undefined) {
    if(typeof input.elevenlabsApiKey!=='string'||input.elevenlabsApiKey.length>512||/[\r\n\0]/.test(input.elevenlabsApiKey))throw problem('La clave de ElevenLabs no es válida.');
    const key=input.elevenlabsApiKey.trim();if(key)settings.elevenlabsApiKey=key;else delete settings.elevenlabsApiKey;
   }
   await mkdir(await safePath(root,'.studio'),{recursive:true,mode:0o700});
   const destination=await safePath(root,'.studio','secrets.json'),temp=await safePath(root,'.studio',`secrets-${randomUUID()}.tmp`);
   try{await writeFile(temp,`${JSON.stringify(settings,null,2)}\n`,{mode:0o600,flag:'wx'});await rename(temp,destination);}finally{await rm(temp,{force:true});}
   return publicSettings(settings);
  };
  const pending=settingsQueue.catch(()=>{}).then(update);settingsQueue=pending;return pending;
 }
 async function request(url,options,phase,signal,readBody) {
  stopped(signal);
  const deadline=AbortSignal.timeout(180000),requestSignal=AbortSignal.any(signal?[signal,deadline]:[deadline]);
  try {
   const response=await fetchImpl(url,{...options,signal:requestSignal});stopped(signal);
   if(!response.ok) {
    if(response.status===401||response.status===403)throw problem('ElevenLabs rechazó la autenticación. Revisa la clave API y sus permisos.',503);
    if(response.status===429)throw problem('ElevenLabs ha alcanzado el límite de uso o la cuota. Revisa tu cuenta antes de intentarlo de nuevo.',429);
    throw problem(`ElevenLabs no pudo ${phase} (HTTP ${response.status}). Revisa la voz y el modelo configurados. No se guardó la toma.`,502);
   }
   // Keep the deadline active through the response body, not just its headers.
   const result=await readBody(response);stopped(signal);
   if(deadline.aborted)throw deadline.reason;
   return result;
  }catch(error){
   stopped(signal);
   if(deadline.aborted)throw problem(`ElevenLabs agotó el tiempo de espera de 180 segundos al ${phase}. No se guardó la toma.`,504);
   if(error.status)throw error;
   throw problem(`No se pudo ${phase} con ElevenLabs. Comprueba la conexión y vuelve a intentarlo.`,502);
  }
 }
 async function generateVoice(project,index,{signal}={}) {
  validateId(project?.id);stopped(signal);
  const current=await store.getProject(project.id);
  if(current.revision!==project.revision)throw Object.assign(problem('El proyecto cambió antes de generar la voz. Recarga la revisión actual.',409),{current});
  if(!current.editable||!Number.isInteger(index)||!current.episode?.scenes?.[index])throw problem('Selecciona una escena editable válida.');
  const settings=await readSettings(),key=apiKey(settings);
  if(!key)throw problem('ElevenLabs no está conectado. Configura una clave API en Voz o reemplaza el archivo de audio.',503);
  const {voiceId,voiceModel}=publicSettings(settings),scene=current.episode.scenes[index];
  let narration=typeof scene.narration==='string'?scene.narration.trim():'';
  if(scene.kind==='outro'||index===current.episode.scenes.length-1&&/\bIA\s+al\s+d[ií]a\b/i.test(narration))narration=narration.replace(/\bIA\b/g,'Inteligencia artificial');
  if(!narration||narration.length>9800)throw problem('La narración debe tener entre 1 y 9800 caracteres para generar la voz.');
  const text=/^eleven_v[34](?:_|$)/.test(voiceModel)?`${DIRECTION} ${narration}`:narration;
  const speech=await request(`https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(voiceId)}?output_format=mp3_44100_128`,{
   method:'POST',headers:{'xi-api-key':key,'Content-Type':'application/json',Accept:'audio/mpeg'},
   body:JSON.stringify({text,model_id:voiceModel,language_code:'es',apply_text_normalization:'on'})
  },'generar la voz',signal,async response=>({audio:Buffer.from(await response.arrayBuffer()),contentType:response.headers?.get('content-type')||'audio/mpeg'}));
  const {audio,contentType}=speech;
  stopped(signal);
  if(!audio.length||audio.length>100000000)throw problem('ElevenLabs devolvió un archivo de audio vacío o demasiado grande. No se guardó la toma.',502);
  const extension=contentType.includes('wav')?'wav':'mp3',filename=`voz-${index+1}.${extension}`;
  const form=new FormData();form.set('file',new Blob([audio],{type:contentType}),filename);form.set('model_id','scribe_v2');form.set('language_code','es');form.set('timestamps_granularity','word');form.set('tag_audio_events','false');form.set('diarize','false');
  const result=await request('https://api.elevenlabs.io/v1/speech-to-text',{method:'POST',headers:{'xi-api-key':key},body:form},'transcribir la voz',signal,response=>response.json());
  stopped(signal);const sceneCaptions=captionsFromWords(result);stopped(signal);
  // TTS and STT both finish before any episode metadata is committed. replaceAudio
  // probes the file and commits audio + measured scene captions under one lock.
  return store.replaceAudio(current.id,{sceneIndex:index,filename,base64:audio.toString('base64'),baseRevision:current.revision,sceneCaptions,narration,voice:{provider:'ElevenLabs',id:voiceId,model:voiceModel,direction:DIRECTION,approved:true,pronunciation:'Inteligencia artificial al día'},signal});
 }
 return {getSettings,updateSettings,generateVoice};
}
