import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp, mkdir, writeFile, readFile, symlink, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createStore} from './store.mjs';

async function fixture(t) {
 const root=await mkdtemp(join(tmpdir(),'motion-store-')); t.after(()=>rm(root,{recursive:true,force:true}));
 for (const folder of ['videos/news','videos/legacy','styles/noticias-liquid-glass','out']) await mkdir(join(root,folder),{recursive:true});
 await writeFile(join(root,'styles/noticias-liquid-glass/frame.md'),'---\nname: Liquid Glass\ndescription: Cristal\ncolors:\n  background: "#121316"\n  accent: "#FF5838"\n---\n');
 await writeFile(join(root,'videos/news/frame.md'),'---\nname: Liquid Glass\n---\n');
 const episode={series:'Noticias',scenes:[{kind:'intro',duration:4,narration:'Primera noticia',audio:'assets/one.wav',voiceDuration:3},{kind:'metric',duration:6,narration:'Segunda noticia',audio:'assets/two.wav',voiceDuration:5}]};
 const captions=[{start:0,end:3,text:'Primera noticia'},{start:4,end:9,text:'Segunda noticia'}];
 await writeFile(join(root,'videos/news/episode.json'),JSON.stringify(episode));
 await writeFile(join(root,'videos/news/captions.json'),JSON.stringify(captions));
 await writeFile(join(root,'videos/legacy/index.html'),'<html></html>');
 return {root,store:createStore(root)};
}

