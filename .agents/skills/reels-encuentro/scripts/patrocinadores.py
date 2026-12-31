"""Reconstruye las tomas de los tres shorts de patrocinadores desde la grabación local."""
from array import array
from pathlib import Path
from subprocess import run, check_output
from tempfile import TemporaryDirectory
import json
import wave

ROOT = Path(__file__).resolve().parents[4]
FF = ["ffmpeg", "-nostdin", "-v", "error", "-y"]


def extraer(proyecto):
    plan = json.loads((proyecto / "montaje.json").read_text())
    fuente = Path.home() / "Movies" / plan["origen"]
    carpeta = proyecto / "assets" / "tomas"
    carpeta.mkdir(parents=True, exist_ok=True)
    fps = plan["fps"]
    def tiempo(frames):
        return f"{frames / fps:.8f}"

    with wave.open(str(carpeta / "directo.wav"), "wb") as sonido:
        sonido.setparams((1, 2, 48000, 0, "NONE", "NONE"))
        for i, corte in enumerate(plan["cortes"], 1):
            longitud = corte["salida"] - corte["entrada"]
            entrada = FF + ["-ss", tiempo(corte["entrada"]), "-i", fuente]
            # Conservar la voz original. Atenuar solo 400 muestras en las uniones.
            voz = array("h", check_output(entrada + [
                "-t", tiempo(longitud), "-map", "0:a:0", "-vn", "-ac", "1",
                "-ar", "48000", "-f", "s16le", "-"]))
            assert len(voz) == longitud * 48000 // fps
            # La sílaba del turno siguiente puede empezar dentro del último fotograma.
            cola = corte.get("cola", 0) * 48000 // fps
            if cola:
                voz[-cola:] = array("h", [0]) * cola
            for k in range(400):
                voz[k] = int(voz[k] * k / 400)
                voz[-1-k-cola] = int(voz[-1-k-cola] * k / 400)
            sonido.writeframes(voz.tobytes())
            x, y, w, h = corte["ventana"]
            filtro = f"crop={w}:{h}:{x}:{y},setsar=1"
            if "diapositiva" in corte:
                if i == 1:
                    run(FF + ["-ss", tiempo(corte["diapositiva"]), "-i", fuente,
                              "-vf", filtro, "-frames:v", "1", carpeta / "cubapk.png"], check=True)
                continue
            with TemporaryDirectory() as tmp:
                for j, (cx, cy, a, b) in enumerate(corte.get("cursor", [])):
                    # Máscara del puntero local a la toma, solo en los fotogramas indicados.
                    flecha = [(-1,-2),(2,-2),(12,9),(9,11),(11,15),(6,18),(3,13),(-1,15)]
                    poligono = " ".join(f"{cx+u},{cy+v}" for u,v in flecha)
                    mask = Path(tmp) / f"flecha-{j}.pgm"
                    run(["magick", "-size", f"{w}x{h}", "xc:black", "-fill", "white",
                         "-draw", "polygon "+poligono, "-depth", "8", mask], check=True)
                    filtro += f",removelogo={mask}:enable='between(n,{a},{b})'"
                run(entrada + ["-frames:v", str(longitud), "-map", "0:v:0",
                    "-vf", filtro, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-g", str(fps), "-crf", "12", "-preset", "fast", "-movflags", "+faststart",
                    carpeta / f"plano-{i}.mp4"], check=True)
    print(plan["id"], plan["duracion"], "fotogramas", flush=True)


if __name__ == "__main__":
    for archivo in sorted((ROOT / "videos").glob("pat-0[123]-*/montaje.json")):
        extraer(archivo.parent)
