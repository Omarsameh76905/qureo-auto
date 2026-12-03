#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

python3 -m pip install --upgrade pip
python3 -m pip install -r requirements-build.txt

rm -rf protected
mkdir -p protected

pyarmor gen -r \
  --private \
  --obf-module 1 \
  --obf-code 2 \
  --platform android.aarch64 \
  --platform android.armv7 \
  -O protected \
  qcore

cp main.py protected/main.py

buildozer -v android debug

echo "Build finished. APK output is in bin/"
