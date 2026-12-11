#!/bin/zsh
# Overnight: render every animated scene locally (resumable), move each finished scene into frames/anim
# (handy when frames/ is a cloud-synced folder that times out on many small writes),
# then composite the 2D layer, mix the audio and mux the final video.   usage: render_anim_oil.sh [samples]
cd "$(dirname "$0")"
P=$PWD; SM=${1:-32}
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
LOCAL=${GBA_TMP:-${TMPDIR:-/tmp}/gba_explainer}/anim_local; mkdir -p $LOCAL frames/anim
typeset -A NF; NF=(O01 164 O03 73 O04 182 O05 99 O06 249 O08 92 O09 160 O10 144 O12 177 O13 57 O14 141 O15 75 O16 102)
for S in O06 O04 O12 O01 O09 O10 O14 O16 O05 O08 O15 O03 O13; do
  n=$NF[$S]
  have=$(ls frames/anim/$S/*.png 2>/dev/null | wc -l | tr -d ' ')
  if [[ $have -ge $n ]]; then echo "$(date +%H:%M:%S) $S already complete ($have)"; continue; fi
  echo "$(date +%H:%M:%S) start $S ($n frames)"
  (cd blender && $BLENDER -b -P anim_oil.py -- $S $LOCAL/$S $SM 100 2>&1 | grep -E "Error|Traceback|DONE")
  got=$(ls $LOCAL/$S/*.png 2>/dev/null | wc -l | tr -d ' ')
  find $LOCAL/$S -name '*.png' -size 0 -delete
  echo "$(date +%H:%M:%S) $S rendered $got/$n"
  mkdir -p frames/anim/$S && cp $LOCAL/$S/* frames/anim/$S/ && rm -rf $LOCAL/$S && echo "$(date +%H:%M:%S) $S moved to frames/anim"
done
echo "$(date +%H:%M:%S) RENDER ALL DONE"
