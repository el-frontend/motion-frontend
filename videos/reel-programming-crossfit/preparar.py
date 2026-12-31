"""Extrae únicamente los fragmentos del reel. Los archivos de cámara no se modifican."""
from pathlib import Path
from argparse import ArgumentParser
from subprocess import run

BASE = Path(__file__).resolve().parent
REVISION = BASE.parents[1] / 'out' / BASE.name / 'revision-v2'
# Original, inicio, duración, segundo de referencia, reencuadre, luminancia de referencia HLG.
TOMAS = [
    # El borde superior está por debajo de la otra mesa. Conservar los píxeles
    # originales para el movimiento de cámara, anclado arriba a la derecha.
    ('oficina.mov', 46, 4, 49.3, 'crop=1476:2624:684:1216', None),
    ('hand_stand_walk.MOV', 7.8, 4, 10.4, 'crop=864:1536:166:0', 355),
    ('handstand_push_up.MOV', 4.7, 4, 6.3, 'crop=1656:2944:56:340', None),
    ('pistols.MOV', 5.63, 4, 6.57, 'crop=1008:1792:28:8', 360),
    ('pull_ups_butterfly.mp4', 10.6, 4, 13.53, '', None),
    ('muscle_up.mp4', 2.37, 4, 5.88, '', 425),
    ('rign_muscle_up.MOV', 11.52, 4, 15.2, '', None),
]

def tratamiento(recorte, npl, mantener_resolucion=False):
    filtros = [recorte] if recorte else []
    if not mantener_resolucion:
        filtros.append('scale=1080:1920:flags=lanczos')
    filtros.append('setsar=1')
    if npl:
        # Material del teléfono en HLG de 10 bits. Convertir en luz lineal
        # antes de cuantizar, con compresión gradual de los focos del techo.
        filtros += [f'zscale=t=linear:npl={npl}', 'format=gbrpf32le', 'zscale=p=bt709',
                    'tonemap=mobius:param=0.1:desat=1.7:peak=4',
                    'zscale=t=bt709:m=bt709:r=tv:dither=error_diffusion']
    return ','.join(filtros + ['format=yuv420p'])

def extraer(origen, foto, solo_oficina=False):
    destino = REVISION if foto else BASE / 'assets' / 'clips'
    destino.mkdir(parents=True, exist_ok=True)
    for archivo, inicio, segundos, muestra, recorte, npl in TOMAS:
        if solo_oficina and archivo != 'oficina.mov':
            continue
        nombre = Path(archivo).stem.replace('rign_', 'ring_')
        cmd = ['ffmpeg','-v','error','-y','-ss',str(muestra if foto else inicio),
               '-i',str(origen / archivo),'-map','0:v:0','-map_metadata','-1','-an']
        filtro = tratamiento(recorte, npl, mantener_resolucion=nombre == 'oficina')
        if foto:
            cmd += ['-vf', filtro + ',scale=540:960:in_color_matrix=bt709:out_color_matrix=bt601',
                    '-frames:v','1','-q:v','2',str(destino / f'foto-{nombre}.jpg')]
        else:
            cmd += ['-vf', 'fps=30,' + filtro, '-frames:v',str(30*segundos),
                    '-c:v','libx264','-preset','fast','-crf','15','-g','30',
                    '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
                    '-movflags','+faststart',str(destino / f'{nombre}.mp4')]
        print(archivo, flush=True)
        run(cmd, check=True)

if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--origen', type=Path, default=Path.home() / 'Documents/youtube/Videos/gym programing')
    p.add_argument('--fotos', action='store_true', help='Solo muestras para decidir los encuadres')
    p.add_argument('--solo-oficina', action='store_true', help='Conservar las tomas del gimnasio')
    args = p.parse_args()
    extraer(args.origen, args.fotos, args.solo_oficina)
