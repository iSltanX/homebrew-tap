"""Inspect release payloads without launching applications or modifying signatures."""

import plistlib
import re
import shutil
import subprocess
import tarfile
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from definitions import ARCHES, require


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def version(value):
    return (tuple(map(int, value.split("."))) + (0, 0))[:3]


def check_executable(binary, package, plist_minimum="0"):
    architectures = set(output("lipo", "-archs", binary).split())
    require(architectures == ARCHES[package["arch"]], f"{binary}: unexpected CPU {architectures}")
    for arch in architectures:
        commands = output("otool", "-arch", arch, "-l", binary)
        require(re.search(r"^\s*platform\s+(1|MACOS)$", commands, re.MULTILINE),
                f"{binary}: expected a macOS Mach-O")
        minimum = re.search(r"^\s*minos\s+([0-9.]+)$", commands, re.MULTILINE)
        require(minimum, f"{binary}: missing macOS deployment target")
        minimum = max(version(minimum[1]), version(plist_minimum))
        require(minimum == version(package["macos"]), f"{binary}: changed macOS minimum {minimum}")


@contextmanager
def unpack_app(archive, folder):
    if archive.suffix == ".zip":
        subprocess.run(["ditto", "-x", "-k", archive, folder], check=True)
        yield
    else:
        output("hdiutil", "attach", "-readonly", "-nobrowse", "-noautoopen",
               "-mountpoint", folder, archive)
        try:
            yield
        finally:
            output("hdiutil", "detach", folder)


def check_app(folder, p):
    app = folder / p["app"]
    require(app.is_dir() and not app.is_symlink(), f"Missing {p['app']}")
    info = app / "Contents/Info.plist"
    require(info.resolve().is_relative_to(app.resolve()), "External Info.plist")
    data = plistlib.loads(info.read_bytes())
    require(data["CFBundleIdentifier"] == p["bundle_id"], "Unexpected bundle identifier")
    require(data["CFBundleShortVersionString"] == p["version"], "Unexpected bundle version")
    binary = app / "Contents/MacOS" / data["CFBundleExecutable"]
    require(binary.resolve().parent == app.resolve() / "Contents/MacOS", "External executable")
    require(not data.get("LSMinimumSystemVersionByArchitecture"), "Review per-CPU macOS minimums")
    check_executable(binary, p, data["LSMinimumSystemVersion"])
    subprocess.run(["codesign", "--verify", "--deep", "--strict", app], check=True)


def check_cli(folder, archive, p):
    # Copy only the regular file Homebrew will install, never extract paths from tar.
    binary = folder / p["binary"]
    with tarfile.open(archive, "r:gz") as tar:
        expected = f"{archive.name.removesuffix('.tar.gz')}/{binary.name}"
        member = tar.getmember(expected)
        require(member.isfile() and member.mode & 0o111, f"Missing executable {expected}")
        with tar.extractfile(member) as source, binary.open("wb") as target:
            shutil.copyfileobj(source, target)
    check_executable(binary, p)
    subprocess.run(["codesign", "--verify", "--strict", binary], check=True)


def inspect(archive, package):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        if package["type"] == "cask":
            with unpack_app(archive, folder):
                check_app(folder, package)
        else:
            check_cli(folder, archive, package)
