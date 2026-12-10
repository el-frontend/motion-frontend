#!/usr/bin/env python3
"""Convierte palabras de Scribe en subtítulos y sincroniza los segundos golpes."""
import json
from pathlib import Path
import re
import sys

p = Path(sys.argv[1]).resolve()
transcripts = json.loads((p/'qa/transcripts.json').read_text())
episode = json.loads((p/'episode.json').read_text())
if len(transcripts) != len(episode['scenes']):
    raise SystemExit('Debe existir una transcripción por escena, en el mismo orden.')
captions, absolute = [], 0
patterns = [
    (['llama','punto','ce','pe','pe'], 'llama.cpp'),
    (['ge','ge','eme','ele'], 'ggml'),
    (['uno','punto','cero'], '1.0'),
    (['qwen','cuatro','max'], 'Qwen4-Max'),
    (['cuatrocientos','diez'], '410'),
    (['veinte','de','noviembre'], '20 de noviembre'),
]
def plain(value):
    return re.sub(r'[^\wáéíóúñ]', '', value.lower())

for scene, transcript in zip(episode['scenes'], transcripts):
    words, inside_tag = [], False
    for word in transcript['words']:
        if '[' in word['text']:
            inside_tag = True
        is_tag = inside_tag
        if ']' in word['text']:
            inside_tag = False
        if not is_tag:
            words.append(word)
    if scene.get('secondCue'):
        cue = plain(scene['secondCue'])
        hit = next((w for w in words if plain(w['text']) == cue), None)
        if hit:
            scene['secondAt'] = round(hit['start']+scene['audioOffset']-.1, 3)
    normalized, index = [], 0
    while index < len(words):
        for pattern, replacement in patterns:
            if [plain(w['text']) for w in words[index:index+len(pattern)]] == pattern:
                last = words[index+len(pattern)-1]
                punctuation = last['text'][-1] if last['text'][-1] in '.,:;!?' else ''
                normalized.append(dict(text=replacement+punctuation, start=words[index]['start'], end=last['end']))
                index += len(pattern)
                break
        else:
            normalized.append(words[index])
            index += 1
    chunk = []
    def flush():
        if not chunk:
            return
        cue = dict(text=' '.join(w['text'] for w in chunk),
                   start=round(absolute+scene['audioOffset']+chunk[0]['start'], 3),
                   end=round(absolute+scene['audioOffset']+min(chunk[-1]['end']+.08, scene['voiceDuration']), 3))
        if cue['end'] > cue['start']:
            captions.append(cue)
        chunk.clear()
    for word in normalized:
        if chunk and (len(' '.join(w['text'] for w in chunk)+' '+word['text']) > 55 or word['end']-chunk[0]['start'] > 3.1):
            flush()
        chunk.append(word)
        if word['text'].endswith(('.', ':', '?', '!')) and len(chunk) >= 3:
            flush()
    flush()
    absolute += scene['duration']

for previous, following in zip(captions, captions[1:]):
    previous['end'] = min(previous['end'], following['start'])
(p/'captions.json').write_text(json.dumps(captions, ensure_ascii=False, indent=2)+'\n')
(p/'episode.json').write_text(json.dumps(episode, ensure_ascii=False, indent=2)+'\n')
print(f'{len(captions)} subtítulos sincronizados; tags de dirección excluidos.')
