import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import definitions
import macos
import update


def release(p, version):
    tag = "v" + version
    name = p["asset"].format(version=version)
    url = f"https://github.com/{p['repository']}/releases/download/{tag}/{name}"
    return {
        "draft": False, "prerelease": False, "published_at": "2026-12-01T00:00:00Z",
        "tag_name": tag,
        "assets": [{"name": name, "state": "uploaded", "browser_download_url": url,
                    "digest": "sha256:" + p["sha256"]}],
    }


class Releases(unittest.TestCase):
    def setUp(self):
        self.p = definitions.registry()["raff"]
        self.p.update(version="8.0.0", sha256="a" * 64)
        self.r = release(self.p, "8.0.0")

    def test_stable_update_including_numeric_major_order(self):
        new = release(self.p, "10.0.0")
        new["assets"][0]["digest"] = "sha256:" + "b" * 64
        result, _ = update.resolve(self.p, new, latest=True)
        self.assertEqual((result["version"], result["sha256"]), ("10.0.0", "b" * 64))
        with self.assertRaises(ValueError):
            update.resolve(self.p, new, latest=False)

    def test_reject_unpublished_or_unstable_releases(self):
        for field, value in (("draft", True), ("prerelease", True), ("published_at", None)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                update.resolve(self.p, dict(self.r, **{field: value}), latest=True)
        for bad in ("7.9.9", "9.0.0-rc.1", "latest", '9.0.0"#{exit}', "08.0.0"):
            with self.subTest(version=bad), self.assertRaises(ValueError):
                update.resolve(self.p, release(self.p, bad), latest=True)

    def test_reject_missing_or_ambiguous_asset(self):
        for assets in ([], self.r["assets"] * 2):
            with self.assertRaises(ValueError):
                update.resolve(self.p, dict(self.r, assets=assets), latest=True)

    def test_reject_mismatched_or_replaced_assets(self):
        for field, value in (("digest", "sha256:" + "b" * 64), ("digest", None),
                             ("digest", "sha256:bad"), ("state", "open"),
                             ("browser_download_url", "https://example.org/file.dmg"),
                             ("name", "other.dmg")):
            bad = copy.deepcopy(self.r)
            bad["assets"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                update.resolve(self.p, bad, latest=True)

    def test_digest_is_checked_against_bytes(self):
        item = self.r["assets"][0]
        item.update(size=3, digest="sha256:" + hashlib.sha256(b"abc").hexdigest())
        with tempfile.TemporaryDirectory() as folder, patch("update.subprocess.run"):
            archive = Path(folder) / item["name"]
            archive.write_bytes(b"abc")
            self.assertEqual(update.download(item, Path(folder)), archive)
            archive.write_bytes(b"abd")
            with self.assertRaises(ValueError):
                update.download(item, Path(folder))

    def test_independent_checksum_list(self):
        valid = f"{self.p['sha256']}  foo.dmg"
        update.verify_checksums("unrelated\n" + valid, "foo.dmg", self.p["sha256"])
        for bad in ("", valid + "\n" + valid, valid + ".sig", "b" * 64 + " *foo.dmg"):
            with self.assertRaises(ValueError):
                update.verify_checksums(bad, "foo.dmg", self.p["sha256"])

    def test_failure_on_later_package_writes_nothing(self):
        with patch.object(sys, "argv", ["update.py", "--update"]), \
             patch.object(sys, "platform", "darwin"), \
             patch("update.verify", side_effect=[self.p, ValueError("invalid")]), \
             patch("update.definitions") as generate, patch.object(Path, "write_text") as write:
            with self.assertRaisesRegex(ValueError, "invalid"):
                update.main()
            generate.assert_not_called()
            write.assert_not_called()


class Tap(unittest.TestCase):
    def test_checked_in_definitions(self):
        packages = definitions.registry()
        definitions.definitions(packages)
        self.assertNotIn("markiv", packages)
        self.assertEqual(packages["nasq"]["app"], "Nasaq.app")
        self.assertEqual(packages["naffith"]["app"], "نَفِّذ.app")
        self.assertEqual(packages["tastir"]["type"], "formula")

    def test_replay_only_changes_pins(self):
        packages = definitions.registry()
        pins = {n: {k: p[k] for k in ("version", "sha256")} for n, p in packages.items()}
        self.assertEqual(update.apply_pins(packages, pins), packages)
        for field, value in (("app", "Other.app"), ("version", "0.0.0"), ("sha256", "bad")):
            bad = copy.deepcopy(pins)
            bad["raff"][field] = value
            with self.assertRaises(ValueError):
                update.apply_pins(packages, bad)
        del pins["tastir"]
        with self.assertRaises(ValueError):
            update.apply_pins(packages, pins)

    def test_duplicate_keys_and_unsafe_sources(self):
        with self.assertRaises(ValueError):
            json.loads('{"x": 1, "x": 2}', object_pairs_hook=definitions.unique_keys)
        pkg = definitions.registry()["raff"]
        for field, value in (("repository", "iSltanX/Markiv"), ("repository", "other/Raff"),
                             ("asset", "../{version}.dmg"), ("app", "../Raff.app"),
                             ("name", "#{exit}"), ("arch", "any")):
            raw = json.dumps({"raff": dict(pkg, **{field: value})})
            with patch.object(Path, "read_text", return_value=raw), self.assertRaises(ValueError):
                definitions.registry()

    def test_stale_or_unregistered_ruby_is_blocked(self):
        packages = definitions.registry()
        with tempfile.TemporaryDirectory() as tmp, patch.object(definitions, "ROOT", Path(tmp)):
            definitions.definitions(packages, write=True)
            definitions.definitions(packages)
            path = Path(tmp) / "Casks/raff.rb"
            path.write_text(path.read_text() + "unexpected\n")
            with self.assertRaisesRegex(ValueError, "Out of sync"):
                definitions.definitions(packages)
            (path.parent / "extra.rb").touch()
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                definitions.definitions(packages, write=True)

    def test_wrong_target_platform(self):
        p = {"arch": "arm64", "macos": "11.0"}
        with patch("macos.output", side_effect=["arm64", " platform 2\n minos 11.0"]):
            with self.assertRaisesRegex(ValueError, "macOS Mach-O"):
                macos.check_executable("app", p)

    def test_compare_macho_and_plist_floors(self):
        p = {"arch": "arm64", "macos": "11.0"}
        with patch("macos.output", side_effect=["arm64", " platform 1\n minos 11.0"]):
            macos.check_executable("app", p, "10.13")
        for arch, target in (("x86_64", "11.0"), ("arm64", "13.0")):
            with patch("macos.output", side_effect=[arch, f" platform 1\n minos {target}"]):
                with self.assertRaises(ValueError):
                    macos.check_executable("app", p, "10.13")


if __name__ == "__main__":
    unittest.main()
