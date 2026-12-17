#!/usr/bin/env bash
# Build a downloadable bundle without embedding this builder's local repo URL.
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
root="$PWD"
build_root="$(mktemp -d "${RUNNER_TEMP:-/tmp}/stockfolio-flatpak-release.XXXXXX")"
snapshot="$build_root/source"
mkdir -p "$snapshot/src-tauri" "$build_root/cargo-home" "$root/release-assets"

cp -a src "$snapshot/"
cp package.json package-lock.json index.html tsconfig.json tsconfig.node.json vite.config.ts "$snapshot/"
cp -a src-tauri/{src,icons,capabilities,linux,Cargo.toml,Cargo.lock,build.rs,tauri.conf.json} "$snapshot/src-tauri/"
cp src-tauri/linux/flatpak/com.stockfolio.app.yml "$build_root/"

# Use the same independent keychain namespace as the local Flatpak builder.
python3 - "$snapshot/src-tauri/src/secrets.rs" <<'PY'
from pathlib import Path
import sys
path = Path(sys.argv[1])
original = 'const SERVICE: &str = "com.stockfolio.app";'
source = path.read_text()
if source.count(original) != 1:
    sys.exit("Flatpak credential namespace patch no longer matches secrets.rs")
path.write_text(source.replace(original, 'const SERVICE: &str = "com.stockfolio.app.flatpak";'))
PY

# Download dependencies outside the sandbox; the SDK build stays offline.
cd "$snapshot"
npm ci --no-fund
npm run build
mkdir -p src-tauri/.cargo
export CARGO_HOME="$build_root/cargo-home"
(cd src-tauri && cargo vendor --locked vendor > .cargo/config.toml)
version="$(node -p "require('./src-tauri/tauri.conf.json').version")"
cd "$build_root"
flatpak-builder --user --force-clean --disable-updates --disable-rofiles-fuse \
  --jobs="${STOCKFOLIO_BUILD_JOBS:-4}" --state-dir=state --repo=repo \
  build-dir com.stockfolio.app.yml
flatpak build-bundle --runtime-repo=https://flathub.org/repo/flathub.flatpakrepo \
  repo "$root/release-assets/Stockfolio_${version}_x86_64.flatpak" com.stockfolio.app
ostree --repo="$build_root/verify-repo" init --mode=archive-z2
flatpak build-import-bundle "$build_root/verify-repo" "$root/release-assets/Stockfolio_${version}_x86_64.flatpak"
echo "Flatpak built from snapshot: $build_root"
