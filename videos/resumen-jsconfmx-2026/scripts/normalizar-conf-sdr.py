#!/usr/bin/env python3
"""Reconstruye copias HLG desde los originales a Rec.709 para el montaje SDR."""
from pathlib import Path
import json, subprocess, concurrent.futures
P=Path(__file__).resolve().parents[1]
items=json.loads((P/'assets/seleccion-conf.json').read_text())
def work(x):
    dest=P/x['path']
    if x['kind']!='video': return
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=color_transfer','-of','json',str(dest)]))
    if probe['streams'][0].get('color_transfer') not in ['arib-std-b67','smpte2084']: return
    vf=f"scale={x['width']}:{x['height']},zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,setsar=1"
    temp=dest.with_name(dest.stem+'-sdr.mp4')
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(x['source_start']),'-i',x['source'],'-t',str(x['duration']),'-vf',vf,'-r','30','-c:v','libx264','-preset','fast','-crf','18','-threads','2','-filter_threads','1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','160k','-movflags','+faststart','-y',str(temp)],check=True)
    temp.replace(dest)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-ss','0.7','-i',str(dest),'-frames:v','1','-q:v','3','-y',str(P/'assets/posters'/f'{dest.stem}.jpg')],check=True)
    print(dest.name,'→ SDR Rec.709',flush=True)
seen=set();unique=[]
for x in items:
    if x['path'] not in seen:unique.append(x);seen.add(x['path'])
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(work,unique))
