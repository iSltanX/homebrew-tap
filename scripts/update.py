#!/usr/bin/env python3
"""Check, verify or refresh the curated Homebrew tap. Requires Python 3.9+."""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import macos
from definitions import ROOT, definitions, registry, require, unique_keys, validate_pin


def check_transition(p, version, sha256):
    validate_pin(version, sha256)
    old = p["version"]
    require(macos.version(version) >= macos.version(old), f"Refusing downgrade {old} -> {version}")
    require(version != old or sha256 == p["sha256"], f"Asset replaced at v{old}")


def asset(release, repo, name):
    matches = [a for a in release["assets"] if a["name"] == name]
    require(len(matches) == 1, f"{repo}: expected exactly one {name}")
    item = matches[0]
    expected = f"https://github.com/{repo}/releases/download/{release['tag_name']}/{name}"
    require(item["browser_download_url"] == expected and item["state"] == "uploaded",
            f"{repo}: unexpected URL or incomplete upload for {name}")
    digest = item.get("digest") or ""
    require(digest.startswith("sha256:"), f"{repo}: missing SHA-256 for {name}")
    validate_pin(release["tag_name"][1:], digest[7:])
    return item


def resolve(p, release, latest):
    repo = p["repository"]
    tag = release["tag_name"]
    require(release["draft"] is False and release["prerelease"] is False and
            release["published_at"] and tag.startswith("v"), f"{repo}: not a stable release")
    version = tag[1:]
    require(latest or version == p["version"], f"{repo}: unexpected release tag")
    validate_pin(version, p["sha256"])
    name = p["asset"].format(version=version)
    item = asset(release, repo, name)
    sha256 = item["digest"][7:]
    check_transition(p, version, sha256)
    return dict(p, version=version, sha256=sha256), item


def download(item, directory):
    path = directory / item["name"]
    subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location",
                    "--proto", "=https", "--proto-redir", "=https", "--max-time", "300",
                    "--retry", "3", "--output", path, item["browser_download_url"]], check=True)
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    require(path.stat().st_size == item["size"] and item["digest"] == "sha256:" + digest.hexdigest(),
            f"Size or SHA-256 mismatch for {path.name}")
    return path


def verify_checksums(text, name, digest):
    rows = [line.split(maxsplit=1) for line in text.splitlines()]
    matches = [row[0] for row in rows if len(row) == 2 and row[1].lstrip("*") == name]
    require(matches == [digest], f"Missing, ambiguous or conflicting checksum for {name}")


def verify(p, latest):
    repo = p["repository"]
    ref = "latest" if latest else "tags/v" + p["version"]
    print(f"Checking {repo} ({ref})", flush=True)
    release = json.loads(subprocess.check_output(
        ["gh", "api", "--hostname", "github.com", f"repos/{repo}/releases/{ref}"]))
    new, item = resolve(p, release, latest)
    with tempfile.TemporaryDirectory() as tmp:
        archive = download(item, Path(tmp))
        if p.get("checksums"):
            sums = download(asset(release, repo, p["checksums"]), Path(tmp))
            verify_checksums(sums.read_text(), archive.name, new["sha256"])
        macos.inspect(archive, new)
    print(f"Verified {archive.name} {new['sha256']}", flush=True)
    return new


def apply_pins(packages, pins):
    # The write job accepts only verified version/digest pairs, never Ruby or patches.
    require(pins.keys() == packages.keys(), "Unexpected package set")
    for name, p in packages.items():
        pin = pins[name]
        require(pin.keys() == {"version", "sha256"}, f"Unexpected fields for {name}")
        check_transition(p, **pin)
    return {name: dict(p, **pins[name]) for name, p in packages.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="compare definitions offline")
    mode.add_argument("--verify", action="store_true", help="also verify the pinned GitHub assets")
    mode.add_argument("--update", action="store_true", help="verify latest stable assets, then write")
    mode.add_argument("--apply-pins", action="store_true", help="CI only: replay tested pins from stdin")
    args = parser.parse_args()
    packages = registry()
    if not args.update:
        definitions(packages)
    if args.check:
        print(f"Checked {len(packages)} definitions")
        return
    if args.apply_pins:
        packages = apply_pins(packages, json.load(sys.stdin, object_pairs_hook=unique_keys))
    else:
        require(sys.platform == "darwin", "Release inspection requires macOS")
        # No writes until every archive has passed all checks.
        packages = {k: verify(p, args.update) for k, p in packages.items()}
    if args.update or args.apply_pins:
        definitions(packages, write=True)
        (ROOT / "packages.json").write_text(json.dumps(packages, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Error: {error}")
