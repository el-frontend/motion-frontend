# Seguimiento numérico por correlación de la abertura de la gorra. No genera imágenes.
import numpy as np
import json, cv2, subprocess, sys
from pathlib import Path
original=Path.home() / 'Documents/youtube/Videos/sorteo fin de anno.mp4'
if len(sys.argv)>1: original=Path(sys.argv[1]).expanduser()
salida=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent/'assets/corona.json'
datos=subprocess.check_output([
 'ffmpeg','-nostdin','-v','error','-i',str(original),'-vf',
 'fps=30:round=up,crop=340:254:168:248,format=gray','-an','-f','rawvideo','-'
])
x=np.frombuffer(datos,dtype=np.uint8).reshape(-1,254,340)
if len(x)!=1543: raise ValueError('Los puntos de seguimiento corresponden exclusivamente al sorteo.')
# Índice, centro superior, giro y ventana de la costura. Medidas relativas a la región 340 x 254 en (168,248).
marks=[(30,154,69,2,109,104),(36,172,81,4,129,115),(450,145,98,-13,107,132),(1050,143,95,-9,107,135),(1350,123,100,-14,423-340,132),(687,173,90,-2,126,121),(1067,140,93,-10,100,125)]
t=[]
for f,u,v,r,l,b in marks:
 t.append((x[f,b:b+65,l:l+83],u-l,v-b,r))
def track(frame):
 # Descartar el fondo y cualquier borde de la puerta. Las costuras solo se mueven en la franja observada.
 def best(k):
  ref,dx,dy,angle=k
  _,sim,_,(a,b)=cv2.minMaxLoc(cv2.matchTemplate(frame[78:235,25:295],ref,cv2.TM_CCOEFF_NORMED))
  return [sim,a+25+dx+168,b+78+dy+248,angle]
 res=np.array(sorted(map(best,t),reverse=True))
 q=res[0]
 z=res[(np.abs(res[:,1:3]-q[1:3])<29).all(axis=1)]
 return [q[0],*np.average(z[:,1:],weights=np.exp(13*(z[:,0]-q[0])),axis=0)]
tracks=np.array(list(map(track,x)))
print('Percentiles de confianza y posición',np.percentile(tracks,[0,5,50,95,100],axis=0))
for i in np.where(np.abs(np.diff(tracks[:,1:3],axis=0)).max(axis=1)>14)[0][:13]:print(i,tracks[i].round(1),tracks[i+1].round(1))
# Ventana simétrica, sin desfase.
def smooth(a):
 t=np.pad(a,((2,2),(0,0)),mode='edge')
 return (t[:-4]+3*t[1:-3]+5*t[2:-2]+3*t[3:-1]+t[4:])/13
pts=smooth(tracks[:,1:])
for idx in range(26):
 pts[idx,:]=[np.interp(idx,[0,6,11,16,23,26],a) for a in ([369,373,372,333,329,pts[26,0]],[259,266,280,297,304,pts[26,1]],[2,2,4,3,1,pts[26,2]])]
with salida.open('w') as f:json.dump(pts.round(1).tolist(),f,separators=(',',':'))
