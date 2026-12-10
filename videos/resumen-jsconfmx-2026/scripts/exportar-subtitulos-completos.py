#!/usr/bin/env python3
"""Exporta SRT bilingüe completo a partir de la voz V3 y texto revisado."""
from pathlib import Path
from difflib import SequenceMatcher
import json,re,unicodedata,zipfile

P=Path(__file__).resolve().parents[1]
OUT=P.parents[1]/'out/subtitulos-jsconfmx'
OUT.mkdir(parents=True,exist_ok=True)
segments=json.loads((P/'qa/transcripcion-contexto.json').read_text())['transcription']
blocks=(P/'subtitulos-completos-bilingues.txt').read_text().strip().split('\n\n')
chapters=json.loads((P/'timeline-audio.json').read_text())['chapters']
assert len(blocks)==len(segments)==81
first=[0,2,6,13,36,49,62,69,77]
last=[1,5,12,35,48,61,68,76,80]

def normalize(s):
    return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())

def align_words(seg,words,a,b):
    raw=''; lookup=[]
    for t in seg['tokens']:
        if t['text'].startswith('[_'):continue
        raw+=t['text'];lookup.extend([t]*len(t['text']))
    matches=list(re.finditer(r'\S+',raw))
    raw_words=[normalize(m.group()) for m in matches]
    times=[lookup[m.start()]['offsets']['from']/1000 for m in matches]
    corrected=[normalize(w) for w in words]
    result=[None]*len(words)
    for op,i,j,k,l in SequenceMatcher(None,raw_words,corrected,autojunk=False).get_opcodes():
        if op=='equal':
            for x in range(l-k):result[k+x]=times[i+x]
        elif op in ('replace','insert'):
            lo=times[i] if i<len(times) else b
            hi=times[j] if j<len(times) else b
            if hi<=lo:hi=min(b,lo+.12*(l-k))
            for x in range(l-k):result[k+x]=lo+(hi-lo)*x/max(1,l-k)
    assert all(t is not None for t in result)
    return [max(a,min(b,t)) for t in result]

def wrap(text):
    if len(text)<=42:return text
    words=text.split();candidates=[]
    for i in range(1,len(words)):
        left=' '.join(words[:i]);right=' '.join(words[i:])
        if max(len(left),len(right))<=42:
            # Prefer balanced lines and punctuation at the line break.
            penalty=abs(len(left)-len(right))-(6 if left[-1] in ',:;.!?' else 0)
            candidates.append((penalty,left+'\n'+right))
    if not candidates:raise ValueError('Bloque demasiado largo: '+text)
    return min(candidates)[1]

cues=[]
for n,(block,seg) in enumerate(zip(blocks,segments)):
    es,en=block.splitlines();es=es.split('|');en=en.split('|')
    assert len(es)==len(en),(n,es,en)
    a=seg['offsets']['from']/1000;b=seg['offsets']['to']/1000
    if n in first:a=chapters[first.index(n)]['start']
    if n in last:b=chapters[last.index(n)]['voice_end']
    words=' '.join(es).split();times=align_words(seg,words,a,b)
    boundaries=[a];offset=0
    for part in es[:-1]:
        offset+=len(part.split());boundaries.append(times[offset])
    boundaries.append(b)
    minimum=[max(.85,max(len(x),len(y))/27) for x,y in zip(es,en)]
    if sum(minimum)>b-a:
        factor=(b-a)/sum(minimum);minimum=[v*factor for v in minimum]
    # Project approximate ASR boundaries into readable, monotonic intervals.
    for i in range(1,len(boundaries)-1):
        lo=boundaries[i-1]+minimum[i-1]
        hi=b-sum(minimum[i:])
        boundaries[i]=max(lo,min(hi,boundaries[i]))
    for i,(spanish,english) in enumerate(zip(es,en)):
        cues.append({'start':round(boundaries[i],3),'end':round(boundaries[i+1],3),
                     'es':wrap(spanish),'en':wrap(english),'sourceSegment':n})

# Keep proper names and their objects together when an ASR segment split them.
for i in range(len(cues)-1,0,-1):
    prev,cur=cues[i-1],cues[i]
    if prev['es'].replace('\n',' ')=='Daniel Roe presentando' and cur['es']=='npmx.':
        prev.update(end=cur['end'],es='Daniel Roe presentando npmx.',en='Daniel Roe presenting npmx.')
        cues.pop(i)

def stamp(t):
    n=round(t*1000)
    return f'{n//3600000:02d}:{n//60000%60:02d}:{n//1000%60:02d},{n%1000:03d}'

assert all(0<=x['start']<x['end']<=462.282 for x in cues)
assert all(x['end']<=y['start']+.001 for x,y in zip(cues,cues[1:]))
for language in ['es','en']:
    filename=OUT/f'jsconf-mexico-2026.{language}.srt'
    body='\n\n'.join(f"{i+1}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c[language]}" for i,c in enumerate(cues))+'\n'
    filename.write_text(body,encoding='utf-8')
    assert len(body.strip().split('\n\n'))==len(cues)
    assert all(len(line)<=42 for c in cues for line in c[language].splitlines())

with zipfile.ZipFile(OUT/'subtitulos-es-en.zip','w',zipfile.ZIP_DEFLATED) as z:
    for language in ['es','en']:
        f=OUT/f'jsconf-mexico-2026.{language}.srt';z.write(f,f.name)

report={'cuesPerLanguage':len(cues),'sourceSegments':len(segments),'languages':['es','en'],
        'durationSeconds':462.281438,'maxLines':2,'maxCharactersPerLine':42,
        'source':'Narración V3 final; ASR español corregido editorialmente con el guion y nombres del proyecto.',
        'timing':'Anclajes ASR por palabras y límites exactos de capítulos; ajuste de lectura en bloques.',
        'minimumCueDuration':round(min(c['end']-c['start'] for c in cues),3),
        'maximumCueDuration':round(max(c['end']-c['start'] for c in cues),3),
        'overlaps':0,'utf8':True}
(P/'qa/subtitulos-completos-validacion.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(P/'subtitulos-completos.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
print(OUT)
