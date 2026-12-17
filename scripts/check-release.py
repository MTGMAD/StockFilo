#!/usr/bin/env python3
"""Check release metadata and require all eight packages before assembly."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tomllib
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PACKAGE_SUFFIXES = (".exe", ".msi", ".dmg", ".deb", ".rpm", ".AppImage", ".snap", ".flatpak")


def check_metadata(root=ROOT, ref=None):
    package = json.loads((root / "package.json").read_text())
    lock = json.loads((root / "package-lock.json").read_text())
    tauri = json.loads((root / "src-tauri/tauri.conf.json").read_text())
    cargo = tomllib.loads((root / "src-tauri/Cargo.toml").read_text())["package"]
    cargo_lock = tomllib.loads((root / "src-tauri/Cargo.lock").read_text())
    rust_package = next(p for p in cargo_lock["package"] if p["name"] == "stockfolio" and "source" not in p)
    versions = [package["version"], lock["version"], lock["packages"][""]["version"], tauri["version"], cargo["version"], rust_package["version"]]
    if len(set(versions)) != 1 or not re.fullmatch(r"\d+\.\d+\.\d+", versions[0]):
        raise ValueError(f"Package versions disagree or are invalid: {versions}")
    version = versions[0]
    if ref and ref.startswith("refs/tags/") and ref != f"refs/tags/v{version}":
        raise ValueError(f"Release tag {ref} does not match version {version}")
    for group in ("dependencies", "devDependencies"):
        if package[group] != lock["packages"][""][group]:
            raise ValueError(f"package-lock.json {group} disagree with package.json")
    for npm_name, rust_name in (
        ("api", "tauri"),
        ("plugin-dialog", "tauri-plugin-dialog"),
        ("plugin-fs", "tauri-plugin-fs"),
        ("plugin-notification", "tauri-plugin-notification"),
        ("plugin-shell", "tauri-plugin-shell"),
    ):
        npm_version = lock["packages"][f"node_modules/@tauri-apps/{npm_name}"]["version"]
        rust_versions = {p["version"] for p in cargo_lock["package"] if p["name"] == rust_name}
        if len(rust_versions) != 1 or next(iter(rust_versions)).split(".")[:2] != npm_version.split(".")[:2]:
            raise ValueError(f"Tauri versions must match: @tauri-apps/{npm_name} {npm_version}, {rust_name} {rust_versions}")
    if package["license"] != "Apache-2.0" or lock["packages"][""]["license"] != "Apache-2.0":
        raise ValueError("npm license metadata must match the Apache-2.0 LICENSE")
    metadata = ET.parse(root / "src-tauri/linux/com.stockfolio.app.metainfo.xml")
    if metadata.find(f"releases/release[@version='{version}']") is None:
        raise ValueError(f"AppStream release notes are missing version {version}")
    notes = (root / "docs/release-notes.md").read_text()
    if f"Stockfolio {version}" not in notes:
        raise ValueError("Release notes must identify the package version")
    print(f"Release metadata verified: {version}")
    return version


def assemble_assets(source, output, version):
    source, output = Path(source).resolve(), Path(output).resolve()
    if source == output or source in output.parents or output in source.parents:
        raise ValueError("Asset input and output directories must be separate")
    files = [p for p in source.rglob("*") if p.is_file()]
    selected = []
    for suffix in PACKAGE_SUFFIXES:
        matches = [p for p in files if p.name.endswith(suffix)]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one {suffix} package, found {len(matches)}")
        package = matches[0]
        if not re.search(rf"(?<![\d.]){re.escape(version)}(?!\d|\.\d)", package.name) or package.stat().st_size == 0:
            raise ValueError(f"Empty package or wrong version: {package.name}")
        selected.append(package)
    if len(files) != len(selected):
        raise ValueError("Unexpected files in release artifacts")
    if output.exists() and any(output.iterdir()):
        raise ValueError(f"Output directory must be empty: {output}")
    output.mkdir(parents=True, exist_ok=True)
    checksums = []
    for package in sorted(selected, key=lambda p: p.name):
        target = output / package.name
        shutil.copyfile(package, target)
        with target.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        checksums.append(f"{digest}  {target.name}\n")
    (output / "SHA256SUMS").write_text("".join(checksums))
    print(f"Verified all {len(selected)} release packages and wrote SHA256SUMS to {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if bool(args.assets) != bool(args.output):
        parser.error("--assets and --output must be supplied together")
    version = check_metadata(ref=os.environ.get("GITHUB_REF"))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
            stream.write(f"version={version}\n")
    if args.assets:
        assemble_assets(args.assets, args.output, version)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, StopIteration, OSError) as error:
        sys.exit(f"Release validation failed: {error}")