test('lists structured and legacy projects and reads the saved style catalogue',async t=>{
 const {store}=await fixture(t); const projects=await store.listProjects();
 assert.equal(projects.find(p=>p.id==='legacy').editable,false);
 const project=projects.find(p=>p.id==='news'); assert.equal(project.editable,true); assert.ok(project.revision);
 const styles=await store.listStyles(); assert.equal(styles[0].name,'Liquid Glass'); assert.equal(styles[0].colors.accent,'#FF5838');
});
test('saves, detects stale revisions, preserves captions and restores history',async t=>{
 const {store,root}=await fixture(t); const original=await store.getProject('news');
 const episode=structuredClone(original.episode); episode.scenes[0].titleLines=['Nuevo título'];
 const saved=await store.saveProject('news',{baseRevision:original.revision,episode,captions:original.captions,title:'Actualizado',styleId:'noticias-liquid-glass'});
 assert.notEqual(saved.revision,original.revision); assert.equal(saved.episode.scenes[0].voiceDirty,undefined);
 assert.deepEqual(JSON.parse(await readFile(join(root,'videos/news/episode.json'),'utf8')),saved.episode);
 await assert.rejects(store.saveProject('news',{baseRevision:original.revision,episode}),e=>e.status===409&&e.current.revision===saved.revision);
 const history=await store.history('news'); assert.ok(history.some(v=>v.revision===original.revision));
 const restored=await store.restore('news',history.find(v=>v.revision===original.revision).id,saved.revision);
 assert.equal(restored.episode.scenes[0].titleLines,undefined);
});
test('serializes concurrent saves so only one writer with the same base can succeed',async t=>{
 const {store}=await fixture(t); const p=await store.getProject('news');
 const outcomes=await Promise.allSettled(['Uno','Dos'].map(title=>store.saveProject('news',{baseRevision:p.revision,title})));
 assert.equal(outcomes.filter(r=>r.status==='fulfilled').length,1); assert.equal(outcomes.find(r=>r.status==='rejected').reason.status,409);
});
test('remaps unchanged captions by scene and marks changed narration pending',async t=>{
 const {store}=await fixture(t); const p=await store.getProject('news'); const episode=structuredClone(p.episode);
 episode.scenes[0].duration=8; episode.scenes[0].narration='Voz nueva';
 const saved=await store.saveProject('news',{baseRevision:p.revision,episode,captions:p.captions});
 assert.deepEqual(saved.captions.map(c=>[c.start,c.end]),[[0,6],[8,13]]); assert.equal(saved.episode.scenes[0].voiceDirty,true);
 assert.equal(saved.episode.scenes[1].voiceDirty,undefined);
});
test('rejects invalid caption times, malformed audio paths, traversal and symlink projects',async t=>{
 const {store,root}=await fixture(t); const p=await store.getProject('news');
 for(const captions of [[{start:3,end:2,text:'x'}],[{start:0,end:5,text:'x'},{start:4,end:6,text:'y'}],[{start:0,end:Infinity,text:'x'}]]) await assert.rejects(store.saveProject('news',{baseRevision:p.revision,captions}),e=>e.status===400);
 const episode=structuredClone(p.episode); episode.scenes[0].audio='../../outside.mp3';
 await assert.rejects(store.saveProject('news',{baseRevision:p.revision,episode}),e=>e.status===400);
 await assert.rejects(store.getProject('../news'),e=>e.status===400);
 await symlink(join(root,'videos/news'),join(root,'videos/linked'));
 await assert.rejects(store.getProject('linked'),e=>e.status===400);
 await symlink(join(root,'videos/news/episode.json'),join(root,'videos/legacy/episode.json'));
 await assert.rejects(store.getProject('legacy'),e=>e.status===400);
});
test('creates factual drafts without inventing narration or overwriting existing projects',async t=>{
 const {store}=await fixture(t); const p=await store.createProject({title:'Mi boletín',brief:'Un hecho aportado.\nOtro hecho aportado.',styleId:'noticias-liquid-glass',duration:12});
 assert.equal(p.title,'Mi boletín'); assert.equal(p.episode.scenes.map(s=>s.narration).join('\n'),'Un hecho aportado.\nOtro hecho aportado.');
 assert.equal(p.episode.scenes.reduce((n,s)=>n+s.duration,0),12); assert.ok(p.episode.scenes.every(s=>s.voiceDirty));
 assert.notEqual((await store.createProject({title:'Mi boletín',brief:'Texto',styleId:'noticias-liquid-glass',duration:4})).id,p.id);
});
test('audio replacement probes real audio, shifts later captions and preserves previous takes',async t=>{
 const {store,root}=await fixture(t); const p=await store.getProject('news');
 const samples=8000*5; const wav=Buffer.alloc(44+samples*2); wav.write('RIFF'); wav.writeUInt32LE(wav.length-8,4); wav.write('WAVEfmt ',8); wav.writeUInt32LE(16,16); wav.writeUInt16LE(1,20); wav.writeUInt16LE(1,22); wav.writeUInt32LE(8000,24); wav.writeUInt32LE(16000,28); wav.writeUInt16LE(2,32); wav.writeUInt16LE(16,34); wav.write('data',36); wav.writeUInt32LE(samples*2,40);
 const saved=await store.replaceAudio('news',{sceneIndex:0,filename:'voz.wav',base64:wav.toString('base64'),baseRevision:p.revision});
 assert.equal(saved.episode.scenes[0].voiceDuration,5); assert.equal(saved.episode.scenes[0].voiceDirty,false); assert.ok(saved.episode.scenes[0].duration>=5);
 assert.equal(saved.captions[1].start,saved.episode.scenes[0].duration);
 assert.ok((await readFile(join(root,'videos/news',saved.episode.scenes[0].audio))).equals(wav));
 await assert.rejects(store.replaceAudio('news',{sceneIndex:0,filename:'../voz.wav',base64:'aA=='}),e=>e.status===400);
});
test('external file edits invalidate prior revisions rather than being overwritten',async t=>{
 const {store,root}=await fixture(t);const p=await store.getProject('news');const episode=structuredClone(p.episode);episode.scenes[0].titleLines=['Edición externa'];
 await writeFile(join(root,'videos/news/episode.json'),JSON.stringify(episode));
 await assert.rejects(store.saveProject('news',{baseRevision:p.revision,title:'Desde navegador'}),e=>e.status===409&&e.current.episode.scenes[0].titleLines[0]==='Edición externa');
});
test('refuses incoherent timing edits when captions cross scene boundaries',async t=>{
 const {store}=await fixture(t);let p=await store.getProject('news');p=await store.saveProject('news',{baseRevision:p.revision,captions:[{start:3,end:5,text:'Cruza dos escenas'}]});
 const episode=structuredClone(p.episode);episode.scenes[0].duration=5;
 await assert.rejects(store.saveProject('news',{baseRevision:p.revision,episode}),e=>e.status===400&&/cruza escenas/.test(e.message));
});
test('uses a rendered scene as the style poster when the saved sample exists',async t=>{
 const {store,root}=await fixture(t);await mkdir(join(root,'videos/muestra-noticias-liquid-glass/qa'),{recursive:true});await writeFile(join(root,'videos/muestra-noticias-liquid-glass/qa/render-2s.png'),'png');
 assert.equal((await store.listStyles())[0].posterUrl,'/files/videos/muestra-noticias-liquid-glass/qa/render-2s.png');
});
test('detects externally changed narration against the persisted audio take',async t=>{
 const {store,root}=await fixture(t);let p=await store.getProject('news');p=await store.saveProject('news',{baseRevision:p.revision,title:'Con una revisión guardada'});
 const episode=structuredClone(p.episode);episode.scenes[0].narration='Narración editada por el agente';await writeFile(join(root,'videos/news/episode.json'),JSON.stringify(episode));
 const reopened=await createStore(root).getProject('news');assert.equal(reopened.episode.scenes[0].voiceDirty,true);
});
test('clearing narration still invalidates the previous spoken take',async t=>{
 const {store}=await fixture(t);const p=await store.getProject('news');const episode=structuredClone(p.episode);episode.scenes[0].narration='';
 const saved=await store.saveProject('news',{baseRevision:p.revision,episode});assert.equal(saved.episode.scenes[0].voiceDirty,true);
});
test('invalidates a mixed audio master when narration, duration, audio path or offset changes',async t=>{
 for(const [field,value] of [['narration','Nueva narración'],['duration',5],['audio','assets/new.wav'],['audioOffset',0.5]]) {
  const {store,root}=await fixture(t);let p=await store.getProject('news');p.episode.audioMaster='assets/master.wav';await writeFile(join(root,'videos/news/episode.json'),JSON.stringify(p.episode));p=await store.getProject('news');
  const episode=structuredClone(p.episode);episode.scenes[0][field]=value;
  const saved=await store.saveProject('news',{baseRevision:p.revision,episode});assert.equal(saved.episode.audioMaster,undefined,`Master remained after ${field} edit`);
 }
});
test('preserves a mixed audio master after title, caption and style edits',async t=>{
 const {store,root}=await fixture(t);let p=await store.getProject('news');p.episode.audioMaster='assets/master.wav';await writeFile(join(root,'videos/news/episode.json'),JSON.stringify(p.episode));
 await mkdir(join(root,'styles/noticias-modern-editorial'),{recursive:true});await writeFile(join(root,'styles/noticias-modern-editorial/frame.md'),'---\nname: Editorial\n---\n');
 p=await store.getProject('news');const episode=structuredClone(p.episode);episode.scenes[0].titleLines=['Un título visual'];const captions=structuredClone(p.captions);captions[0].text='Ortografía corregida';
 const saved=await store.saveProject('news',{baseRevision:p.revision,title:'Otro nombre',episode,captions,styleId:'noticias-modern-editorial'});assert.equal(saved.episode.audioMaster,'assets/master.wav');
});
