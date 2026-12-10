import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,mkdir,writeFile,readFile,readdir,symlink,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createJobs} from './jobs.mjs';

async function fixture(t,{dirty=false,slow=false,failCheck=false}={}) {
 const root=await mkdtemp(join(tmpdir(),'motion-jobs-'));t.after(()=>rm(root,{recursive:true,force:true}));
 await mkdir(join(root,'scripts'),{recursive:true});await mkdir(join(root,'videos/news/assets'),{recursive:true});await mkdir(join(root,'out'),{recursive:true});
 await writeFile(join(root,'videos/news/assets/voice.wav'),'audio');
 await writeFile(join(root,'scripts/run.mjs'),`import {appendFile,mkdir,writeFile} from 'node:fs/promises'; import {join} from 'node:path';\nconst [type,id]=process.argv.slice(2);const root=process.cwd();await appendFile(join(root,'calls'),type+'\\n');console.log('@hf-progress '+JSON.stringify({progress:0.5}));\n${slow?"await new Promise(resolve=>setTimeout(resolve,400));":''}\nif(type==='check'&&${failCheck}){console.error('Layout incorrecto');process.exit(1);}\nif(type==='snapshot'){await mkdir(join(root,'videos',id,'qa/snapshots'),{recursive:true});await writeFile(join(root,'videos',id,'qa/snapshots/frame.png'),'png');}\nif(type==='render'){const outputIndex=process.argv.indexOf('--output');await writeFile(outputIndex>=0?process.argv[outputIndex+1]:join(root,'out',id+'.mp4'),'mp4');}\n`);
 const project={id:'news',editable:true,revision:'abc',episode:{scenes:[{duration:4,narration:'Hola',audio:'assets/voice.wav',voiceDirty:dirty}]},captions:[]};
 const exports=[],events=[];const store={getProject:async()=>structuredClone(project),recordExport:async(id,value)=>exports.push(value)};
 const jobs=createJobs({root,store,prepareProject:async p=>assert.equal(p.id,'news'),onEvent:e=>events.push(e)});
 return {root,jobs,events,exports,store,project};
}
async function finished(jobs,id) {
 const end=Date.now()+5000;
 while(Date.now()<end){const job=jobs.get(id);if(['succeeded','failed','cancelled'].includes(job.status))return job;await new Promise(r=>setTimeout(r,15));}
 throw new Error('Job timed out');
}
test('render executes real check, snapshot and render processes and records exported revision',async t=>{
 const {root,jobs,events,exports}=await fixture(t);const started=jobs.start('news','render');assert.equal(started.status,'queued');
 const job=await finished(jobs,started.id);assert.equal(job.status,'succeeded');assert.equal(job.progress,100);
 assert.equal(await readFile(join(root,'calls'),'utf8'),'check\nsnapshot\nrender\n');assert.equal(job.result.mediaUrl,'/files/out/news.mp4');assert.deepEqual(job.result.snapshots,['/files/videos/news/qa/snapshots/frame.png']);
 assert.equal(exports[0].revision,'abc');assert.ok(events.every(e=>e.type==='job'));assert.ok(events.some(e=>e.job.progress>0&&e.job.progress<100));
});
test('failed real check blocks rendering and supplies its diagnostics',async t=>{
 const {root,jobs}=await fixture(t,{failCheck:true});const job=await finished(jobs,jobs.start('news','render').id);
 assert.equal(job.status,'failed');assert.match(job.error,/check/);assert.ok(job.logs.some(s=>s.includes('Layout incorrecto')));assert.equal(await readFile(join(root,'calls'),'utf8'),'check\n');
});
test('dirty narration blocks export before starting subprocesses',async t=>{
 const {root,jobs}=await fixture(t,{dirty:true});const job=await finished(jobs,jobs.start('news','render').id);
 assert.equal(job.status,'failed');assert.match(job.error,/voz|narración/i);await assert.rejects(readFile(join(root,'calls')),{code:'ENOENT'});
});
test('serializes work per project and cancels running and queued work',async t=>{
 const {root,jobs}=await fixture(t,{slow:true});const first=jobs.start('news','check'),second=jobs.start('news','snapshot');
 await new Promise(r=>setTimeout(r,100));assert.equal(jobs.get(first.id).status,'running');assert.equal(jobs.get(second.id).status,'queued');
 jobs.cancel(second.id);assert.equal(jobs.get(second.id).status,'cancelled');jobs.cancel(first.id);
 assert.equal((await finished(jobs,first.id)).status,'cancelled');
 await new Promise(r=>setTimeout(r,50));assert.equal(await readFile(join(root,'calls'),'utf8'),'check\n');
});
test('rejects traversal, unknown job types and exposes defensive copies',async t=>{
 const {jobs}=await fixture(t);assert.throws(()=>jobs.start('../news','render'));assert.throws(()=>jobs.start('news','shell'));
 const job=jobs.start('news','check');job.logs.push('modified');assert.ok(!jobs.get(job.id).logs.includes('modified'));await finished(jobs,job.id);
});
test('voice job passes scene to configured adapter and persists the resulting audio',async t=>{
 const {root,store,project}=await fixture(t);let received;
 store.replaceAudio=async(id,input)=>{received=input;return {...project,revision:'voice-revision'};};
 const jobs=createJobs({root,store,generateVoice:async(p,index)=>{assert.equal(index,0);return {filename:'voz.wav',base64:'aA=='};}});
 const job=await finished(jobs,jobs.start('news','voice',{sceneIndex:0}).id);assert.equal(job.status,'succeeded');assert.equal(received.baseRevision,'abc');assert.equal(job.result.revision,'voice-revision');
 const missing=createJobs({root,store});const failed=await finished(missing,missing.start('news','voice',{sceneIndex:0}).id);assert.equal(failed.status,'failed');assert.match(failed.error,/conect|configur/i);
});
test('does not reuse the prior audio when narration was cleared',async t=>{
 const {root,store,project}=await fixture(t);project.episode.scenes[0].voiceDirty=true;project.episode.scenes[0].narration='';
 const jobs=createJobs({root,store});const job=await finished(jobs,jobs.start('news','render').id);assert.equal(job.status,'failed');assert.match(job.error,/voz|narración/i);
});
test('reads HyperFrames pct percentages and done/total progress events',async t=>{
 const {root,jobs,events}=await fixture(t);
 await writeFile(join(root,'scripts/run.mjs'),`console.log('@hf-progress '+JSON.stringify({code:'capture',done:1,total:100,pct:1}));console.log('@hf-progress '+JSON.stringify({code:'capture',done:38,total:100,pct:38}));console.log('@hf-progress '+JSON.stringify({code:'capture',done:7,total:10}));`);
 const job=await finished(jobs,jobs.start('news','check').id);assert.equal(job.status,'succeeded');
 for(const progress of [1,38,70])assert.ok(events.some(e=>e.job.progress===progress),`Missing actual HyperFrames progress ${progress}`);
});
async function stagedRenderScript(root) {
 await writeFile(join(root,'scripts/run.mjs'),`import {writeFile} from 'node:fs/promises';import {join} from 'node:path';const [type,id]=process.argv.slice(2);if(type==='render'){const index=process.argv.indexOf('--output');await writeFile(index>=0?process.argv[index+1]:join(process.cwd(),'out',id+'.mp4'),'new-render');console.log('render-written');await new Promise(r=>setTimeout(r,80));}`);
}
test('preserves the last valid MP4 and removes staging when revision changes during render',async t=>{
 const {root,store,project,exports}=await fixture(t);await writeFile(join(root,'out/news.mp4'),'previous-export');await stagedRenderScript(root);
 const jobs=createJobs({root,store,onEvent:({job})=>{if(job.logs.includes('render-written'))project.revision='edited-during-render';}});
 const job=await finished(jobs,jobs.start('news','render').id);assert.equal(job.status,'failed');assert.match(job.error,/cambió/);
 assert.equal(await readFile(join(root,'out/news.mp4'),'utf8'),'previous-export');assert.deepEqual(await readdir(join(root,'out')),['news.mp4']);assert.equal(exports.length,0);
});
test('preserves the last valid MP4 and removes staging when render is cancelled',async t=>{
 const {root,store,exports}=await fixture(t);await writeFile(join(root,'out/news.mp4'),'previous-export');await stagedRenderScript(root);let didCancel=false;
 const jobs=createJobs({root,store,onEvent:({job})=>{if(!didCancel&&job.logs.includes('render-written')){didCancel=true;jobs.cancel(job.id);}}});
 const job=await finished(jobs,jobs.start('news','render').id);assert.equal(job.status,'cancelled');
 assert.equal(await readFile(join(root,'out/news.mp4'),'utf8'),'previous-export');assert.deepEqual(await readdir(join(root,'out')),['news.mp4']);assert.equal(exports.length,0);
});
test('does not promote a staged render over a symlink destination',async t=>{
 const {root,store,exports}=await fixture(t);await writeFile(join(root,'outside.mp4'),'protected');await symlink(join(root,'outside.mp4'),join(root,'out/news.mp4'));
 const jobs=createJobs({root,store});const job=await finished(jobs,jobs.start('news','render').id);assert.equal(job.status,'failed');assert.match(job.error,/simbólicos/);assert.equal(await readFile(join(root,'outside.mp4'),'utf8'),'protected');assert.equal(exports.length,0);
});
test('requires a strict check so warnings block render',async t=>{
 const {root,jobs,exports}=await fixture(t);
 await writeFile(join(root,'scripts/run.mjs'),`import {writeFile} from 'node:fs/promises';const [type,...args]=process.argv.slice(2);await writeFile('calls',type);if(type==='check'&&args.includes('--strict')){console.error('Advertencia de contraste');process.exit(1);}`);
 const job=await finished(jobs,jobs.start('news','render').id);assert.equal(job.status,'failed');assert.ok(job.logs.some(line=>line.includes('Advertencia de contraste')));assert.equal(await readFile(join(root,'calls'),'utf8'),'check');assert.equal(exports.length,0);
});
test('close aborts active voice work, cancels queued jobs, and rejects new jobs',async t=>{
 const {root,store}=await fixture(t);let aborted=false;
 const jobs=createJobs({root,store,generateVoice:async(p,index,{signal})=>new Promise((resolve,reject)=>{signal.addEventListener('abort',()=>{aborted=true;reject(new Error('stopped'));},{once:true});})});
 assert.equal(typeof jobs.close,'function');const running=jobs.start('news','voice',{sceneIndex:0}),queued=jobs.start('news','check');
 while(jobs.get(running.id).status==='queued')await new Promise(r=>setTimeout(r,5));
 await Promise.all([jobs.close(),jobs.close()]);assert.equal(aborted,true);assert.equal(jobs.get(running.id).status,'cancelled');assert.equal(jobs.get(queued.id).status,'cancelled');assert.throws(()=>jobs.start('news','check'),e=>e.status===503);
});
test('close waits for SIGKILL escalation and leaves no detached worker descendants',async t=>{
 const {root,store}=await fixture(t);const jobs=createJobs({root,store});assert.equal(typeof jobs.close,'function');
 await writeFile(join(root,'scripts/run.mjs'),`import {spawn} from 'node:child_process';import {writeFile} from 'node:fs/promises';const child=spawn(process.execPath,['-e','process.on("SIGTERM",()=>{});process.send("ready");setInterval(()=>{},1000);'],{stdio:['ignore','ignore','ignore','ipc']});await new Promise(r=>child.once('message',r));await writeFile('pids',JSON.stringify({parent:process.pid,child:child.pid}));setInterval(()=>{},1000);`);
 const running=jobs.start('news','check');let pids;
 for(let i=0;i<100;i++){try{pids=JSON.parse(await readFile(join(root,'pids'),'utf8'));break;}catch{await new Promise(r=>setTimeout(r,10));}}
 assert.ok(pids,'Worker did not start');t.after(()=>{for(const pid of Object.values(pids)){try{process.kill(pid,'SIGKILL');}catch{}}});
 await jobs.close();assert.equal(jobs.get(running.id).status,'cancelled');
 for(const pid of Object.values(pids))assert.throws(()=>process.kill(pid,0),e=>e.code==='ESRCH',`Worker ${pid} survived close`);
});
