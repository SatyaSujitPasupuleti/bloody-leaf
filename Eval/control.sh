#!/bin/bash
# Run from a quiet desktop. Each JSON line is a new process, including the first pair.
set -euo pipefail
cd "$(dirname "$0")"
root="$(cd .. && pwd)"
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
control="$temp/Control.app"
mkdir -p "$control/Contents/MacOS"
cp Control/Info.plist "$control/Contents/"
compiler=${BLOOD_BIN:-$(command -v blood)}
export BLOOD_TOOLCHAIN=${BLOOD_TOOLCHAIN:-local} BLOOD_CALLS=off
export BLOOD_DB="$temp/db" XDG_CACHE_HOME="${LEAF_CACHE:-$temp/cache}"
(cd Control && "$compiler" build --release --opt s --lto thin -o "$control/Contents/MacOS/Control") >&2
codesign --force --sign - "$control"
xcrun clang -O2 -fobjc-arc -DLEAF_STARTUP_CONTROL -framework AppKit launch.m -o "$temp/launch"
if [[ "${1:-}" == --build-only ]]; then exit 0; fi
unset LEAF_FIXTURE LEAF_HOVER LEAF_COLD
leaf="$root/Leaf.app"
for app in "$control" "$leaf" "$leaf" "$control" "$control" "$leaf" "$leaf" "$control" "$control" "$leaf"; do
  "$temp/launch" "$app"
done
