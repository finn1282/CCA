#!/usr/bin/env bash
# Build deploy/sawitsense.zip for Azure App Service (Linux, Python). Run from 03_software/:
#   bash deploy/make_package.sh
# Contains runtime code, dashboard and the model files (M1 m1_ripeness ~16 MB; M3/M4 m34_drone ~12 MB when trained),
# so the model is NOT on the critical path via Blob/SAS (S-18). No tests, data or secrets.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf deploy/build deploy/sawitsense.zip
mkdir -p deploy/build
cp -r src/app src/static deploy/build/
rm -rf deploy/build/app/__pycache__ deploy/build/static/heatmaps/* deploy/build/app/runtime 2>/dev/null || true
grep -vE '^(pytest|httpx)' src/requirements.txt > deploy/build/requirements.txt
mkdir -p deploy/build/models
for m in m1_ripeness m34_drone; do   # M1 (camera) required; M3/M4 (drone) optional until trained
  if [ -f "models/$m.onnx" ] && [ -f "models/$m.json" ]; then
    cp "models/$m.onnx" "models/$m.json" deploy/build/models/ && echo "model: $m included"
  else
    echo "WARNING: models/$m.onnx/.json missing — that model's endpoint returns 503 / 'not available'"
  fi
done
(cd deploy/build && python3 -c "import shutil; shutil.make_archive('../sawitsense', 'zip', '.')")
echo "built deploy/sawitsense.zip ($(du -h deploy/sawitsense.zip | cut -f1))"
echo "summary prompt version in this zip: $(sed -nE 's/^PROMPT_VERSION = "([^"]+)".*/\1/p' deploy/build/app/nlp.py)  (git $(git rev-parse --short HEAD 2>/dev/null || echo '?'))"
echo "LLM: Grafilab defaults in code (https://llm.grafilab.ai/v1, gemini/gemini-3.6-flash); only SAWIT_LLM_API_KEY goes into App Settings (DEPLOY_AZURE §4b)"
