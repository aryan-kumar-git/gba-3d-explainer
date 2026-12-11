#!/bin/zsh
# After the render: composite the 2D layer over the plates, mix audio, mux -> render/OilChange_final.mp4
cd "$(dirname "$0")"
export GBA_TMP=${GBA_TMP:-${TMPDIR:-/tmp}/gba_explainer}; TMP=$GBA_TMP/video; mkdir -p $TMP
rm -f $TMP/*.jpg      # re-composite every frame (avatar export may have changed)
echo "$(date +%H:%M:%S) compositing"
python3 compose_oil.py video || exit 1
echo "$(date +%H:%M:%S) mixing"
MIXOUT=$TMP python3 mix_oil.py || exit 1
cp $TMP/OilChange_final.mp4 render/OilChange_final.mp4 && cp $TMP/mix.wav render/OilChange_mix.wav
ffmpeg -hide_banner -nostats -i render/OilChange_final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E " I:|Peak:" | tail -2
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact render/OilChange_final.mp4
echo "$(date +%H:%M:%S) FINISHED"
