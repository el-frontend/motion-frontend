"""Extrae la lectura y las teclas de la grabación local. Requiere ffmpeg."""
import argparse
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent
VO = BASE / "assets" / "vo"
ORIGINAL = Path.home() / "Movies" / "audio_programing_crossfit.mp4"
# Tiempos del audio decodificado en segundos, ganancia antes de la compresión.
# El pequeño margen previo y la cola mantienen las consonantes de cada toma.
CORTES = [
    ("oficina", 2.650, 3.10, 14.8),
    ("puente", 6.510, 2.00, 15.8),
    ("walk", 9.570, 0.90, 21.5),
    ("push", 13.365, 1.10, 15.4),
    ("pistols", 17.435, 1.20, 15.7),
    ("butterfly", 21.475, 1.15, 16.2),
    ("anillas", 25.665, 1.75, 20.0),
    ("teclas", 0.465, 0.70, 21.0),
]


def extraer(archivo):
    VO.mkdir(exist_ok=True)
    for nombre, inicio, duracion, db in CORTES:
        fx = [
            # Los dos canales originales tienen la misma señal.
            "pan=mono|c0=c0", "highpass=f=78:p=2",
        ]
        if nombre != "teclas":
            # Perfil de ruido sin voz ni pulsaciones. Compensar las 1200
            # muestras de retardo de afftdn a 48 kHz.
            fx += [
                "asendcmd=c='1.17 afftdn sn start;1.75 afftdn sn stop'",
                "afftdn=nr=11:nf=-56:gs=6", "atrim=start_sample=1200", "asetpts=PTS-STARTPTS",
            ]
        fx += [f"atrim=start={inicio}:duration={duracion}", "asetpts=PTS-STARTPTS"]
        if nombre == "teclas":
            fx += ["highpass=f=250", f"volume={db}dB"]
        else:
            # La bocina de la calle entra al final de la cuarta toma. Reducir
            # solo esa banda, a partir de la última vocal, antes de fundir.
            if nombre == "butterfly":
                fx += ["equalizer=f=3010:t=q:w=2.3:g=-23:enable='gte(t,0.851)'"]
            fx += [
                "equalizer=f=265:t=q:w=0.95:g=-1.2", "equalizer=f=3500:t=q:w=0.8:g=1.6",
                f"volume={db}dB",
                "acompressor=threshold=0.122:ratio=1.9:attack=6:release=110:knee=3:makeup=1.565",
                "alimiter=limit=0.785:level=0:attack=4:release=65:latency=1",
            ]
        salida = 0.07 if nombre != "teclas" else 0.055
        fx += [
            "afade=t=in:st=0:d=0.032",
            f"afade=t=out:st={duracion - salida:.3f}:d={salida}",
            "pan=stereo|c0=c0|c1=c0",
        ]
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", str(archivo), "-map", "0:a:0",
            "-map_metadata", "-1", "-af", ",".join(fx), "-ar", "48000",
            "-c:a", "pcm_s16le", str(VO / f"{nombre}.wav"),
        ], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origen", type=Path, default=ORIGINAL)
    extraer(parser.parse_args().origen)
