#!/bin/bash
# Usage: bash carousel-kit/story_from_slides.sh out.mp4 slide1.jpg slide2.jpg ...
# Builds a 1080x1920 Instagram Story video: each 1080x1350 slide for SEC seconds (default 6, set env SEC) on a cream background,
# with a "Full post on our feed" line at the bottom, and a fade between slides.
set -e
OUT=$1; shift
SEC=${SEC:-6}; FO=$(python3 -c "print($SEC-0.3)")
FONT=$(fc-match -f '%{file}' 'DejaVu Sans:bold')
ARGS=(); F=""; i=0
for s in "$@"; do
  ARGS+=(-loop 1 -t $SEC -i "$s")
  F+="[$i:v]scale=1080:1350,pad=1080:1920:0:200:color=0xF1E8D8,drawtext=fontfile=$FONT:text='Full post on our feed':fontcolor=0x2A211B:fontsize=46:x=(w-text_w)/2:y=1640,format=yuv420p,fade=t=in:st=0:d=0.3,fade=t=out:st=$FO:d=0.3,setsar=1,fps=30[v$i];"
  i=$((i+1))
done
C=""; for j in $(seq 0 $((i-1))); do C+="[v$j]"; done
ffmpeg -y -loglevel error "${ARGS[@]}" -f lavfi -t $((i*SEC)) -i anullsrc=r=44100:cl=stereo -filter_complex "${F}${C}concat=n=$i:v=1:a=0[v]" -map "[v]" -map $i:a -c:v libx264 -b:v 2600k -pix_fmt yuv420p -c:a aac -shortest -movflags +faststart "$OUT"
