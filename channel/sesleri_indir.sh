#!/bin/bash
# Ses modellerini indirir (ücretsiz, Piper). Kullanım: bash sesleri_indir.sh
mkdir -p .voices && cd .voices
H=https://huggingface.co
curl -sSfL -o en_GB-cori-high.onnx      $H/rhasspy/piper-voices/resolve/main/en/en_GB/cori/high/en_GB-cori-high.onnx
curl -sSfL -o en_GB-cori-high.onnx.json $H/rhasspy/piper-voices/resolve/main/en/en_GB/cori/high/en_GB-cori-high.onnx.json
curl -sSfL -o tr_eren.onnx      $H/99eren99/piper-turkish-tts/resolve/main/model.onnx
curl -sSfL -o tr_eren.onnx.json $H/99eren99/piper-turkish-tts/resolve/main/config.json
echo "hazır: $(pwd)"
