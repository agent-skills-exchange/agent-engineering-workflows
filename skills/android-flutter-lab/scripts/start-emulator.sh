#!/usr/bin/env bash
# Existing visible emulator launcher; review qualified host/display policy first.
set -euo pipefail

AVD_NAME="${1:?explicit approved AVD name required}"
LOG="${2:?explicit private log path required}"

: "${ANDROID_HOME:?explicit approved Android SDK path required}"
export PATH="$PATH:$ANDROID_HOME/emulator:$ANDROID_HOME/platform-tools"
# Inherit the actual display/platform settings; do not invent session defaults.

if pgrep -f "qemu-system.*${AVD_NAME}" >/dev/null 2>&1; then
  echo "Emulator already running for ${AVD_NAME}"
  adb devices -l
  exit 0
fi

echo "Starting ${AVD_NAME} (log: ${LOG})"
exec "$ANDROID_HOME/emulator/emulator" \
  -avd "$AVD_NAME" \
  -gpu swiftshader_indirect \
  -no-boot-anim \
  >>"$LOG" 2>&1
