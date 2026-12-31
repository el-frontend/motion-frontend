"""Adapta la animación vertical y la música oficiales de ElFrontend para el reel."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import run

ORIGEN = Path.home() / "Documents/youtube/Archivos ElFrontend/nueva identidad/intros/ElFrontend-Vertical.mp4"
DESTINO = Path(__file__).resolve().parent / "assets/clips"


def preparar(origen):
    DESTINO.mkdir(parents=True, exist_ok=True)
    ffmpeg = ["ffmpeg", "-v", "error", "-y", "-i", str(origen), "-map_metadata", "-1"]
    # Terminar en la marca completa, antes de que aparezca el lema de la intro.
    # Solo se acelera la animación de marca. El plano se mantiene hasta el corte.
    run(ffmpeg + [
        "-an", "-vf", "trim=end_frame=109,setpts=0.4*(PTS-STARTPTS),fps=30,"
        "tpad=stop_mode=clone:stop_duration=1,setsar=1",
        "-frames:v", "60", "-c:v", "libx264", "-crf", "13",
        "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-colorspace", "bt709", "-movflags", "+faststart", str(DESTINO / "firma.mp4"),
    ], check=True)

    # Repetir un compás de 2 s con un fundido de 60 ms entre pulsos.
    # El acorde final se sincroniza con la entrada de la animación.
    run(ffmpeg + [
        "-filter_complex",
        "[0:a]asplit=2[a][b];"
        "[a]atrim=end=9.61,asetpts=PTS-STARTPTS[antes];"
        "[b]atrim=start=7.55,asetpts=PTS-STARTPTS[despues];"
        "[antes][despues]acrossfade=d=0.06:c1=tri:c2=tri,atrim=end=16,"
        "afade=t=out:st=15.75:d=0.25[musica]",
        "-map", "[musica]", "-c:a", "pcm_s24le", "-ar", "48000", str(DESTINO / "musica.wav"),
    ], check=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--origen", type=Path, default=ORIGEN)
    preparar(p.parse_args().origen)
