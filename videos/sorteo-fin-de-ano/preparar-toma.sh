#!/bin/bash
# La base HLG del archivo original se entrega en SDR para reproducción web.
# Se mantiene el encuadre original a 720 × 1280 y una muestra cada dos fotogramas.
set -euo pipefail
cd "$(dirname "$0")"
toma="${1:-$HOME/Documents/youtube/Videos/sorteo fin de anno.mp4}"
mkdir -p assets/tomas ../muestra-contraluz/assets/tomas
ffmpeg -nostdin -v error -y -i "$toma" -map 0:v:0 -map_metadata -1 -an \
  -vf 'fps=30:round=up,zscale=t=linear:npl=550,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.1:peak=4:desat=1.5,zscale=t=bt709:m=bt709:r=tv,format=yuv420p' \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 13 -g 15 -preset fast -movflags +faststart assets/tomas/natural.mp4
ffmpeg -nostdin -v error -y -i assets/tomas/natural.mp4 -t 8 -c copy ../muestra-contraluz/assets/tomas/natural.mp4
