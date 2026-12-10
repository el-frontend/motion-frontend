#!/usr/bin/env python3
"""Nueva grabación del inicio: cortes en pausas medidas, sin cambiar velocidad."""
from pathlib import Path
import json,re,subprocess
P=Path(__file__).resolve().parents[1]
D=P/'assets/vo/edicion-v3'; O=P/'assets/vo/versiones/v3'; O.mkdir(parents=True,exist_ok=True)
source=D/'original.wav'
def run(a):return subprocess.run(a,check=True,capture_output=True,text=True)
def duration(f):return float(run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(f)]).stdout)
def subtract(spans,a,b):
 out=[]
 for s,e in spans:
  if b<=s or a>=e:out.append((s,e));continue
  if s<a:out.append((s,a))
  if b<e:out.append((b,e))
 return out
decisions=[
 {'chapter':0,'trim':[4.46,21.65],'remove':[],'pauses':[],'note':'Gancho completo, velocidad natural.'},
 {'chapter':1,'trim':[25.02,54.51],'remove':[[44.50,50.38]],'pauses':[[34.598,35.391,.55]],'note':'Conservar segunda toma completa de Esta vez decidí volver; retirar primer reinicio y su Y si incompleto.'},
 {'chapter':2,'trim':[57.55,97.73],'remove':[],'pauses':[[66.173,67.357,.5],[77.161,78.919,.65],[83.946,86.336,.5],[91.993,93.004,.5]],'note':'Acortar centros de esperas largas. Fecha correcta 27 confirmada por el usuario; recuperar esa frase de V2.'}
]
report=[]
for d in decisions:
 spans=[tuple(d['trim'])]
 for a,b in d['remove']:spans=subtract(spans,a,b)
 for a,b,keep in d['pauses']:spans=subtract(spans,a+keep/2,b-keep/2)
 graph=[];mapping=[];t=0
 for n,(a,b) in enumerate(spans):
  graph.append(f'[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st={b-a-.004}:d=0.004[s{n}]')
  mapping.append({'source_start':a,'source_end':b,'output_start':t,'output_end':t+b-a});t+=b-a
 graph.append(''.join(f'[s{n}]' for n in range(len(spans)))+f'concat=n={len(spans)}:v=0:a=1[out]')
 i=d['chapter']; dry=D/f'montaje-{i}.wav';f=D/f'filtros-{i}.txt';f.write_text(';\n'.join(graph))
 run(['ffmpeg','-v','error','-y','-i',str(source),'-filter_complex_script',str(f),'-map','[out]','-c:a','pcm_s24le',str(dry)])
 log=run(['ffmpeg','-hide_banner','-i',str(dry),'-af','loudnorm=I=-18:TP=-2:LRA=11:print_format=json','-f','null','-']).stderr
 stats=json.JSONDecoder().raw_decode(log[log.rfind('{'):])[0]
 norm=('loudnorm=I=-18:TP=-2:LRA=11:linear=true:print_format=json:'+f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}")
 log=run(['ffmpeg','-hide_banner','-y','-i',str(dry),'-af',norm,'-ar','48000','-c:a','pcm_s24le',str(O/f'vo-{i}.wav')]).stderr
 (D/f'nivel-{i}.log').write_text(log)
 run(['ffmpeg','-v','error','-y','-i',str(O/f'vo-{i}.wav'),'-c:a','libmp3lame','-b:a','192k',str(O/f'vo-{i}.mp3')])
 report.append({**d,'spans':mapping,'duration':duration(O/f'vo-{i}.wav'),'tempo':1,'normalization':stats})
 print(i,report[-1]['duration'])
# La nueva lectura dice 26; el usuario confirmó 27. Empalme en el silencio
# entre la fecha y Aeropuerto, sin sintetizar ni cambiar el resto de la toma.
fixed=D/'ida-fecha-corregida.wav'
run(['ffmpeg','-v','error','-y','-i',str(P/'assets/vo/aprobado/v2/vo-2.wav'),'-i',str(O/'vo-2.wav'),'-filter_complex','[0:a]atrim=end=1.4,asetpts=PTS-STARTPTS,afade=t=out:st=1.395:d=0.005[a];[1:a]atrim=start=1.45,asetpts=PTS-STARTPTS,afade=t=in:d=0.005[b];[a][b]concat=n=2:v=0:a=1[out]','-map','[out]','-c:a','pcm_s24le',str(fixed)])
fixed.replace(O/'vo-2.wav')
run(['ffmpeg','-v','error','-y','-i',str(O/'vo-2.wav'),'-c:a','libmp3lame','-b:a','192k',str(O/'vo-2.mp3')])
report[2]['date_patch']={'source':'assets/vo/aprobado/v2/vo-2.wav','source_range':[0,1.4],'replaces_v3_range':[0,1.45],'confirmation':'Usuario: 27 de octubre'}
report[2]['duration']=duration(O/'vo-2.wav')
(D/'edicion.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
paths=[O/f'vo-{i}.wav' if i<3 else P/f'assets/vo/aprobado/v2/vo-{i}.wav' for i in range(9)]
def concat(paths,output,gap_after_last=0):
 args=[];filters=[]
 for i,p in enumerate(paths):
  args+=['-i',str(p)];filters.append(f'[{i}:a]apad=pad_dur={.7 if i<len(paths)-1 else gap_after_last}[p{i}]')
 filters.append(''.join(f'[p{i}]' for i in range(len(paths)))+f'concat=n={len(paths)}:v=0:a=1[out]')
 run(['ffmpeg','-v','error','-y',*args,'-filter_complex',';'.join(filters),'-map','[out]','-c:a','pcm_s24le',str(output)])
 run(['ffmpeg','-v','error','-y','-i',str(output),'-c:a','libmp3lame','-b:a','192k',str(output.with_suffix('.mp3'))])
concat(paths[:3],O/'inicio-v3.wav')
concat(paths,O/'voz-completa-v3.wav')
old=json.loads((P/'timeline-audio.json').read_text());timeline={**old,'audio_version':3,'status':'Nueva grabación integrada; fecha 27 de octubre confirmada por el usuario','narration':'assets/vo/versiones/v3/voz-completa-v3.mp3','duration':duration(O/'voz-completa-v3.wav')}
t=0
for i,c in enumerate(timeline['chapters']):
 d=duration(paths[i]);c.update(start=round(t,6),voice_end=round(t+d,6),duration=d,audio=str(paths[i].relative_to(P)));t+=d+c['transition_after']
(O/'timeline-audio-v3.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2))
print('Inicio:',duration(O/'inicio-v3.wav'),'Completo:',timeline['duration'])
