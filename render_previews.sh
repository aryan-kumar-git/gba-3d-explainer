#!/bin/zsh
# Low-res layout previews of every scene -> $OUT/Oxx.png   usage: render_previews.sh <outdir> [samples] [pct] [scene ...]
cd "$(dirname "$0")/blender"
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
OUT=$1; SM=${2:-12}; PC=${3:-35}; shift 3 2>/dev/null
mkdir -p $OUT
LIST=(${=@:-O01 O02 O03 O04 O05 O06 O07 O08 O09 O10 O12 O13 O14 O15 O16 O17})
for s in $LIST; do
  $BLENDER -b -P frame.py -- $s "$OUT/$s.png" $SM $PC 2>&1 | grep -E "WROTE|Error|Traceback|line [0-9]+" | head -4
done
echo ALL_DONE
