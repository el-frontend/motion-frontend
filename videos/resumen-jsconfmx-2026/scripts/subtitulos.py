#!/usr/bin/env python3
"""Subtítulos de énfasis: selección editorial y tiempos de la voz V3 real."""
from pathlib import Path
import json,re
P=Path(__file__).resolve().parents[1]
# Anclas literales de ASR | texto revisado contra guion | énfasis.
# No se publican las transcripciones automáticas sin revisar.
SELECTION='''
Ya había ido a la edición pasada|Ya había ido a la edición pasada|edición pasada
GF Conf México|JSConf México|JSConf México
así que cuando llegó el momento de volver|Cuando llegó el momento de volver|volver
la pregunta no era que me iba a encontrar|La pregunta no era qué me iba a encontrar|La pregunta
spoiler, sí que valió la pena|Spoiler: sí que valió la pena|sí
pero no por lo que te imaginas|Pero no por lo que te imaginas|no
la charla, los pasillos|Las charlas, los pasillos|los pasillos
la gente que conoces ahí|La gente que conoces ahí|La gente
ya me había dado esa experiencia|Ya me había dado esa experiencia|experiencia
Pero volver desde Cuba|Pero volver desde Cuba|desde Cuba
hacer otra vez un viaje que cuesta|Hacer otra vez un viaje que cuesta|cuesta
tenía que decidir si valía la pena|Tenía que decidir si valía la pena|valía la pena
por si acaso|Por si acaso|por si acaso
esto estaba pasando de verdad|Esto estaba pasando de verdad|de verdad
A las cuatro y media despegamos|A las cuatro y media despegamos|despegamos
ver la isla, hacerse pequeña|Ver la isla hacerse pequeña|la isla
Es tu casa|Es tu casa|tu casa
es lo que dejas atrás|Es lo que dejas atrás|dejas atrás
para ir a buscar algo|Para ir a buscar algo|buscar algo
la ciudad no se acaba nunca|La ciudad no se acaba nunca|nunca
otra puerta en barque|Otra puerta de embarque|Otra puerta
el último vuelo|El último vuelo|último vuelo
pero con esa energía|Pero con esa energía|energía
mañana empieza algo|Mañana empieza algo|empieza algo
este viaje no era para descansar|Este viaje no era para descansar|no era para descansar
a aprovechar cada hora|Aprovechar cada hora|cada hora
tres eventos en la agenda|Tres eventos en la agenda|Tres eventos
antes de que saliera el sol|Antes de que saliera el sol|el sol
un grupo de desarrolladores con ropa deportiva|Desarrolladores con ropa deportiva|ropa deportiva
estaríamos domido|Normalmente estaríamos dormidos|dormidos
Nunca pensé hacer networking sudando|Nunca pensé hacer networking sudando|networking sudando
pero funciona|Pero funciona|funciona
la conversación sale sole|La conversación sale sola|sale sola
Mi primera me da corriendo|Mi primera medalla corriendo|primera medalla
con la mesa llena de Stickers|Con la mesa llena de stickers|stickers
estás hablando de tu stack|Estás hablando de tu stack|tu stack
Y de ahí corriendo otra vez|Y de ahí, corriendo otra vez|otra vez
con el teléfono en una mano|Con el teléfono en una mano|el teléfono
y el mapa del siguiente evento en la otra|Y el mapa del siguiente evento en la otra|siguiente evento
Aquí ya no se venía escuchar|Aquí ya no se venía a escuchar|escuchar
se venía a construir|Se venía a construir|construir
tres horas para armar un proyecto|Tres horas para armar un proyecto|Tres horas
con Codex y preparar una primera demo|Con Codex y preparar una primera demo|primera demo
gente picando código y pensando en voz alta|Picando código y pensando en voz alta|pensando en voz alta
y lo mejor no terminaba ahí|Y lo mejor: no terminaba ahí|no terminaba ahí
podía seguir mejorando en mismo proyecto|Podías seguir mejorando el mismo proyecto|seguir mejorando
Tres eventos en un día|Tres eventos en un día|Tres eventos
y la conferencia ni siquiera había empezado|Y la conferencia ni siquiera había empezado|ni siquiera
La conferencia es solo una parte|La conferencia es solo una parte|solo una parte
lo que pasa alrededor también cuenta|Lo que pasa alrededor también cuenta|también cuenta
y una carpa enorme al fondo|Y una carpa enorme al fondo|enorme
La capa estaba llena|La carpa estaba llena|llena
Yo no lo estaba viendo en una pantalla|Ya no lo estaba viendo en una pantalla|en una pantalla
estaba sentado ahí|Estaba sentado ahí|ahí
una cosa es escuchar|Una cosa es escuchar|escuchar
y otra muy diferente es construir|Y otra muy diferente es construir|construir
café, stickers y conversaciones|Café, stickers y conversaciones|conversaciones
que terminaron durando media hora|Que terminaron durando media hora|media hora
ya no cabía nadie|Ya no cabía nadie|nadie
salí con la cabeza llena|Salí con la cabeza llena|la cabeza llena
y los pies destrozados|Y los pies destrozados|los pies destrozados
El día 2 tuvo otro ritmo|El día dos tuvo otro ritmo|otro ritmo
ya sabía donde estaba el café|Ya sabía dónde estaba el café|el café
contando cómo cambia el modelo de release|Cómo cambia el modelo de releases|releases
construyó un DJ con inteligencia artificial|Construyó un DJ con inteligencia artificial|inteligencia artificial
que me dejaron pensando|Que me dejaron pensando|pensando
de internacionalización|Internacionalización|Internacionalización
El código termina pareciéndose|El código termina pareciéndose|El código
a cómo se organiza tu equipo|A cómo se organiza tu equipo|tu equipo
lo guieras o no|Lo quieras o no|Lo quieras o no
contó el camino del prong almerge|El camino del prompt al merge|del prompt al merge
Hubo preguntas, sorteos de pullover|Hubo preguntas, sorteos de pullovers|sorteos
que por fin llegan a producción|Que por fin llegan a producción|por fin
todos teníamos uno vendiente|Todos teníamos uno pendiente|uno pendiente
no fue ninguna charla|No fue ninguna charla|ninguna charla
Fue lo que pasó cuando se abagaron los micrófonos|Cuando se apagaron los micrófonos|se apagaron los micrófonos
Gente cuyo código uso|Gente cuyo código uso|código uso
cuya charlas he visto|Cuyas charlas he visto|he visto
cuyo nombre es Leia en GitHub|Cuyos nombres leía en GitHub|GitHub
hablando de proyectos, de viajes y cosas normales|De proyectos, de viajes y cosas normales|cosas normales
y conocí en persona a gente|Y conocí en persona a gente|en persona
solo era una batalla en redes|Solo era un avatar en redes|un avatar
Eso no te lo da un video en Youtube|Eso no te lo da un video en YouTube|no te lo da
por qué valió la pena el viaje|Por qué valió la pena el viaje|valió la pena
el contenido está en internet|El contenido está en internet|en internet
otra espera y el último vuelo|Otra espera y el último vuelo|último vuelo
En ese avión pensé mucho|En ese avión pensé mucho|pensé mucho
no visité ni un solo lugar de verdad|No visité ni un solo lugar de verdad|ni un solo lugar
entre evento y evento|Entre evento y evento|evento y evento
de camino a la siguiente charla|De camino a la siguiente charla|la siguiente charla
Y aun así, no cambiaría nada|Y aun así, no cambiaría nada|no cambiaría nada
porque no vine a ser turismo|Porque no vine a hacer turismo|hacer turismo
vine a esto|Vine a esto|a esto
ideas para el canal|Ideas para el canal|el canal
y algo que no tenía cuando salí|Y algo que no tenía cuando salí|no tenía
desde Cuba también se puede|Desde Cuba también se puede|Desde Cuba
el avioncito llegó a la isla|El avioncito llegó a la isla|a la isla
y a todos los que me saludaron en los pasillos|Y a todos los que me saludaron en los pasillos|los pasillos
Si estás programando desde un lugar|Si estás programando desde un lugar|programando
donde todo se ve lejos|Donde todo se ve lejos|lejos
'''
j=json.loads((P/'qa/transcripcion-contexto.json').read_text())
tokens=[t for s in j['transcription'] for t in s['tokens'] if not t['text'].startswith('[_')]
chars='';positions=[]
for t in tokens:
    text=t['text'].lower()
    chars+=text;positions.extend([t]*len(text))
