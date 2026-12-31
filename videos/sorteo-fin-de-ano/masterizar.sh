#!/bin/bash
# Se aplica solo sobre la mezcla recién renderizada por HyperFrames.
set -euo pipefail
entrada="${1:?Falta el MP4 de HyperFrames}"
salida="${2:?Falta un destino distinto}"
ffmpeg -nostdin -v error -n -i "$entrada" -map 0:v:0 -map 0:a:0 -c:v copy \
  -af 'volume=3dB,aresample=192000,alimiter=limit=0.815:attack=5:release=90:level=false:latency=1,aresample=48000' \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$salida"
