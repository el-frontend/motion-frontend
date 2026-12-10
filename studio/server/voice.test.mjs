import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,mkdir,writeFile,readFile,stat,readdir,symlink,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createStore} from './store.mjs';
import {createVoiceService} from './voice.mjs';
function wav(seconds=4){const samples=8000*seconds,b=Buffer.alloc(44+samples*2);b.write('RIFF');b.writeUInt32LE(b.length-8,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(8000,24);b.writeUInt32LE(16000,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(samples*2,40);return b;}
async function fixture(t,fetchImpl=async()=>{throw new Error('Unexpected network call');}) {
 const old={XI_API_KEY:process.env.XI_API_KEY,ELEVENLABS_API_KEY:process.env.ELEVENLABS_API_KEY};delete process.env.XI_API_KEY;delete process.env.ELEVENLABS_API_KEY;t.after(()=>{for(const [k,v]of Object.entries(old)){if(v===undefined)delete process.env[k];else process.env[k]=v;}});
 const root=await mkdtemp(join(tmpdir(),'motion-voice-'));t.after(()=>rm(root,{recursive:true,force:true}));await mkdir(join(root,'videos/news/assets/vo'),{recursive:true});
 const episode={series:'Noticias',audioMaster:'assets/vo/master.wav',scenes:[{kind:'intro',duration:2,audio:'assets/vo/old.wav',audioOffset:0.2,voiceDuration:1,narration:'Hola Cuba',voiceDirty:true},{kind:'outro',duration:2,audio:'assets/vo/closing.wav',audioOffset:0.2,voiceDuration:1,narration:'IA al día.'}]};
 await writeFile(join(root,'videos/news/episode.json'),JSON.stringify(episode));await writeFile(join(root,'videos/news/captions.json'),JSON.stringify([{start:0.2,end:1.2,text:'Caption viejo'},{start:2.2,end:3.2,text:'Cierre conservado'}]));
 const store=createStore(root),voice=createVoiceService({root,store,fetchImpl});return {root,store,voice};
}
test('settings never expose the key and atomically save secrets with mode 600',async t=>{
 const {root,voice}=await fixture(t);assert.deepEqual(await voice.getSettings(),{voiceConfigured:false,voiceId:'LqnEYgJLHSN1Z5tioaXr',voiceModel:'eleven_v4'});
 const settings=await voice.updateSettings({elevenlabsApiKey:'test-secret-key',voiceId:'custom-voice',voiceModel:'eleven_v3'});assert.deepEqual(settings,{voiceConfigured:true,voiceId:'custom-voice',voiceModel:'eleven_v3'});
 assert.equal((await stat(join(root,'.studio/secrets.json'))).mode&0o777,0o600);assert.equal(JSON.parse(await readFile(join(root,'.studio/secrets.json'),'utf8')).elevenlabsApiKey,'test-secret-key');
 assert.ok(!JSON.stringify(settings).includes('test-secret-key'));assert.equal((await voice.updateSettings({elevenlabsApiKey:''})).voiceConfigured,false);
});
test('environment keys configure voice without being written into settings',async t=>{
 const {root,voice}=await fixture(t);process.env.XI_API_KEY='key-only-in-environment';assert.equal((await voice.getSettings()).voiceConfigured,true);await voice.updateSettings({voiceModel:'eleven_v4'});assert.ok(!(await readFile(join(root,'.studio/secrets.json'),'utf8')).includes('key-only-in-environment'));
 delete process.env.XI_API_KEY;process.env.ELEVENLABS_API_KEY='other-environment-key';assert.equal((await voice.getSettings()).voiceConfigured,true);
});
test('missing key and stale revision fail before any paid request',async t=>{
 let calls=0;const {store,voice}=await fixture(t,async()=>{calls++;throw new Error('Should not call');});const p=await store.getProject('news');await assert.rejects(voice.generateVoice(p,0),e=>e.status===503&&/conect|configur/i.test(e.message));
 await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});await assert.rejects(voice.generateVoice({...p,revision:'old'},0),e=>e.status===409);assert.equal(calls,0);
});
test('generates real endpoint requests and saves measured audio with matching captions in one revision',async t=>{
 const calls=[];const fetchImpl=async(url,options)=>{calls.push({url,options});return calls.length===1?new Response(wav(),{headers:{'content-type':'audio/wav'}}):Response.json({words:[{type:'word',text:'Hola',start:0,end:0.4},{type:'spacing',text:' ',start:0.4,end:0.4},{type:'word',text:'Cuba.',start:0.4,end:1},{type:'word',text:'Otra',start:3,end:3.3},{type:'word',text:'frase.',start:3.3,end:3.8}]});};
 const {root,store,voice}=await fixture(t,fetchImpl);await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});const original=await store.getProject('news');const saved=await voice.generateVoice(original,0);
 assert.equal(calls.length,2);assert.match(calls[0].url,/^https:\/\/api\.elevenlabs\.io\/v1\/text-to-speech\/LqnEYgJLHSN1Z5tioaXr\?output_format=mp3_44100_128$/);const body=JSON.parse(calls[0].options.body);assert.equal(body.model_id,'eleven_v4');assert.equal(body.language_code,'es');assert.match(body.text,/\[strong Cuban accent\]/);assert.match(body.text,/Hola Cuba/);assert.equal(calls[0].options.headers['xi-api-key'],'test-secret-key');
 assert.equal(calls[1].url,'https://api.elevenlabs.io/v1/speech-to-text');assert.equal(calls[1].options.body.get('model_id'),'scribe_v2');assert.equal(calls[1].options.body.get('timestamps_granularity'),'word');assert.equal(calls[1].options.body.get('language_code'),'es');assert.ok(calls[1].options.body.get('file') instanceof Blob);
 assert.equal(saved.episode.scenes[0].voiceDuration,4);assert.equal(saved.episode.scenes[0].voiceDirty,false);assert.equal(saved.episode.audioMaster,undefined);assert.deepEqual(saved.captions.slice(0,2).map(c=>[c.start,c.end,c.text]),[[0.2,1.2,'Hola Cuba.'],[3.2,4,'Otra frase.']]);
 assert.deepEqual(saved.captions.at(-1),{start:4.58,end:5.58,text:'Cierre conservado'});assert.equal(saved.episode.voice.id,'LqnEYgJLHSN1Z5tioaXr');assert.equal(saved.episode.voice.model,'eleven_v4');
 const revisions=new Set((await store.history('news')).map(h=>h.revision));assert.equal(revisions.size,2);assert.equal((await readFile(join(root,'videos/news',saved.episode.scenes[0].audio))).length,wav().length);
});
test('expands IA in the closing narration and persists what was actually spoken',async t=>{
 let text;const fetchImpl=async(url,options)=>{if(url.includes('text-to-speech')){text=JSON.parse(options.body).text;return new Response(wav(2),{headers:{'content-type':'audio/wav'}});}return Response.json({words:[{type:'word',text:'Inteligencia',start:0,end:0.4},{type:'word',text:'artificial',start:0.4,end:0.8},{type:'word',text:'al',start:0.8,end:1},{type:'word',text:'día.',start:1,end:1.5}]});};
 const {store,voice}=await fixture(t,fetchImpl);await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});const p=await voice.generateVoice(await store.getProject('news'),1);assert.match(text,/Inteligencia artificial al día/);assert.equal(p.episode.scenes[1].narration,'Inteligencia artificial al día.');assert.deepEqual(p.captions[0],{start:0.2,end:1.2,text:'Caption viejo'});
});
test('STT failure or malformed timestamps save neither audio metadata nor a new revision',async t=>{
 for(const bad of [new Response('private provider failure test-secret-key',{status:500}),Response.json({words:[{type:'word',text:'Hola',start:2,end:1}]})]) {
  let calls=0;const {root,store,voice}=await fixture(t,async()=>++calls===1?new Response(wav(),{headers:{'content-type':'audio/wav'}}):bad);await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});const p=await store.getProject('news');
  await assert.rejects(voice.generateVoice(p,0),e=>e.status===502&&!e.message.includes('test-secret-key'));assert.equal((await store.getProject('news')).revision,p.revision);assert.deepEqual(await readdir(join(root,'videos/news/assets/vo')),[]);assert.deepEqual(await store.history('news'),[]);
 }
});
test('abort and revision conflicts after transcription leave source state unchanged',async t=>{
 const controller=new AbortController();let calls=0;const {root,store,voice}=await fixture(t,async()=>{if(++calls===1)return new Response(wav(),{headers:{'content-type':'audio/wav'}});controller.abort();return Response.json({words:[{type:'word',text:'Hola',start:0,end:1}]});});await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});const p=await store.getProject('news');await assert.rejects(voice.generateVoice(p,0,{signal:controller.signal}),e=>e.status===499);assert.equal((await store.getProject('news')).revision,p.revision);assert.deepEqual(await readdir(join(root,'videos/news/assets/vo')),[]);
});
test('settings reject unsafe identifiers and symbolic links',async t=>{
 const {root,voice}=await fixture(t);await assert.rejects(voice.updateSettings({voiceId:'../voice'}),e=>e.status===400);await mkdir(join(root,'.studio'),{recursive:true});await writeFile(join(root,'outside.json'),'{}');await symlink(join(root,'outside.json'),join(root,'.studio/secrets.json'));await assert.rejects(voice.updateSettings({elevenlabsApiKey:'test-secret-key'}),e=>e.status===400);assert.equal(await readFile(join(root,'outside.json'),'utf8'),'{}');
});
test('a manual edit during transcription wins without saving a stale generated take',async t=>{
 let storeRef,projectRef,calls=0;
 const {root,store,voice}=await fixture(t,async()=>{
  if(++calls===1)return new Response(wav(),{headers:{'content-type':'audio/wav'}});
  await storeRef.saveProject('news',{baseRevision:projectRef.revision,title:'Edición manual concurrente'});
  return Response.json({words:[{type:'word',text:'Hola',start:0,end:1}]});
 });
 storeRef=store;projectRef=await store.getProject('news');await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});
 await assert.rejects(voice.generateVoice(projectRef,0),e=>e.status===409&&e.current.title==='Edición manual concurrente');
 const saved=await store.getProject('news');assert.equal(saved.title,'Edición manual concurrente');assert.equal(saved.episode.scenes[0].audio,'assets/vo/old.wav');assert.equal(saved.episode.scenes[0].voiceDirty,true);assert.deepEqual(await readdir(join(root,'videos/news/assets/vo')),[]);
});
test('keeps measured caption times when a longer take adds trailing silence',async t=>{
 let calls=0;const {root,store,voice}=await fixture(t,async()=>++calls===1?new Response(wav(),{headers:{'content-type':'audio/wav'}}):Response.json({words:[{type:'word',text:'Hola',start:0,end:0.4},{type:'word',text:'Cuba.',start:0.4,end:1}]}));
 const captions=[{start:0.2,end:1.2,text:'Hola Cuba.'}];await writeFile(join(root,'videos/news/captions.json'),JSON.stringify(captions));await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});
 const p=await voice.generateVoice(await store.getProject('news'),0);assert.deepEqual(p.captions,captions);assert.equal(p.episode.scenes[0].duration,4.38);
});
function waitForAbort(signal) {
 return new Promise((resolve,reject)=>{
  const timer=setTimeout(()=>reject(new Error('The request did not abort')),250);
  const abort=()=>{clearTimeout(timer);reject(signal.reason||new Error('aborted'));};
  if(signal.aborted)abort();else signal.addEventListener('abort',abort,{once:true});
 });
}
test('keeps the HTTP deadline when a job supplies its own cancellation signal',async t=>{
 const realTimeout=AbortSignal.timeout.bind(AbortSignal);t.mock.method(AbortSignal,'timeout',()=>realTimeout(15));
 for(const phase of ['tts','stt']) {
  const controller=new AbortController();let calls=0,received;
  const {store,voice}=await fixture(t,async(url,{signal})=>{received=signal;if(phase==='stt'&&++calls===1)return new Response(wav(),{headers:{'content-type':'audio/wav'}});return waitForAbort(signal);});
  await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});const p=await store.getProject('news');
  await assert.rejects(voice.generateVoice(p,0,{signal:controller.signal}),e=>e.status===504&&/tiempo de espera/.test(e.message));assert.notEqual(received,controller.signal);assert.equal(controller.signal.aborted,false);assert.equal((await store.getProject('news')).revision,p.revision);
 }
});
test('caller cancellation still aborts an in-flight HTTP request with a separate deadline',async t=>{
 const controller=new AbortController();const {store,voice}=await fixture(t,async(url,{signal})=>{setTimeout(()=>controller.abort(),15);return waitForAbort(signal);});await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});
 await assert.rejects(voice.generateVoice(await store.getProject('news'),0,{signal:controller.signal}),e=>e.status===499);
});
test('the HTTP deadline also covers an audio response body that stalls after headers',async t=>{
 const realTimeout=AbortSignal.timeout.bind(AbortSignal);t.mock.method(AbortSignal,'timeout',()=>realTimeout(15));
 const {store,voice}=await fixture(t,async(url,{signal})=>({ok:true,headers:new Headers({'content-type':'audio/wav'}),arrayBuffer:()=>waitForAbort(signal)}));await voice.updateSettings({elevenlabsApiKey:'test-secret-key'});
 const p=await store.getProject('news');await assert.rejects(voice.generateVoice(p,0,{signal:new AbortController().signal}),e=>e.status===504&&/tiempo de espera/.test(e.message));assert.equal((await store.getProject('news')).revision,p.revision);
});
