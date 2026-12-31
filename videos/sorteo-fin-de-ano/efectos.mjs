import {execFileSync} from 'node:child_process'
process.chdir(import.meta.dirname)
const cortes=[
// archivo, pico seco, velocidad, nivel relativo, instantes
['obturador1',.062,1,.19,[.31,10.30,20.03,36.23,47.07]],
['obturador3',.136,.86,.14,[4.90,15.06,25.93,38.55]],
['aire0',.30,1.08,.18,[.35,5.77,17.62,21.44,27.14,35.12,47.08]],
['aire3',.31,1.45,.15,[8.13,12.36,16.45,23.75,30.98,34.32,38.55,50.47]],
['brillo2',.031,.89,.092,[17.64,35.15,50.46]],
['brillo3',.05,.85,.062,[21.5,27.2]],
['obturador0',.175,1.46,.08,[39.78,42.25,44.2,45.44]]]
let inputs=[], filtros=[],lineas=[]
for(const [i,[name,pico,vel,vol,marcas]] of cortes.entries()){
  inputs.push('-i','assets/sonido/originales/'+name+'.mp3')
  let ramas=marcas.map((t,j)=>'[t'+i+'_'+j+']')
  filtros.push('['+i+':a]aresample=48000,asetrate='+Math.round(48000*vel)+',aresample=48000,volume='+vol+',asplit='+ramas.length+ramas.join(''))
  ramas.forEach((r,j)=>{
    let k='[e'+i+'_'+j+']'
    filtros.push(r+'adelay='+Math.round((marcas[j]-pico/vel)*1000)+':all=1'+k)
    lineas.push(k)
  })
}
filtros.push(lineas.join('')+'amix=inputs='+lineas.length+':normalize=0,apad=whole_dur=51.434,atrim=end=51.434,afade=t=out:st=51.08:d=0.32[fx]')
execFileSync('ffmpeg',['-y','-v','error',...inputs,'-filter_complex',filtros.join(';'),'-map','[fx]','assets/sonido/efectos.wav'])
