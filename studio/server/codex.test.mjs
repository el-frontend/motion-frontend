import test from 'node:test';
import assert from 'node:assert/strict';
import {EventEmitter} from 'node:events';
import {PassThrough} from 'node:stream';
import {JsonRpcClient,applyChanges,createCodexBridge} from './codex.mjs';
import {mkdtemp,mkdir,readFile,writeFile,symlink,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

function processFixture(){
 const child=new EventEmitter();child.stdout=new PassThrough();child.stderr=new PassThrough();child.stdin=new PassThrough();child.kill=()=>child.emit('exit',0);return child;
}
test('JSON-RPC matches fragmented replies, notifications and server requests',async()=>{
 const child=processFixture(),rpc=new JsonRpcClient({spawnProcess:()=>child});
 await rpc.start();const request=rpc.request('account/read',{});let sent='';child.stdin.on('data',c=>sent+=c);
 const notification=new Promise(resolve=>rpc.once('notification',resolve));
 const serverRequest=new Promise(resolve=>rpc.once('request',resolve));
 child.stdout.write('{"id":1,"res');child.stdout.write('ult":{"authenticated":true}}\n{"method":"turn/completed","params":{"x":1}}\n{"id":"ask-1","method":"item/tool/requestUserInput","params":{}}\n');
 assert.deepEqual(await request,{authenticated:true});assert.equal((await notification).method,'turn/completed');assert.equal((await serverRequest).id,'ask-1');rpc.close();
});
test('JSON-RPC rejects pending calls when process exits',async()=>{
 const child=processFixture(),rpc=new JsonRpcClient({spawnProcess:()=>child});await rpc.start();const result=rpc.request('slow',{});child.emit('exit',1);await assert.rejects(result,/Codex/);rpc.close();
});
test('JSON-RPC handles a broken stdin pipe as a disconnection',async()=>{
 const child=processFixture(),rpc=new JsonRpcClient({spawnProcess:()=>child});await rpc.start();const result=rpc.request('slow',{});
 assert.doesNotThrow(()=>child.stdin.emit('error',new Error('broken pipe')));await assert.rejects(result,/Codex/);rpc.close();
});
const sample=()=>({revision:'base',title:'Prueba',styleId:'noticias-elfrontend-web',episode:{scenes:[{kind:'metric',duration:12,narration:'Texto',titleLines:['Titular']}]},captions:[{text:'Texto',start:1,end:2}]});
test('agent edits are restricted to declared editable fields and preserve source state',()=>{
 const p=sample();const result=applyChanges(p,[{target:'scene',index:0,path:'design.headlineScale',valueJson:'1.15'},{target:'caption',index:0,path:'text',valueJson:'"Texto corregido"'}]);
 assert.equal(result.episode.scenes[0].design.headlineScale,1.15);assert.equal(result.captions[0].text,'Texto corregido');assert.equal(p.episode.scenes[0].design,undefined);assert.equal(result.baseRevision,'base');
});
test('agent cannot inject paths or mutate prototype or arbitrary files',()=>{
 for(const path of ['__proto__.polluted','constructor.prototype','audio','../../index.html'])assert.throws(()=>applyChanges(sample(),[{target:'scene',index:0,path,valueJson:'"x"'}]),/permitido|inválido/);
 assert.equal({}.polluted,undefined);
});
test('agent cannot invent an undeclared style or an invalid index',()=>{
 assert.throws(()=>applyChanges(sample(),[{target:'style',index:0,path:'id',valueJson:'"missing"'}]),/Estilo/);
 assert.throws(()=>applyChanges(sample(),[{target:'scene',index:2,path:'hero',valueJson:'"1M"'}]),/Escena/);
});

const changeScenes=scenes=>[{target:'episode',index:-1,path:'scenes',valueJson:JSON.stringify(scenes)}];
test('whole-scene proposals reject invalid fields, types, kinds and audio metadata',()=>{
 for(const extra of [{titleLines:'bad'},{kind:'unknown'},{audio:'assets/old.mp3'},{voiceDirty:false},{voiceDuration:1},{design:{headlineScale:3}},{design:{arbitrary:true}},{duration:0}])
  assert.throws(()=>applyChanges(sample(),changeScenes([{kind:'metric',duration:12,narration:'Texto',...extra}])));
 assert.throws(()=>applyChanges(sample(),[{target:'scene',index:0,path:'kind',valueJson:'"unknown"'}]));
});
test('replacement scenes inherit only known unchanged narration takes and new scenes require voice',()=>{
 const project=sample();Object.assign(project.episode.scenes[0],{audio:'assets/known.wav',voiceDuration:3,audioOffset:.2});
 const same=applyChanges(project,changeScenes([{kind:'metric',duration:12,narration:'Texto',titleLines:['Visual nuevo']}]));
 assert.equal(same.episode.scenes[0].audio,'assets/known.wav');
 const changed=applyChanges(project,changeScenes([{kind:'metric',duration:12,narration:'Otro texto'}]));
 assert.equal(changed.episode.scenes[0].audio,undefined);assert.equal(changed.episode.scenes[0].voiceDirty,true);
});

class FakeRpc extends EventEmitter {
 command='fake';calls=[];responses=[];
 async start(){} notify(){} close(){}
 respond(id,result){this.responses.push({id,result});}
 async request(method,params){this.calls.push({method,params});if(method==='thread/start'||method==='thread/resume')return {thread:{id:'thread'}};if(method==='turn/start')return {turn:{id:'turn'}};return {};}
}
async function bridgeFixture(t,rpc=new FakeRpc()){
 const root=await mkdtemp(join(tmpdir(),'motion-codex-test-'));
 let project={...sample(),id:'news',editable:true};
 const store={getProject:async()=>{await new Promise(resolve=>setImmediate(resolve));return structuredClone(project);},saveProject:async(id,next)=>{project={...project,...next,revision:'saved'};return structuredClone(project);}};
 const bridge=createCodexBridge({root,store,rpc});t.after(async()=>{await bridge.close();await rm(root,{recursive:true,force:true});});return {root,rpc,bridge,store};
}
async function until(predicate){for(let i=0;i<100;i++){if(await predicate())return;await new Promise(resolve=>setTimeout(resolve,5));}throw new Error('Timed out');}
test('concurrent sends reserve one turn and persist one coherent conversation',async t=>{
 const {bridge,root}=await bridgeFixture(t);await bridge.get('news');
 const outcomes=await Promise.allSettled([bridge.send('news',{message:'Uno'}),bridge.send('news',{message:'Dos'})]);
 assert.equal(outcomes.filter(r=>r.status==='fulfilled').length,1);assert.equal(outcomes.find(r=>r.status==='rejected').reason.status,409);
 assert.equal((await bridge.get('news')).messages.length,2);
 await until(async()=>JSON.parse(await readFile(join(root,'.studio/projects/news/chat.json'),'utf8')).messages.length===2);
});
test('chat persistence never writes through the old predictable temporary symlink',async t=>{
 const {bridge,root}=await bridgeFixture(t);const metadata=join(root,'.studio/projects/news');await mkdir(metadata,{recursive:true});
 const outside=join(root,'outside.txt');await writeFile(outside,'original');await symlink(outside,join(metadata,'chat.json.tmp'));
 await bridge.send('news',{message:'Hola'});await until(async()=>Boolean((await bridge.get('news')).running));
 assert.equal(await readFile(outside,'utf8'),'original');
});
test('stopping during initialization prevents the model turn from starting',async t=>{
 let release;const gate=new Promise(resolve=>release=resolve);const rpc=new FakeRpc();const original=rpc.request.bind(rpc);
 rpc.request=async(method,params)=>{if(method==='initialize')await gate;return original(method,params);};
 const {bridge}=await bridgeFixture(t,rpc);await bridge.send('news',{message:'Hola'});await bridge.interrupt('news');release();
 await until(async()=>!(await bridge.get('news')).running);
 assert.equal(rpc.calls.some(c=>c.method==='turn/start'),false);assert.equal((await bridge.get('news')).messages.at(-1).status,'cancelled');
});
test('consecutive turns reuse the active thread without trying to resume an ephemeral rollout',async t=>{
 const rpc=new FakeRpc(),original=rpc.request.bind(rpc);rpc.request=async(method,params)=>{if(method==='thread/resume')throw new Error('no rollout found');return original(method,params);};
 const {bridge}=await bridgeFixture(t,rpc);await bridge.send('news',{message:'Uno'});await until(()=>rpc.calls.some(c=>c.method==='turn/start'));
 rpc.emit('notification',{method:'item/completed',params:{threadId:'thread',item:{type:'agentMessage',text:'{"message":"Listo","changes":[]}'}}});
 rpc.emit('notification',{method:'turn/completed',params:{threadId:'thread',turn:{status:'completed'}}});await until(async()=>!(await bridge.get('news')).running);
 await bridge.send('news',{message:'Dos'});await until(async()=>rpc.calls.filter(c=>c.method==='turn/start').length===2||!(await bridge.get('news')).running);
 assert.equal(rpc.calls.filter(c=>c.method==='turn/start').length,2);assert.equal(rpc.calls.filter(c=>c.method==='thread/start').length,1);
});
test('permission approvals use the installed protocol and denial grants no permissions',async t=>{
 const {bridge,rpc}=await bridgeFixture(t);await bridge.send('news',{message:'Hola'});await until(()=>rpc.calls.some(c=>c.method==='turn/start'));
 const permissions={network:{enabled:true}};
 rpc.emit('request',{id:42,method:'item/permissions/requestApproval',params:{threadId:'thread',permissions}});
 await bridge.respond('news',{requestId:'42',response:'accept'});assert.deepEqual(rpc.responses.at(-1),{id:42,result:{permissions,scope:'turn'}});
 rpc.emit('request',{id:43,method:'item/permissions/requestApproval',params:{threadId:'thread',permissions}});
 await bridge.respond('news',{requestId:'43',response:'decline'});assert.deepEqual(rpc.responses.at(-1),{id:43,result:{permissions:{},scope:'turn'}});
});
test('clarifications require an answer for every question',async t=>{
 const {bridge,rpc}=await bridgeFixture(t);await bridge.send('news',{message:'Hola'});await until(()=>rpc.calls.some(c=>c.method==='turn/start'));
 rpc.emit('request',{id:44,method:'item/tool/requestUserInput',params:{threadId:'thread',questions:[{id:'one',question:'Primera'},{id:'two',question:'Segunda'}]}});
 await assert.rejects(bridge.respond('news',{requestId:'44',response:'Solo primera'}),/pregunta|respuesta/i);
 const response={answers:{one:{answers:['A']},two:{answers:['B']}}};await bridge.respond('news',{requestId:'44',response});assert.deepEqual(rpc.responses.at(-1).result,response);
});
test('closing the bridge settles and persists an active response',async t=>{
 const {bridge,root,rpc}=await bridgeFixture(t);await bridge.send('news',{message:'Hola'});await until(()=>rpc.calls.some(c=>c.method==='turn/start'));
 await bridge.close();const state=await bridge.get('news');assert.equal(state.running,false);assert.equal(state.messages.at(-1).status,'cancelled');
 assert.equal(JSON.parse(await readFile(join(root,'.studio/projects/news/chat.json'),'utf8')).messages.at(-1).status,'cancelled');
});
test('a background persistence failure is reported without an unhandled rejection or external write',async t=>{
 const {bridge,root,rpc}=await bridgeFixture(t);await bridge.send('news',{message:'Hola'});await until(()=>rpc.calls.some(c=>c.method==='turn/start'));
 const path=join(root,'.studio/projects/news/chat.json'),outside=join(root,'outside.txt');await writeFile(outside,'original');await rm(path);await symlink(outside,path);
 rpc.emit('notification',{method:'item/completed',params:{threadId:'thread',item:{type:'agentMessage',text:'{"message":"Listo","changes":[]}'}}});
 rpc.emit('notification',{method:'turn/completed',params:{threadId:'thread',turn:{status:'completed'}}});
 await until(async()=>(await bridge.get('news')).messages.at(-1).status==='error');assert.equal((await bridge.get('news')).running,false);assert.equal(await readFile(outside,'utf8'),'original');
});
