#!/usr/bin/env python3
"""Verification tests for MiaUI RG35XX Unofficial Update Pack."""
import hashlib
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import tarfile
import unittest
import zipfile
import zlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

SENSITIVE_PATTERNS = [
    b"Users/KB",
    b"Users\\KB",
    b"C:/Users",
    b"C:\\Users",
    b"kb@local",
    b"KB/Desktop",
    b"KB\\Desktop",
    b"ghp_",
    b"github_pat_",
]


def _version() -> str:
    return (REPO_ROOT / "version.txt").read_text(encoding="utf-8").strip()


class TestReleasePack(unittest.TestCase):
    def test_builder_module_exports_contract(self):
        import tools.build_release as br

        for name in (
            "build_plan",
            "write_update_tar_gz",
            "build_pack_zip",
            "build_source_archive",
            "write_sha256sums",
            "main",
        ):
            self.assertTrue(hasattr(br, name), f"Missing export: {name}")

    def test_tar_order_and_crc32(self):
        ver = _version()
        zip_path = REPO_ROOT / "release" / f"MiaUI-Unofficial-Update-Pack_v{ver}.zip"
        self.assertTrue(zip_path.is_file(), f"Missing release zip: {zip_path}")

        with zipfile.ZipFile(zip_path, "r") as zf:
            names = set(zf.namelist())
            self.assertIn("Updater.pak/launch.sh", names)
            self.assertIn("Updater.pak/local_updater.py", names)
            tar_names = [n for n in names if re.fullmatch(r"Updater\.pak/update_[0-9a-f]{8}\.tar\.gz", n)]
            self.assertEqual(len(tar_names), 1, f"Expected single update tarball, found {tar_names}")
            tar_name = tar_names[0]
            tar_bytes = zf.read(tar_name)

        expected_crc = re.search(r"update_([0-9a-f]{8})\.tar\.gz$", tar_name).group(1)
        actual_crc = f"{zlib.crc32(tar_bytes) & 0xFFFFFFFF:08x}"
        self.assertEqual(actual_crc, expected_crc)

        import io
        with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:gz") as tf:
            members = tf.getmembers()
            self.assertGreaterEqual(len(members), 4)
            self.assertEqual(members[0].name, "plan.json")
            plan = json.loads(tf.extractfile(members[0]).read().decode("utf-8"))

            self.assertEqual(plan["schema"], "miaui-update-plan/1")
            self.assertEqual(plan["from"], ["3.0.0"])
            self.assertFalse(plan["boot"])
            self.assertTrue(plan["rootfs"])
            self.assertEqual(plan["meta"], [])
            self.assertEqual(plan["delete"], [])
            self.assertEqual(plan["rmdir"], [])
            self.assertEqual(plan["moves"], [])
            self.assertEqual(plan["bytes"], sum(f["s"] for f in plan["files"]))

            by_arc = {m.name: tf.extractfile(m).read() for m in members[1:]}
            plan_files = {f["n"]: f for f in plan["files"]}
            self.assertEqual(set(by_arc.keys()), set(plan_files.keys()))
            for arc_name, raw in by_arc.items():
                meta = plan_files[arc_name]
                self.assertEqual(len(raw), meta["s"])
                self.assertEqual(hashlib.md5(raw).hexdigest(), meta["h"])

            self.assertIn(
                {"p": "/usr/sbin/miaui-web-manager", "l": "/userdata/Profile/bin/miaui-web-manager", "u": 0, "g": 0},
                plan["links"],
            )
            self.assertIn({"p": "/userdata/Cheats", "m": 511, "u": 1000, "g": 100}, plan["dirs"])

    def test_zip_permissions_and_lf(self):
        ver = _version()
        zip_path = REPO_ROOT / "release" / f"MiaUI-Unofficial-Update-Pack_v{ver}.zip"
        with zipfile.ZipFile(zip_path, "r") as zf:
            zi = zf.getinfo("Updater.pak/launch.sh")
            self.assertEqual((zi.external_attr >> 16) & 0o755, 0o755)
            self.assertNotIn(b"\r", zf.read("Updater.pak/launch.sh"))

    def test_plan_series_compatibility(self):
        import types

        had_fcntl = "fcntl" in sys.modules
        prev_fcntl = sys.modules.get("fcntl")
        if not had_fcntl:
            sys.modules["fcntl"] = types.ModuleType("fcntl")
        try:
            spec = importlib.util.spec_from_file_location("local_updater", REPO_ROOT / "updater" / "local_updater.py")
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            self.assertEqual(mod.series(["3.0.0"]), "3.x.x")
        finally:
            if not had_fcntl:
                sys.modules.pop("fcntl", None)
            elif prev_fcntl is not None:
                sys.modules["fcntl"] = prev_fcntl

    def test_source_archive_contents(self):
        ver = _version()
        src_tar = REPO_ROOT / "release" / f"MiaUI-RG35XX-Extensions-src_v{ver}.tar.gz"
        self.assertTrue(src_tar.is_file(), f"Missing source archive: {src_tar}")
        with tarfile.open(src_tar, "r:gz") as tf:
            names = tf.getnames()
        self.assertIn(f"miaui-extensions-v{ver}.patch", names)
        self.assertIn("src/webmanager/go.mod", names)
        self.assertIn("src/minui/gameinfo.c", names)
        self.assertIn("src/minarch/cheats.c", names)
        self.assertIn("tests/c/test_cheats.c", names)
        for name in names:
            self.assertFalse(name.startswith(".git"), f"Unexpected .git entry: {name}")
            self.assertNotIn("/build/", f"/{name}", f"Unexpected build entry: {name}")
            self.assertFalse(name.endswith((".o", ".elf", "miaui-web-manager")), f"Unexpected binary in src tarball: {name}")

    def test_sha256sums_manifest(self):
        rel_dir = REPO_ROOT / "release"
        sums_path = rel_dir / "SHA256SUMS.txt"
        self.assertTrue(sums_path.is_file())
        parsed = {}
        for line in sums_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, fname = line.split("  ", 1)
            parsed[fname] = digest
        actual_files = {p.name for p in rel_dir.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt"}
        self.assertEqual(set(parsed.keys()), actual_files)
        for fname, digest in parsed.items():
            actual = hashlib.sha256((rel_dir / fname).read_bytes()).hexdigest()
            self.assertEqual(actual, digest, f"Checksum mismatch for {fname}")

    def test_no_sensitive_data_in_release_and_binaries(self):
        git_authors = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "log", "--format=%an <%ae>"], text=True
        ).encode("utf-8")
        for pat in SENSITIVE_PATTERNS:
            self.assertNotIn(pat, git_authors, f"Sensitive pattern {pat!r} in git log")

        for folder in ("updater", "tools"):
            for p in (REPO_ROOT / folder).rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts:
                    raw = p.read_bytes()
                    for pat in SENSITIVE_PATTERNS:
                        self.assertNotIn(pat, raw, f"Sensitive pattern {pat!r} in {p}")

        ver = _version()
        zip_path = REPO_ROOT / "release" / f"MiaUI-Unofficial-Update-Pack_v{ver}.zip"
        import io
        with zipfile.ZipFile(zip_path, "r") as zf:
            for zn in zf.namelist():
                raw = zf.read(zn)
                if zn.endswith(".tar.gz"):
                    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tf:
                        for m in tf.getmembers():
                            if m.isfile():
                                mraw = tf.extractfile(m).read()
                                for pat in SENSITIVE_PATTERNS:
                                    self.assertNotIn(pat, mraw, f"Sensitive pattern {pat!r} in {zn}:{m.name}")
                else:
                    for pat in SENSITIVE_PATTERNS:
                        self.assertNotIn(pat, raw, f"Sensitive pattern {pat!r} in {zn}")

        src_tar = REPO_ROOT / "release" / f"MiaUI-RG35XX-Extensions-src_v{ver}.tar.gz"
        with tarfile.open(src_tar, "r:gz") as tf:
            for m in tf.getmembers():
                if m.isfile():
                    mraw = tf.extractfile(m).read()
                    for pat in SENSITIVE_PATTERNS:
                        self.assertNotIn(pat, mraw, f"Sensitive pattern {pat!r} in src tarball {m.name}")

    def test_publish_dry_run_and_redaction(self):
        import contextlib
        import io
        import tools.publish_release as pr

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            info = pr.publish_release(dry_run=True)
        out = buf.getvalue()
        ver = _version()
        self.assertEqual(info["owner"], "v3n0m3n0")
        self.assertEqual(info["repo"], "MiaUI-RG35XX-Unofficial-Update-Pack")
        self.assertEqual(info["tag"], f"v{ver}")
        self.assertEqual(
            set(info["assets"]),
            {
                f"MiaUI-Unofficial-Update-Pack_v{ver}.zip",
                f"MiaUI-RG35XX-Extensions-src_v{ver}.tar.gz",
                "README.md",
                "SHA256SUMS.txt",
            },
        )
        redacted = pr.redact_token("Authorization: Bearer ghp_SecretToken123!", "ghp_SecretToken123!")
        self.assertNotIn("ghp_SecretToken123!", redacted)
        self.assertNotIn("ghp_SecretToken123!", out)

    def test_docs_images_clean_and_linked(self):
        import struct

        readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("````carousel", readme_text)
        expected = ("webui-files.png", "webui-bios.png", "webui-scraper.png", "webui-cheats.png")
        for fname in expected:
            img_path = REPO_ROOT / "docs" / "images" / fname
            self.assertTrue(img_path.is_file(), f"Missing screenshot: {img_path}")
            self.assertIn(f"docs/images/{fname}", readme_text)
            raw = img_path.read_bytes()
            self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
            pos = 8
            while pos < len(raw):
                ln, typ = struct.unpack(">I4s", raw[pos:pos + 8])
                chunk_name = typ.decode("ascii", "replace")
                self.assertIn(
                    chunk_name,
                    {"IHDR", "PLTE", "IDAT", "IEND", "tRNS", "sRGB", "gAMA"},
                    f"Unexpected PNG chunk {chunk_name} in {fname}",
                )
                pos += 12 + ln


if __name__ == "__main__":
    unittest.main()
