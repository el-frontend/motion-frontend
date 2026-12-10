#!/usr/bin/env python3
"""Añade mezcla final y capítulos al render, sin recodificar la imagen."""
from pathlib import Path
import json, subprocess, argparse
P=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--render',required=True);ap.add_argument('--music');a=ap.parse_args()
render=Path(a.render).resolve()
j=json.loads((P/'timeline-audio.json').read_text())
lines=[';FFMETADATA1','title=De La Habana a JSConf México 2026','artist=El Frontend']
youtube=[]
for i,c in enumerate(j['chapters']):
    start=c['start'];end=j['chapters'][i+1]['start'] if i+1<len(j['chapters']) else j['duration']
    title={0:'¿Valió la pena volver?',1:'Volver desde Cuba',8:'Gracias, JSConf México'}.get(i,c['title'])
    lines+=['[CHAPTER]','TIMEBASE=1/1000',f'START={round(start*1000)}',f'END={round(end*1000)}',f'title={title}']
    youtube.append(f'{int(start)//60}:{int(start)%60:02d} {title}')
metadata=P/'qa/capitulos.ffmetadata';metadata.write_text('\n'.join(lines)+'\n')
(P/'capitulos-youtube.txt').write_text('\n'.join(youtube)+'\n')
temp=render.with_name(render.stem+'-mezcla.mp4')
cmd=['ffmpeg','-hide_banner','-loglevel','warning','-i',str(render),'-i',str(P/j.get('narration','assets/vo/aprobado/v2/voz-completa-v2.mp3'))]
if a.music:
    cmd+=['-i',str(P/a.music),'-i',str(metadata),'-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]','-map','0:v:0','-map','[a]','-map_metadata','3','-map_chapters','3']
else:
    cmd+=['-i',str(metadata),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2']
cmd+=['-c:v','copy','-c:a','aac','-b:a','256k','-t',str(j['duration']),'-movflags','+faststart','-y',str(temp)]
subprocess.run(cmd,check=True)
temp.replace(render)
print(render)
