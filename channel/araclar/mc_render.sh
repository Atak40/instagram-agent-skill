#!/bin/bash
# Kullanım: mc_render.sh <slug> <s1> <s2> <s3> <s5>   (ai-sahneler içindeki dosya adları)
# Motion Canvas ile Instagram (TR) videosu üretir: videolar/<slug>/ai-video/hikaye-motioncanvas_instagram.mp4
set -e
C=/home/user/instagram-agent-skill/channel; M=$C/araclar/motioncanvas; D=$C/videolar/$1; A=$D/ai-sahneler
cp $A/$2 $M/src/img/a_s1.png; cp $A/$3 $M/src/img/a_s2.png; cp $A/$4 $M/src/img/a_s3.png; cp $A/$5 $M/src/img/a_s5.png
cp $D/kapak_instagram.png $M/src/img/kapak.png; cp $D/mc_plan_tr.json $M/src/plan.json
P=$(python3 -c "import json;print(json.load(open('$D/mc_plan_tr.json'))['quote']['portrait'])"); cp $C/portreler/$P $M/src/img/portre.jpg
pkill -f "vite --port 9010" || true; rm -rf $M/output/project
cd $M && (nohup npx vite --port 9010 > /tmp/mc_vite_$1.log 2>&1 &); sleep 12
cd $C/araclar && (NODE_PATH=$(npm root -g) nohup node /tmp/claude-0/s/498265378495/scratchpad/mc2.js > /tmp/mc_run_$1.log 2>&1 &)
prev=-1; same=0
for i in $(seq 1 120); do sleep 10; n=$(ls $M/output/project 2>/dev/null | wc -l)
  if [ "$n" -gt 500 ] && [ "$n" = "$prev" ]; then same=$((same+1)); [ $same -ge 2 ] && break; else same=0; fi; prev=$n; done
pkill -f "mc2.js" || true; pkill -f "vite --port 9010" || true
mkdir -p $D/ai-video
ffmpeg -loglevel error -y -framerate 24 -i $M/output/project/%06d.jpeg -i $D/ses_hikaye_tr.wav -vf "tpad=stop_mode=clone:stop_duration=3,format=yuv420p" -t 25 -c:v libx264 -crf 20 -c:a aac -b:a 160k $D/ai-video/hikaye-motioncanvas_instagram.mp4
echo "$1 frames=$n $(ffprobe -v error -show_entries format=duration -of csv=p=0 $D/ai-video/hikaye-motioncanvas_instagram.mp4)"
