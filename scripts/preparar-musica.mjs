/** Cama musical: análisis HyperFrames 0.8.173 y render offline de EQ RBJ.
 * Ejecutar desde la raíz. No procesa ni cambia la voz aprobada.
 */
import {readFileSync,writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const root=resolve('videos/resumen-jsconfmx-2026'),dir=resolve(root,'assets/music');
const C=await import(pathToFileURL(resolve(dir,'runtime/package/dist/audioCarve.js')));
const timeline=JSON.parse(readFileSync(resolve(root,'timeline-audio.json'),'utf8'));
const narration=timeline.narration ?? 'assets/vo/aprobado/v2/voz-completa-v2.mp3';
const sr=48000, frames=Math.round(timeline.duration*sr), duration=frames/sr;
function decode(file,channels){let b=execFileSync('ffmpeg',['-v','error','-i',file,'-ar',String(sr),'-ac',String(channels),'-f','f32le','-'],{maxBuffer:300*1024*1024});return new Float32Array(b.buffer,b.byteOffset,b.byteLength/4);}
// Reconstruir la base para que el final y el análisis sigan la duración real.
const loop=readFileSync(resolve(dir,'loop-filter.txt'),'utf8').replace(/end_sample=\d+/,`end_sample=${frames}`);
writeFileSync(resolve(dir,'loop-filter.txt'),loop);
execFileSync('ffmpeg',['-v','error','-y','-i','/Users/chao/Documents/youtube/Videos/JSConf 2026/dia 2/background.mp3','-filter_complex',loop,'-map','[out]','-c:a','pcm_f32le',resolve(dir,'bed-base.wav')]);
const voice=decode(resolve(root,narration),1);
const bedMono=decode(resolve(dir,'bed-base.wav'),1);
const profile=C.carveProfile(.8),bands=C.analyseCarveBands(voice,sr,profile),dynamics=C.analyseCarveDynamics(voice,sr,bands),duck=C.analyseCarveDuck(voice,bedMono,sr,profile,0);
const report={source:'/Users/chao/Documents/youtube/Videos/JSConf 2026/dia 2/background.mp3',voice:narration,duration,frames,sampleRate:sr,channels:2,strength:.8,profile,bands,dynamics,duck,baseGainDb:-18,postGainDb:-3,fadeIn:1,fadeOut:3,loopCrossfade:1,analysis:'@hyperframes/core 0.8.173 analyseCarveBands/analyseCarveDynamics/analyseCarveDuck',render:'RBJ peaking biquads, gain interpolated from canonical envelopes; coefficients refreshed every128samples; linear fades; voice unchanged',instrumentalCheck:'Whisper base analyzed full60s and returned only (upbeat music), no lyrics. No claim of perceptual listening.'};
writeFileSync(resolve(dir,'carve-analysis.json'),JSON.stringify(report,null,2));
console.log('bands',bands,'duck points',duck.length);
const audio=decode(resolve(dir,'bed-base.wav'),2);
function envelope(points){let i=0;return t=>{if(!points?.length)return 0;while(i<points.length-2&&points[i+1].t<t)i++;let a=points[i],b=points[Math.min(i+1,points.length-1)];return t<=a.t?a.v:b.t<=a.t?b.v:a.v+(b.v-a.v)*Math.min(1,(t-a.t)/(b.t-a.t));};}
const filters=bands.map((b,i)=>({b,level:envelope(dynamics[i].points),state:[{z1:0,z2:0},{z1:0,z2:0}]}));
const duckAt=envelope(duck),trim=10**(-3/20);
function coefficients(freq,q,gain){const A=10**(gain/40),w=2*Math.PI*freq/sr,alpha=Math.sin(w)/(2*q),cs=Math.cos(w),a0=1+alpha/A;return [(1+alpha*A)/a0,-2*cs/a0,(1-alpha*A)/a0,-2*cs/a0,(1-alpha/A)/a0];}
let peak=0;
for(let start=0;start<frames;start+=128){let time=start/sr, end=Math.min(start+128,frames);for(const f of filters){f.co=coefficients(f.b.freq,f.b.q,f.level(time));}
 for(let n=start;n<end;n++){let t=n/sr,gain=10**(duckAt(t)/20)*trim*Math.min(1,t,Math.max(0,(duration-t)/3));for(let ch=0;ch<2;ch++){let x=audio[n*2+ch]??0;for(const f of filters){const [b0,b1,b2,a1,a2]=f.co,s=f.state[ch];let y=b0*x+s.z1;s.z1=b1*x-a1*y+s.z2;s.z2=b2*x-a2*y;x=y;}x*=gain;if(!Number.isFinite(x))throw Error('Nonfinite at '+n);audio[n*2+ch]=x;peak=Math.max(peak,Math.abs(x));}}
}
const raw=resolve(dir,'bed-final.f32');writeFileSync(raw,Buffer.from(audio.buffer,audio.byteOffset,frames*2*4));
execFileSync('ffmpeg',['-v','error','-y','-f','f32le','-ar',String(sr),'-ac','2','-i',raw,'-c:a','pcm_s24le',resolve(dir,'bed-final.wav')]);
execFileSync('ffmpeg',['-v','error','-y','-i',resolve(dir,'bed-final.wav'),'-c:a','libmp3lame','-b:a','192k',resolve(dir,'bed-final.mp3')]);
console.log('DONE',duration,'peak dBFS',20*Math.log10(peak));
