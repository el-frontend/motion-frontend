"""Reconstruye los recortes y la mezcla del montaje a partir de las fuentes locales."""

import json
import os
import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

src = Path.home() / "Movies/Flive 2026-12-29 11-20-52.mp4"
folder = Path(__file__).resolve().parent
out = folder / "assets/tomas"
audio = folder / "assets/sonido"
plan = json.loads((folder / "montaje.json").read_text())
assert plan["fps"] == 30 and plan["duracion"] == 1800
shots = [
    (s["nombre"], s["desde"] / 30, s["hasta"] / 30, s["original"] / 30, s["ventana"])
    for s in plan["tomas"]
]
speech = [(s["inicio"], s["original"], s["duracion"]) for s in plan["voz"]]
out.mkdir(exist_ok=True)
(folder / "review").mkdir(exist_ok=True)


def ff(*args):
    sp.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], check=True)


def video(row):
    name, a, b, t, rect = row
    dest = out / (name + ".mp4")
    n = round(b * 30) - round(a * 30)
    if dest.exists() and name not in sys.argv[1:]:
        return
    x, y, h, v = [int(i // 2 * 2) for i in rect]
    ff(
        "-ss",
        str(round(t * 30) / 30),
        "-i",
        src,
        "-frames:v",
        str(n),
        "-an",
        "-vf",
        f"crop={h}:{v}:{x}:{y},setsar=1",
        "-pix_fmt",
        "yuv420p",
        "-c:v",
        "libx264",
        "-g",
        "30",
        "-crf",
        "12",
        "-preset",
        "fast",
        "-threads",
        "3",
        "-movflags",
        "+faststart",
        dest,
    )


def voices():
    filters = []
    aud = []
    for j, (at, ss, d) in enumerate(speech):
        aud += ["-ss", str(ss), "-t", str(d), "-i", str(src)]
        filters.append(
            f"[{j}:a]aresample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.014,afade=t=out:st={d - 0.033}:d=0.033,adelay={round(at * 1000)}:all=1[a{j}]"
        )
    filt = (
        ";".join(filters)
        + ";"
        + "".join(f"[a{j}]" for j in range(len(speech)))
        + f"amix=inputs={len(speech)}:normalize=0,apad=whole_dur=60,atrim=end=60,alimiter=limit=0.78:attack=3:release=50:level=false:latency=true,apad=whole_len=2880000,atrim=end_sample=2880000[voz]"
    )
    ff(
        *aud,
        "-filter_complex",
        filt,
        "-map",
        "[voz]",
        "-ar",
        "48000",
        "-ac",
        "2",
        audio / "sala.wav",
    )


with ThreadPoolExecutor(4) as pool:
    list(pool.map(video, shots))
voices()
os.chdir(audio)
events = [
    ("teclas", 0.02, 0.12, 1.36, 0.23),
    ("pop", 1.82, 0, 0.37, 0.22),
    ("foto", 3.91, 0.18, 0.65, 0.28),
    ("pop", 7.24, 0.05, 0.37, 0.20),
    ("paso", 14.91, 1.21, 1.08, 0.12),
    ("pop", 17.02, 0.04, 0.37, 0.22),
    ("pop", 17.57, 0.04, 0.37, 0.16),
    ("foto", 22.91, 0.15, 0.65, 0.27),
    ("pop", 26.54, 0, 0.37, 0.20),
    ("pop", 27.31, 0, 0.37, 0.13),
    ("pop", 28.88, 0, 0.37, 0.13),
    ("pop", 30.37, 0, 0.37, 0.14),
    ("foto", 32.16, 0.2, 0.64, 0.14),
    ("subida", 34.09, 0.04, 1.95, 0.16),
    ("pop", 35.98, 0.03, 0.46, 0.28),
    ("pop", 39.94, 0.04, 0.55, 0.24),
    ("pop", 41.24, 0.02, 0.46, 0.22),
    ("paso", 43.14, 1.21, 1.05, 0.13),
    ("foto", 53.86, 0.18, 0.6, 0.22),
    ("pop", 57.48, 0.05, 0.37, 0.15),
]


def fx():
    args = []
    graph = []
    for j, (name, at, ss, d, gain) in enumerate(events):
        args += ["-i", name + ".mp3"]
        graph += [
            f"[{j}:a]atrim=start={ss}:duration={d},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.017,afade=t=out:st={d - 0.06}:d=0.06,volume={gain},adelay={round(1000 * at)}:all=1[f{j}]"
        ]
    graph += [
        "".join(f"[f{j}]" for j in range(len(events)))
        + f"amix=inputs={len(events)}:normalize=0,apad=whole_dur=60,atrim=end=60[m]"
    ]
    ff(
        *args,
        "-filter_complex",
        ";".join(graph),
        "-map",
        "[m]",
        "-ar",
        "48000",
        "-ac",
        "2",
        "efectos.wav",
    )


fx()
ff(
    "-i",
    "elevenlabs.mp3",
    "-af",
    "volume='0.135+0.20*clip((t-35.6)/2,0,1)*clip((44-t)/0.66,0,1)+0.12*clip((t-51.85)/0.5,0,1)*clip((54-t)/0.5,0,1)':eval=frame,afade=t=out:st=59.3:d=0.70",
    "-ac",
    "2",
    "fondo.wav",
)
ff(
    "-i",
    "sala.wav",
    "-af",
    "highpass=f=70,acompressor=threshold=0.19:ratio=2.5:attack=7:release=110:makeup=1.15,alimiter=limit=0.68:level=false:latency=true,apad=whole_len=2880000,atrim=end_sample=2880000",
    "-ar",
    "48000",
    "-ac",
    "2",
    "voz.wav",
)
ff(
    "-i",
    "voz.wav",
    "-i",
    "efectos.wav",
    "-i",
    "fondo.wav",
    "-filter_complex",
    "amix=inputs=3:normalize=0[m]",
    "-map",
    "[m]",
    "-b:a",
    "192k",
    "../../review/corte.m4a",
)
