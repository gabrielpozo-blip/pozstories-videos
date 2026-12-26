#!/bin/sh
# run once per session, from anywhere: installs what the video maker needs into <repo>/voice
set -e; cd "$(dirname "$0")/.."; mkdir -p voice out; cd voice
pip install --break-system-packages -q cairocffi numpy kokoro-onnx soundfile sherpa-onnx
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s kokoro.onnx ] || curl -sSL -o kokoro.onnx $K/kokoro-v1.0.fp16.onnx; [ -s voices.bin ] || curl -sSL -o voices.bin $K/voices-v1.0.bin
[ -d sherpa-onnx-whisper-base.en ] || { curl -sSL -o w.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2; tar xjf w.tar.bz2; rm w.tar.bz2; }
fc-list | grep -qi poppins || { mkdir -p ~/.fonts; curl -sSL -o ~/.fonts/Poppins-Bold.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-Bold.ttf; fc-cache -f; }
fc-list | grep -qi lilita || { mkdir -p ~/.fonts; curl -sSL -o ~/.fonts/LilitaOne-Regular.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/lilitaone/LilitaOne-Regular.ttf; fc-cache -f; }
fc-list | grep -qi berkshire || { mkdir -p ~/.fonts; curl -sSL -o ~/.fonts/BerkshireSwash-Regular.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/berkshireswash/BerkshireSwash-Regular.ttf; fc-cache -f; }
echo ready
