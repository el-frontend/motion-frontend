"""Monta la voz original en una sola pista alineada con los cortes de imagen."""
from array import array
from math import cos, pi
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

MUESTRAS_POR_SEGUNDO = 48_000
SEMIVENTANA = 1_440  # 30 ms a cada lado del corte de imagen


def mezclar_voz(cortes, fps, salida):
    muestras_por_cuadro = MUESTRAS_POR_SEGUNDO // fps
    assert MUESTRAS_POR_SEGUNDO % fps == 0

    audios = {}
    for archivo, _, _ in cortes:
        if archivo in audios:
            continue
        pcm = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(archivo), "-vn", "-ac", "1",
            "-ar", str(MUESTRAS_POR_SEGUNDO), "-f", "f32le", "pipe:1",
        ])
        muestras = array("f")
        muestras.frombytes(pcm)
        audios[archivo] = muestras

    pista = array("f")
    empalmes = []
    for archivo, desde, hasta in cortes:
        origen = audios[archivo]
        inicio = desde * muestras_por_cuadro
        fin = hasta * muestras_por_cuadro
        assert fin <= len(origen), archivo
        if empalmes:
            corte, anterior, fin_anterior = empalmes[-1]
            ancho = min(SEMIVENTANA, inicio, len(anterior) - fin_anterior, corte)
            assert corte == len(pista)
            pista.extend(origen[inicio:fin])
            for i in range(2 * ancho):
                ajuste = i - ancho
                mezcla = (1 - cos(pi * i / (2 * ancho - 1))) / 2
                pista[corte + ajuste] = (
                    anterior[fin_anterior + ajuste] * (1 - mezcla)
                    + origen[inicio + ajuste] * mezcla
                )
        else:
            pista.extend(origen[inicio:fin])
        empalmes.append((len(pista), origen, fin))

    total = sum(hasta - desde for _, desde, hasta in cortes) * muestras_por_cuadro
    assert len(pista) == total
    for i in range(SEMIVENTANA):
        ganancia = (1 - cos(pi * i / SEMIVENTANA)) / 2
        pista[i] *= ganancia
        pista[-i - 1] *= ganancia

    # Un solo filtro para toda la pista mantiene el nivel a través de los empalmes.
    with TemporaryDirectory(prefix="voz-claude-") as carpeta:
        archivo = Path(carpeta) / "locucion.wav"
        subprocess.run([
            "ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(MUESTRAS_POR_SEGUNDO),
            "-ac", "1", "-i", "pipe:0",
            "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.8:LRA=9",
            "-ar", str(MUESTRAS_POR_SEGUNDO), "-c:a", "pcm_s16le", str(archivo),
        ], input=pista.tobytes(), check=True)
        salida.write_bytes(archivo.read_bytes())
    print(f"Voz continua · {len(cortes) - 1} empalmes suavizados · {total / MUESTRAS_POR_SEGUNDO:.3f}s")
