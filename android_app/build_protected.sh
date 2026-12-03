#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if grep -q 'PASTE_NEW_' qcore/private_secrets.py; then
  echo "ERROR: Configure BOT_TOKEN and LOG_BOT_TOKEN in qcore/private_secrets.py, or generate that file from GitHub Actions secrets."
  exit 2
fi

python3 -m pip install --upgrade pip
python3 -m pip install -r requirements-build.txt

rm -rf protected
mkdir -p protected

# Generate Android-compatible PyArmor runtime binaries for both ABIs in buildozer.spec.
pyarmor gen -r \
  --private \
  --obf-module 1 \
  --obf-code 2 \
  --platform android.aarch64 \
  --platform android.armv7 \
  -O protected \
  qcore

# Keep only this tiny launcher readable; all application modules and secrets are obfuscated.
cp main.py protected/main.py

# Buildozer packages the protected directory, not the original Python source tree.
buildozer -v android debug

echo
echo "Build finished. APK output is in: bin/"
