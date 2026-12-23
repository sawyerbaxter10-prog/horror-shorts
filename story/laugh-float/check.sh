#!/bin/bash
# frame/audio checks on the final export
f=${1:-final.mp4}
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size,bit_rate -of default=nw=1 "$f"
echo "--- freezedetect (>=0.5s still)"; ffmpeg -v info -i "$f" -vf "freezedetect=n=0.0008:d=0.5" -an -f null - 2>&1 | grep -E "freeze_(start|duration)" | head -20
echo "--- mpdecimate dropped (exact dup) frames"; ffmpeg -v info -i "$f" -vf "mpdecimate=hi=64:lo=32:frac=0.1" -an -f null - 2>&1 | grep -oE "drop_count:[0-9]+" | tail -1
echo "--- loudness"; ffmpeg -v info -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
