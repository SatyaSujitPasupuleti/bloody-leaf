#!/bin/bash
# Run from any directory. Build in a clean staging folder before updating Leaf.app.
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
mode=${1:---build}
case "$mode" in
  --core|--test|--build|--package) ;;
  *) echo "Usage: bash build.sh [--core|--test|--build|--package]" >&2; exit 2 ;;
esac
if (( $# > 1 )); then echo "Pass one build mode." >&2; exit 2; fi

# Prefer a caller-selected installation. The last location supports the original workspace.
compiler=${BLOOD_BIN:-$(command -v blood || true)}
if [[ -z "$compiler" ]]; then
  for candidate in "$root/.blood/bin/blood" "$root/../../let-s-make-a-macos-native/.blood/bin/blood"; do
    if [[ -x "$candidate" ]]; then compiler=$candidate; break; fi
  done
fi
if [[ ! -x "$compiler" || -d "$compiler" ]]; then
  echo "Install Blood on PATH or set BLOOD_BIN to the Blood executable." >&2
  exit 1
fi
compiler="$(cd "$(dirname "$compiler")" && pwd)/$(basename "$compiler")"
export PATH="$(dirname "$compiler"):$PATH"
export BLOOD_TOOLCHAIN=${BLOOD_TOOLCHAIN:-local} BLOOD_CALLS=off
export BLOOD_DB=${BLOOD_DB:-"$root/.build/db"} XDG_CACHE_HOME="${LEAF_CACHE:-$root/.build/cache}"
if [[ -z "${DEVELOPER_DIR:-}" && -d /Applications/Xcode.app ]]; then
  export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
fi
mkdir -p "$XDG_CACHE_HOME"
cd "$root/Source"
if [[ "$mode" == --core ]]; then exec "$compiler" test leafcore; fi
"$compiler" test
if [[ "$mode" == --test ]]; then exit 0; fi

stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
app="$stage/Leaf.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
"$compiler" build --release --opt s --lto thin -o "$app/Contents/MacOS/Leaf"
plutil -lint Info.plist
cp index.html "$app/Contents/Resources/"
cp Vendor/zip/LICENSE "$app/Contents/Resources/Blood-ZIP-LICENSE.txt"
cp Info.plist "$app/Contents/"
xattr -cr "$app"
codesign --force --sign - "$app"
codesign --verify --strict "$app"
ditto --noextattr "$app" "$root/Leaf.app"
codesign --verify "$root/Leaf.app"
if [[ "$mode" == --package ]]; then
  ditto -c -k --noextattr --keepParent "$app" "$stage/Leaf.zip"
  mv "$stage/Leaf.zip" "$root/Leaf.zip"
fi