timeline=json.loads((P/'timeline-audio.json').read_text())
captions=[];cursor=0
for row in SELECTION.strip().splitlines():
    anchor,text,emphasis=row.split('|'); start=chars.find(anchor.lower(),cursor)
    if start<0: raise ValueError(anchor)
    end=start+len(anchor);cursor=end
    a=positions[start]['offsets']['from']/1000;b=positions[end-1]['offsets']['to']/1000
    c=min(range(9),key=lambda i:abs((timeline['chapters'][i]['start']+timeline['chapters'][i]['voice_end'])/2-(a+b)/2) if not timeline['chapters'][i]['start']<=(a+b)/2<=timeline['chapters'][i]['voice_end'] else 0)
    if text=='El día dos tuvo otro ritmo': c=5
    ch=timeline['chapters'][c]
    a=max(ch['start'],a);b=min(ch['voice_end'],max(b+.12,a+1.15))
    if text=='El día dos tuvo otro ritmo': a=ch['start']+.08; b=a+2.05
    captions.append({'chapter':c,'start':round(a,3),'end':round(b,3),'text':text,'emphasis':emphasis,'anchor':anchor})
for i,x in enumerate(captions[:-1]): x['end']=min(x['end'],captions[i+1]['start']-.06)
assert all(x['end']>x['start'] for x in captions)
(P/'subtitulos-enfasis.json').write_text(json.dumps(captions,ensure_ascii=False,indent=2)+'\n')
print(len(captions),'frases seleccionadas, pendientes de omitir las que coincidan con títulos grandes.')
