#!/bin/bash
# installer.sh : le moteur (llama.cpp, licence MIT) et le modèle libre Gemma 4 26B-A4B (Apache 2.0), aux versions essayées le
# 25/12/2026. Le modèle est vérifié par son empreinte : un fichier changé en ligne ferait échouer le robot au lieu de tourner à l'aveugle.
set -e
VERSION=b13714
FICHIER="${FICHIER:-gemma-4-26B-A4B-it-UD-IQ4_NL.gguf}"
EMPREINTE="${EMPREINTE-eeb867f279ea5a3d52a0dc15fe8ada677b3328a328530957f3f9a5da93cb10b8}"
arch=$([ "$(uname -m)" = aarch64 ] && echo arm64 || echo x64)
mkdir -p llama l
curl -sfL --retry 5 -o l.bin "https://github.com/ggml-org/llama.cpp/releases/download/$VERSION/llama-$VERSION-bin-ubuntu-$arch.tar.gz"
tar xf l.bin -C l
cp -a "$(dirname "$(find l -name llama-server | head -1)")"/. llama/
rm -rf l l.bin
if [ "$1" = sens ]; then  # le petit modèle de verifier.py (bge-m3, licence MIT)
  curl -sfL --retry 5 --retry-all-errors -o sens.gguf "https://huggingface.co/gpustack/bge-m3-GGUF/resolve/2d48f1737679ad900d5c26c5aad5410e9c70fdca/bge-m3-Q8_0.gguf"
  echo "950f4a8e5e19477a6d3c26d2f162233c20002c601f75e4b002e3239997821167  sens.gguf" | sha256sum -c -
  exit 0
fi
curl -sfL --retry 5 --retry-all-errors -o m.gguf "https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/resolve/c099eb48e663fd284577b04978a94ffccb261841/$FICHIER"
if [ -n "$EMPREINTE" ]; then echo "$EMPREINTE  m.gguf" | sha256sum -c -; else sha256sum m.gguf; fi
free -g
