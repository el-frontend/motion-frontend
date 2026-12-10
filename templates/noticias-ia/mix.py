#!/usr/bin/env python3
"""Monta la voz por escenas y normaliza el master sin cambiar la velocidad."""
import json
from pathlib import Path
import subprocess
import sys

p = Path(sys.argv[1]).resolve()
episode = json.loads((p/'episode.json').read_text())
duration = sum(s['duration'] for s in episode['scenes'])
inputs, filters, start = [], [], 0
for index, scene in enumerate(episode['scenes']):
    scene['voiceDuration'] = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p/scene['audio'])], text=True).strip())
    inputs += ['-i', str(p/scene['audio'])]
    if scene['audioOffset'] + scene['voiceDuration'] > scene['duration']:
        raise SystemExit(f'La voz excede la escena {index+1}; ajustar el montaje antes de mezclar.')
    delay = round((start+scene['audioOffset'])*1000)
    filters.append(f'[{index}:a]adelay={delay},apad,atrim=duration={duration}[a{index}]')
    start += scene['duration']
filters.append(''.join(f'[a{i}]' for i in range(len(episode['scenes'])))+f'amix=inputs={len(episode["scenes"])}:normalize=0:duration=longest[mix]')
(p/'qa').mkdir(exist_ok=True)
raw = p/'qa/narracion-sin-normalizar.wav'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*inputs,'-filter_complex',';'.join(filters),'-map','[mix]','-ar','48000','-c:a','pcm_s16le',str(raw)], check=True)
measurement = subprocess.run(['ffmpeg','-hide_banner','-i',str(raw),'-af','loudnorm=I=-16:TP=-1:LRA=9:print_format=json','-f','null','-'], capture_output=True, text=True, check=True)
stats = json.JSONDecoder().raw_decode(measurement.stderr[measurement.stderr.rfind('{'):])[0]
(p/'qa/loudnorm-medicion.json').write_text(json.dumps(stats, indent=2)+'\n')
audio_filter = 'loudnorm=I=-16:TP=-1:LRA=9:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true:print_format=json'.format(**stats)
master = 'assets/vo/narracion.wav'
result = subprocess.run(['ffmpeg','-hide_banner','-y','-i',str(raw),'-af',audio_filter,'-ar','48000','-c:a','pcm_s16le',str(p/master)], capture_output=True, text=True, check=True)
(p/'qa/loudnorm-master.log').write_text(result.stderr)
episode['audioMaster'] = master
(p/'episode.json').write_text(json.dumps(episode, ensure_ascii=False, indent=2)+'\n')
print(f'Master {duration:.3f} s; objetivo −16 LUFS / pico real ≤ −1 dBTP.')
