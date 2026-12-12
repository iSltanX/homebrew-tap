"""The registry is the allowlist. No release-supplied text becomes Ruby code."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MACOS = {"11.0": "big_sur", "12.0": "monterey", "13.0": "ventura", "14.0": "sonoma",
         "15.0": "sequoia", "26.0": "tahoe", "27.0": "golden_gate"}
ARCHES = {"arm64": {"arm64"}, "universal": {"arm64", "x86_64"}}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_keys(pairs):
    data = {}
    for key, value in pairs:
        require(key not in data, f"Duplicate key: {key}")
        data[key] = value
    return data


def validate_pin(version, sha256):
    require(re.fullmatch(r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}", version, re.ASCII),
            f"Expected a stable x.y.z version, got {version!r}")
    require(re.fullmatch("[0-9a-f]{64}", sha256), "Invalid SHA-256")


def registry():
    packages = json.loads((ROOT / "packages.json").read_text(), object_pairs_hook=unique_keys)
    require(isinstance(packages, dict) and packages, "Empty package registry")
    common = {"type", "name", "repository", "description", "asset", "checksums", "arch",
              "macos", "version", "sha256"}
    for token, p in packages.items():
        specific = {"app", "bundle_id", "auto_updates"} if p["type"] == "cask" else {"binary", "license"}
        require(not p.keys() - common - specific, f"{token}: unknown registry fields")
        require(re.fullmatch("[a-z][a-z0-9-]*", token), f"Invalid token: {token}")
        require(re.fullmatch(r"iSltanX/[A-Za-z0-9_-]+", p["repository"]), "Unexpected repository")
        require(token != "markiv" and p["repository"].lower() != "isltanx/markiv",
                "Unreleased project")
        require(p["arch"] in ARCHES and p["macos"] in MACOS, f"{token}: unsupported platform")
        validate_pin(p["version"], p["sha256"])
        require(re.fullmatch(r"[A-Za-z0-9_.-]+\{version\}[A-Za-z0-9_.-]+", p["asset"]),
                f"{token}: invalid asset template")
        require("checksums" not in p or p["checksums"] in ("SHA256SUMS", "SHA256SUMS.txt"),
                f"{token}: unknown checksum file")
        for key in ("name", "description"):
            require(p[key] and p[key].isprintable() and "#" not in p[key], f"{token}: invalid {key}")
        if p["type"] == "cask":
            require(p["asset"].endswith((".zip", ".dmg")), "Expected DMG or ZIP")
            require(re.fullmatch(r"[\w\u064b-\u065f .+-]+\.app", p["app"]), "Invalid app name")
            require(re.fullmatch(r"[A-Za-z0-9.-]+", p["bundle_id"]), "Invalid bundle ID")
            require(isinstance(p.get("auto_updates", False), bool), "Invalid auto_updates")
        else:
            require(p["type"] == "formula" and p["asset"].endswith(".tar.gz"), "Unknown package type")
            require(p["binary"] == token, "Expected a single matching CLI")
            require(isinstance(p["license"], list) and p["license"] and
                    all(re.fullmatch("[A-Za-z0-9.-]+", x) for x in p["license"]),
                    "Invalid SPDX license")
    return packages


def render(token, p):
    homepage = "https://github.com/" + p["repository"]
    version, digest = p["version"], p["sha256"]
    desc = json.dumps(p["description"], ensure_ascii=False)
    os_name = MACOS[p["macos"]]
    system = ":macos" if os_name == "big_sur" else f"macos: :{os_name}"
    arch = "  depends_on arch: :arm64\n" if p["arch"] == "arm64" else ""
    url = homepage + "/releases/download/v{version}/" + p["asset"]
    if p["type"] == "cask":
        updates = "  auto_updates true\n" if p.get("auto_updates") else ""
        name = json.dumps(p["name"], ensure_ascii=False)
        url = url.replace("{version}", "#{version}")
        return f'''cask "{token}" do
  version "{version}"
  sha256 "{digest}"

  url "{url}"
  name {name}
  desc {desc}
  homepage "{homepage}"

{updates}{arch}  depends_on {system}

  app "{p['app']}"
end
'''
    license_id = json.dumps(p["license"][0]) if len(p["license"]) == 1 else (
        "any_of: " + json.dumps(p["license"]))
    test = ""
    if token == "tastir":
        test = '''
    system bin/"tastir", "schema", "--out", testpath/"schemas"
    system bin/"tastir", "schema", "--check", testpath/"schemas"'''
    return f'''class {''.join(part.capitalize() for part in token.split('-'))} < Formula
  desc {desc}
  homepage "{homepage}"
  url "{url.format(version=version)}"
  sha256 "{digest}"
  license {license_id}

{arch}  depends_on {system}

  def install
    bin.install "{token}"
    doc.install "THIRD-PARTY-NOTICES.md"
  end

  test do
    assert_match version.to_s, shell_output("#{{bin}}/{token} --version"){test}
  end
end
'''


def definitions(packages, *, write=False):
    files = {}
    for token, p in packages.items():
        directory = ROOT / ("Casks" if p["type"] == "cask" else "Formula")
        require(not directory.is_symlink(), f"Unexpected symlink: {directory}")
        path = directory / f"{token}.rb"
        require(not path.is_symlink(), f"Unexpected symlink: {path}")
        files[path] = render(token, p)
    for directory in ("Casks", "Formula"):
        extra = set((ROOT / directory).rglob("*.rb")) - files.keys()
        require(not extra, f"Unregistered definitions: {extra}")
    for path, content in files.items():
        if write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(content)
        else:
            require(path.is_file() and path.read_text() == content, f"Out of sync: {path}")
