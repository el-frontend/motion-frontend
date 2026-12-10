#!/usr/bin/env python3
"""QA del MP4 y alineación de audio respecto a la mezcla esperada (requiere NumPy)."""
import json,subprocess,hashlib,argparse
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('video');args=ap.parse_args()
video=Path(args.video).resolve()
def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(path)]))
j=probe(video);v=next(x for x in j['streams'] if x['codec_type']=='video');a=next(x for x in j['streams'] if x['codec_type']=='audio')
assert (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1'
assert abs(float(j['format']['duration'])-json.loads((P/'timeline-audio.json').read_text())['duration'])<0.1
assert len(j['chapters'])==9
approved=json.loads((P/'audio-aprobado.json').read_text())
assert all(hashlib.sha256((P/x['path']).read_bytes()).hexdigest()==x['sha256'] for x in approved['files'])
active=json.loads((P/'audio-version-activa.json').read_text())
assert all(hashlib.sha256((P/x['path']).read_bytes()).hexdigest()==x['sha256'] for x in active['files'])
def samples(path,start):
    data=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(start),'-i',str(path),'-t','3','-vn','-ac','1','-ar','16000','-f','f32le','-'])
    return np.frombuffer(data,dtype=np.float32).astype(float)
comparisons=[]
for t in [1,100,230,350,457]:
    ref=samples(P/'qa/mezcla-master.wav',t);actual=samples(video,t)
    n=min(len(ref),len(actual));ref=ref[:n];actual=actual[:n]
    correlation=float(np.corrcoef(ref,actual)[0,1])
    # Search +/-20ms; compare a common interior window to avoid shifting boundaries.
    margin=320; core=ref[margin:-margin]
    scores=[float(np.dot(core,actual[margin+k:n-margin+k])) for k in range(-margin,margin+1)]
    lag=int(np.argmax(scores))-margin
    assert correlation>.98,(t,correlation)
    assert abs(lag)<=1,(t,lag)
    comparisons.append({'time':t,'correlation':correlation,'offsetSamplesAt16kHz':lag})
report={'ok':True,'file':str(video),'duration':float(j['format']['duration']),'resolution':[v['width'],v['height']],'fps':v['avg_frame_rate'],'videoCodec':v['codec_name'],'audioCodec':a['codec_name'],'audioChannels':a['channels'],'chapters':len(j['chapters']),'approvedVoiceHashesIntact':True,'activeVoiceVersion':active['version'],'activeVoiceHashesIntact':True,'audioAlignment':comparisons,'bytes':video.stat().st_size}
(P/'qa/exportacion-verificada.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False,indent=2))
