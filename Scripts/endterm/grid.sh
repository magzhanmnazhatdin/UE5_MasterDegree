#!/bin/bash
# grid.sh out cols img... -> contact sheet from Saved/cap
cd /d/Projects/UnrealProjects/UniProjects/Task0/Saved/cap; o=$1; c=$2; shift 2; n=$#; r=$(( (n+c-1)/c )); i=0; rm -rf _g; mkdir _g
for f in "$@"; do cp $f.png _g/$(printf %02d $i).png; i=$((i+1)); done
ffmpeg -v error -y -i _g/%02d.png -vf "scale=${W:-560}:-1,tile=${c}x${r}" -frames:v 1 $o.png
