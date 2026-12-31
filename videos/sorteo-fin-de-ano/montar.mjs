import {existsSync, readFileSync, writeFileSync} from 'node:fs'
import {join} from 'node:path'
process.chdir(import.meta.dirname)
const datos = file => JSON.parse(readFileSync(file,'utf8'))
const palabras=datos('palabras.json')
const posiciones=datos('assets/corona.json')
const redondear = n=>Number(n.toFixed(6))
const longitud=1543/30
// Las coordenadas de dirección se miden en los 720 × 1280 originales.
const escenas=[
 ['sorteo',0,4.9,[
   ['Sorteo','serif',351,268,220,0],
   ['FIN DE','apoyo',181,395,43,.37],['AÑO','apoyo',519,395,43,.47]]],
 ['encuentro',4.9,10.3,[
   ['más de','apoyo',349,207,42,5.27,7.84],
   ['4 horas','serif',350,290,172,5.69,7.84],
   ['locura','clave',343,310,119,8.88,9.57]]],
 ['entrega',10.3,15.07,[
   ['premios','serif',360,304,169,12.23,14.64]]],
 ['regalo',15.07,20.03,[
   ['Regalo','serif',315,291,199,17.49,19.79]]],
 ['qvapay',20.03,25.93,[
   ['$50','cifra',343,269,196,21.34,22.78],
   ['QvaPay','marca',350,270,80,22.78],
   ['$10','apoyo',165,402,55,23.74],['por ganador','apoyo',522,410,32,24.29]]],
 ['credito',25.93,34.35,[
   ['$200','cifra',352,267,191,27.05,30.67],
   ['OpenAI','serif',319,304,164,30.9],
   ['2 premios','apoyo',147,416,34,31.04],['de $100','apoyo',485,416,38,31.68]]],
 ['total',34.35,36.23,[
   ['7','cifra',166,364,181,35.01],['premios','serif',488,352,67,35.29]]],
 ['participa',36.23,38.55,[
   ['participar','clave',345,326,99,36.45,38.24]]],
 ['indicaciones',38.55,47.07,[
   ['Para participar','titulo',360,225,96,38.56],
   ['Sigue a','paso',208,336,43,38.73],['ElFrontend','marca',442,336,46,39.62],
   ['QvaPay','marca',212,429,47,42.19],['y','paso',359,429,37,43.86],['elTOQUE','marca toque-completa',499,429,44,43.94],
   ['y comenta este post.','paso accion',360,534,44,44.78]]],
 ['cierre',47.07,longitud,[
   ['Felicidades','serif',332,309,130,47.08,49.69],
   ['Éxitos','serif',336,306,184,50.35]]]
]
// Momento, ancho de la ventana, borde izquierdo y superior, tiempo hasta alcanzar el encuadre.
const camara=[
 [0,594,68,35,0],[.32,643,31,18,1.38],
 [4.9,691,16,12,0],[5.73,571,60,56,0],[6.34,675,23,22,1.49],
 [8.13,565,58,68,0],[10.3,681,16,17,0],[12.31,591,48,39,0],[13.07,662,24,24,1.38],
 [15.07,552,34,84,0],[16.46,667,14,15,0],[17.61,614,8,29,.36],
 [20.0,677,14,17,0],[21.43,582,45,38,0],[22.62,666,17,22,.98],
 [23.74,635,30,25,0],[25.93,683,17,18,0],[27.14,574,48,35,0],[28.25,663,22,13,1.52],
 [30.98,609,9,28,0],[32.51,652,16,16,1.45],[34.30,658,25,19,0],[35.12,568,55,94,0],
 [36.23,663,15,18,0],[38.55,640,12,-298,0],[41.15,583,24,-254,0],[43.05,640,12,-298,0],
 [44.77,613,20,-280,0],[47.07,656,12,18,0],[48.44,585,35,45,0],[49.25,666,14,15,1.65]
]
const plantilla=(id,contenido,js)=>`<!doctype html>
<html lang="es"><body><template>
<div data-composition-id="${id}" data-width="1080" data-height="1920">
${contenido}
</div>
<script>
const tl=gsap.timeline({paused:true});
${js}
window.__timelines["${id}"]=tl;
</script>
</template></body></html>\n`
const anfitrion=(id,inicio,fin,pista)=>`<div id="slot-${id}" class="clip plano" data-start="${inicio}" data-duration="${redondear(fin-inicio)}" data-track-index="${pista}" data-composition-id="${id}" data-composition-src="compositions/${id}.html" data-width="1080" data-height="1920"></div>`
function componer(dir,seg){
 const guardar=(file,s)=>writeFileSync(join(dir,file),s)
 const lista=escenas.filter(e=>e[1]<seg)
 let fondo=[],frente=[],voz=[],movimientos=[]
 if (dir !== '.') guardar('reel.css',readFileSync('reel.css','utf8').split('@font-face{font-family:"Space Grotesk"')[0])
 for(const [id,inicio,to,lineas] of lista){
   const fin=Math.min(to,seg),doble=id==='indicaciones'
   let html=[],js=[],sub=[],loc=[]
   for(const [i,[texto,estilo,x,y,tamano,entrada,salida]] of lineas.entries()){
     if(entrada>=fin)continue
     const clase=id+'-letra-'+i
     let contenido=texto
     if(estilo.startsWith('marca')){
       if(texto==='elTOQUE') contenido='<img class="toque" src="assets/marcas/eltoque.png" width="400" height="400" alt="elTOQUE">'
       else {
         const [archivo,claseImagen]=texto==='ElFrontend'?['elfrontend.svg','elf']:['qvapay.png','qva']
         contenido='<img class="'+claseImagen+'" src="assets/marcas/'+archivo+'" width="110" height="110" alt="">'+texto
       }
     }
     html.push(`<div class="renglon" style="left:${x*1.5}px;top:${y*1.5}px;font-size:${tamano*1.5}px"><span class="tinta ${estilo} ${clase}">${contenido}</span></div>`)
     if(entrada===0)js.push('tl.fromTo(".sorteo-letra-0",{scale:.8,y:-54},{scale:1,y:0,duration:1,ease:"power2.out"},0);')
     if(entrada>0)js.push(`tl.fromTo(".${clase}",{opacity:0,y:${doble?16:26},filter:"blur(7px)"},{opacity:1,y:0,filter:"blur(0px)",duration:${doble?.21:.28},ease:"power3.out"},${redondear(entrada-inicio)});`)
     if(salida && salida<fin)js.push(`tl.to(".${clase}",{opacity:0,y:-11,duration:0.1,ease:"power2.in"},${redondear(salida-inicio-.10)});`)
   }
   if(doble)html=['<div id="indicaciones"><div id="papel">',...html,'</div><div id="franja"></div></div>']
   guardar('compositions/'+id+'.html',plantilla(id,html.join('\n'),js.join('\n')))
   ;(doble?frente:fondo).push(anfitrion(id,inicio,fin,doble?4:3))
   for(const [k,[at,frase]] of palabras.entries()){
     const until=Math.min(fin,palabras[k+1]?.[0]??seg)
     if(!frase||at>=fin||until<=inicio)continue
     const clase=id+'-voz-'+k
     sub.push(`<div class="voz ${clase} ${doble?'en-franja':''}">${frase}</div>`)
     loc.push(`tl.set(".${clase}",{opacity:1},${redondear(Math.max(0,at-inicio))}).set(".${clase}",{opacity:0},${redondear(until-inicio)});`)
   }
   if(sub.length){
     guardar('compositions/voz-'+id+'.html',plantilla('voz-'+id,sub.join('\n'),loc.join('\n')))
     voz.push(anfitrion('voz-'+id,inicio,fin,6))
   }
 }
 for(const [at,ancho,x,y,dur] of camara){
   if(at>=seg)continue
   const z=720/ancho,params={x:redondear(-x*z*1.5),y:redondear(-y*z*1.5),scale:redondear(z)}
   if(dur)Object.assign(params,{duration:dur,ease:'power2.out'})
   movimientos.push(`tl.${dur?'to':'set'}("#camara",${JSON.stringify(params)},${at});`)
 }
 const ticks=posiciones.slice(0,Math.round(seg*30))
 guardar('assets/traza.js','window.traza='+JSON.stringify(ticks)+';\n')
 // Conservar la automatización de carve.mjs al ajustar el montaje visual.
 const indice=join(dir,'index.html')
 const previo=existsSync(indice)?readFileSync(indice,'utf8'):''
 const cama=previo.match(/<audio id="musica"[^>]*>/)?.[0]??''
 const mezcla=cama.match(/ data-(?:fx-carve|fx-chain|automation)="[^"]*"/g)?.join('')??''
 const pista=(id,archivo,nivel,rol,duracion=seg)=>`<audio id="${id}" class="clip" data-timeline-role="${rol}" data-start="0" data-duration="${redondear(duracion)}" data-track-index="${nivel[0]}" data-volume="${nivel[1]}" src="assets/sonido/${archivo}"${rol==='music'?mezcla:''}></audio>`
 guardar('index.html',`<!doctype html>
<html lang="es" data-resolution="portrait">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=1080,height=1920">
<title>Sorteo de fin de año · Contraluz</title>
<link rel="stylesheet" href="reel.css">
<script src="assets/vendor/gsap.min.js"></script>
<script src="assets/traza.js"></script>
</head><body>
<main id="reel" data-composition-id="main" data-start="0" data-duration="${redondear(seg)}" data-width="1080" data-height="1920" data-fps="30">
<div id="camara" data-layout-allow-overflow>
<video id="toma" class="clip" muted playsinline src="assets/tomas/natural.mp4" data-start="0" data-duration="${redondear(seg)}" data-track-index="0"></video>
<div id="pared">
${fondo.join('\n')}
</div></div>
${frente.join('\n')}
${voz.join('\n')}
${pista('voz','voz.wav',[1,1],'voiceover')}
${pista('musica','musica.mp3',[2,.232],'music',Math.min(51.4,seg))}
${pista('efectos','efectos.wav',[7,.93],'sfx')}
</main>
<script>
const tl=gsap.timeline({paused:true});
${movimientos.join('\n')}
// Recortar solo la tinta. El vídeo permanece continuo. La curva sigue la costura y el giro de la gorra.
const pared=document.getElementById("pared"),traza=window.traza;
const reloj={frame:0};
function ocultar(){
 const f=Math.min(traza.length-1,Math.max(0,Math.round(reloj.frame)));
 const [cx,cy,grados]=traza[f],a=grados*Math.PI/180;
 const k=1.5*(1+.29*Math.max(0,1-f/27));
 const p=(x,y)=>[(cx*1.5+k*(x*Math.cos(a)-y*Math.sin(a))).toFixed(1),(cy*1.5+k*(x*Math.sin(a)+y*Math.cos(a))).toFixed(1)].join(" ");
 const d="M0 0H1080V1920H0Z M"+p(-75,168)+" L"+p(-74,78)+" Q"+p(-73,4)+" "+p(0,0)+" Q"+p(73,2)+" "+p(74,81)+" L"+p(75,168)+"Z";
 pared.style.clipPath='path(evenodd, "'+d+'")';
}
ocultar();
tl.to(reloj,{frame:traza.length-1,duration:(traza.length-1)/30,ease:"none",onUpdate:ocultar},0);
window.__timelines["main"]=tl;
</script></body></html>\n`)
}
componer('.',longitud)
componer('../muestra-contraluz',8)
