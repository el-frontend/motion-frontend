"""Reproduce la edición desde WAV originales y una lista de decisiones en segundos."""
from pathlib import Path
import json
import subprocess
import re

ROOT = Path(__file__).resolve().parents[1] / 'assets' / 'vo'
EDIT = ROOT / 'edicion'

def run(args):
    return subprocess.run(args, check=True, capture_output=True, text=True)

def subtract(spans, a, b):
    out = []
    for s, e in spans:
        if b <= s or a >= e:
            out.append((s, e))
        else:
            if s < a: out.append((s, a))
            if b < e: out.append((b, e))
    return out

reports = []
for edit in json.loads((EDIT / 'seleccion.json').read_text()):
    i = edit['chapter']
    spans = [tuple(edit['trim'])]
    for a, b in edit['remove']:
        spans = subtract(spans, a, b)
    # Solo se acorta el centro de silencios medidos, nunca una palabra por ASR.
    target = edit.get('pause_target', 0.65)
    cadence = []
    for a, b in json.loads((EDIT / f'silencios-{i}.json').read_text()):
        if b - a > edit.get('pause_threshold', 1.4) and any(s <= a and b <= e for s, e in spans):
            cut = [a + target / 2, b - target / 2]
            spans = subtract(spans, *cut)
            cadence.append(cut)
    # Cambios de ritmo en límites de pausas; atempo conserva la altura de voz.
    timed = []
    for a, b in spans:
        boundaries = sorted({a, b} | {x for s,e,_ in edit.get('tempo_sections',[]) for x in (s,e) if a<x<b})
        for start,end in zip(boundaries,boundaries[1:]):
            speed = edit.get('tempo',1)
            for s,e,rate in edit.get('tempo_sections',[]):
                if s <= (start+end)/2 <= e: speed=rate
            padding = edit.get('pad_after',{}).get(str(end),0)
            timed.append((start,end,speed,padding))
    filters = []
    for j, (a, b, speed, padding) in enumerate(timed):
        filters.append(f'[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,'
                       f'afade=t=in:d=0.004,afade=t=out:st={b-a-0.004}:d=0.004,'
                       f'atempo={speed},apad=pad_dur={padding},ashowinfo@seg{j}[s{j}]')
    filters.append(''.join(f'[s{j}]' for j in range(len(timed))) +
                   f'concat=n={len(timed)}:v=0:a=1[voz]')
    graph = EDIT / f'filtros-{i}.txt'
    graph.write_text(';\n'.join(filters))
    dry = EDIT / f'montaje-{i}.wav'
    rendered = run(['ffmpeg', '-v', 'info', '-y', '-i', str(ROOT/'extraidos'/f'vo-{i}.wav'),
         '-filter_complex_script', str(graph), '-map', '[voz]', '-ar', '48000', '-c:a', 'pcm_s24le', str(dry)])
    samples = [0] * len(timed)
    for index,count in re.findall(r'ashowinfo@seg(\d+)[^\n]*nb_samples:(\d+)',rendered.stderr):
        samples[int(index)] += int(count)
    assert all(samples), 'Falta la duración medida de un fragmento'
    measure = run(['ffmpeg','-hide_banner','-i',str(dry),'-af',
                   'loudnorm=I=-18:TP=-2:LRA=11:print_format=json','-f','null','-']).stderr
    stats = json.JSONDecoder().raw_decode(measure[measure.rfind('{'):])[0]
    norm = ('loudnorm=I=-18:TP=-2:LRA=11:linear=true:print_format=json:'
            f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}")
    result = run(['ffmpeg','-hide_banner','-y','-i',str(dry),'-af',norm,
                 '-ar','48000','-c:a','pcm_s24le',str(ROOT/f'vo-{i}.wav')])
    (EDIT/f'nivel-{i}.log').write_text(result.stderr)
    run(['ffmpeg','-v','error','-y','-i',str(ROOT/f'vo-{i}.wav'),
         '-c:a','libmp3lame','-b:a','192k',str(ROOT/f'vo-{i}.mp3')])
    duration = float(run(['ffprobe','-v','error','-show_entries','format=duration',
                          '-of','default=nw=1:nk=1',str(ROOT/f'vo-{i}.wav')]).stdout)
    timeline = []; t = 0
    for j,(a,b,speed,padding) in enumerate(timed):
        # Límites de cada fragmento medidos por muestras; dentro del fragmento,
        # WSOLA conserva la relación temporal solo aproximadamente.
        d=samples[j]/48000
        timeline.append({'source_start':a,'source_end':b,'speed':speed,'padding_after':padding,
                         'output_start':round(t,6),'output_end':round(t+d,6)})
        t += d
    assert abs(t-duration)<0.002, 'El mapa de fragmentos no coincide con el audio'
    reports.append({**edit,'cadence_cuts':cadence,'timeline':timeline,'duration':round(duration,3),'normalization_input':stats})
    print(f'Capítulo {i}: {duration:.2f} s',flush=True)
(EDIT/'montaje.json').write_text(json.dumps(reports,indent=2,ensure_ascii=False))
# Escucha corrida, con 0,7 s entre capítulos. No es el montaje final con B-roll.
inputs=[]; filters=[]; names=[]
for i in range(9):
    inputs += ['-i',str(ROOT/f'vo-{i}.wav')]
    filters.append(f'[{i}:a]apad=pad_dur={0.7 if i<8 else 0}[p{i}]')
    names.append(f'[p{i}]')
filters.append(''.join(names)+'concat=n=9:v=0:a=1[out]')
run(['ffmpeg','-v','error','-y',*inputs,'-filter_complex',';'.join(filters),
     '-map','[out]','-c:a','libmp3lame','-b:a','192k',str(ROOT/'voz-completa.mp3')])
