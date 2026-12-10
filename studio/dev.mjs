import {createServer as createViteServer} from 'vite';
import {createStudioServer} from './server/index.mjs';
const app=createStudioServer();
const vite=await createViteServer({configFile:new URL('./vite.config.ts',import.meta.url).pathname,server:{strictPort:true}});
async function listen(){await new Promise((r,e)=>{app.server.once('error',e);app.server.listen(4310,'127.0.0.1',()=>{app.server.off('error',e);r();});});await vite.listen();console.log('\nMotion Studio · http://127.0.0.1:5173\nCtrl+C para detener el estudio.\n');}
let stopping=false;async function stop(){if(stopping)return;stopping=true;await vite.close();await app.close();}
for(const signal of ['SIGINT','SIGTERM'])process.on(signal,()=>void stop().then(()=>process.exit(0)));
try{await listen();}catch(e){console.error('No se pudo iniciar Motion Studio:',e.message);await stop();process.exitCode=1;}
