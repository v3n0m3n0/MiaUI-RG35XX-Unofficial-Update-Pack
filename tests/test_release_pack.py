#!/usr/bin/env python3
"""Verification tests for MiaUI RG35XX Unofficial Update Pack."""
import contextlib
import hashlib
import importlib.util
import io
import json
import pathlib
import re
import struct
import subprocess
import sys
import tarfile
import types
import unittest
import zipfile
import zlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

EXTREME_UIMAGE_SHA256 = "2ab992b8d48b35a8b35e8deaa6906511204720eb22d0fa7c3f5040e1989ff2e3"
MINARCH_EXPECTED_MD5 = "5ca32b1b36d677ca176305da04d955fd"
MINUI_EXPECTED_MD5 = "80a935707d2c1068440c03cc0ba439d2"
EXPECTED_VERMAGIC = b"vermagic=3.10.37 SMP preempt mod_unload ARMv7 p2v8 "

# Constructed dynamically so this test file itself holds no literal personal strings.
SENSITIVE_PATTERNS = [
    b"Users" + b"/KB",
    b"Users" + b"\\KB",
    b"C:/" + b"Users",
    b"C:\\" + b"Users",
    b"kb@" + b"local",
    b"KB/" + b"Desktop",
    b"KB\\" + b"Desktop",
    b"Kam" + b"il",
    b"Bro" + b"kowski",
    b"ghp" + b"_",
    b"github_pat" + b"_",
]


def _version() -> str:
    return (REPO_ROOT / "version.txt").read_text(encoding="utf-8").strip()


class TestReleasePack(unittest.TestCase):
    def test_builder_module_exports_contract(self):
        import tools.build_release as br

        for name in (
            "collect_artifacts",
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

        with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:gz") as tf:
            members = tf.getmembers()
            self.assertGreaterEqual(len(members), 30)
            self.assertEqual(members[0].name, "plan.json")
            plan = json.loads(tf.extractfile(members[0]).read().decode("utf-8"))

            self.assertEqual(plan["schema"], "miaui-update-plan/1")
            self.assertEqual(plan["from"], ["3.0.0", "3.0.1", "3.0.2"])
            self.assertTrue(plan["boot"])
            self.assertTrue(plan["rootfs"])
            self.assertEqual(plan["meta"], [])
            self.assertEqual(plan["delete"], ["/userdata/Profile/debug_log_enable"])
            self.assertEqual(plan["rmdir"], [])
            self.assertEqual(plan["moves"], [])
            self.assertEqual(plan["bytes"], sum(f["s"] for f in plan["files"]))

            by_arc = {m.name: tf.extractfile(m).read() for m in members[1:]}
            plan_files = {f["n"]: f for f in plan["files"]}
            self.assertEqual(set(by_arc.keys()), set(plan_files.keys()))

            expected_arcs = {
                "boot/uImage",
                "userdata/Profile/bin/miaui-web-manager",
                "userdata/Profile/extreme_irq_affinity",
                "userdata/Profile/kernel_profile",
                "rootfs/lib/libmsettings.so",
                "rootfs/opt/minui/bin/ringlog.elf",
                "rootfs/opt/minui/bin/fe.sh",
                "rootfs/opt/minui/res/assets@2x.png",
                "rootfs/opt/minui/bin/minui.elf",
                "rootfs/opt/minui/bin/minarch.elf",
                "rootfs/opt/minui/bin/overclock.elf",
                "rootfs/usr/sbin/usbnet.sh",
                "rootfs/usr/sbin/wifinet.sh",
                "rootfs/usr/sbin/hdmi-ctl.sh",
                "rootfs/usr/bin/poweroff.sh",
                "rootfs/etc/sysctl.d/90-zram.conf",
                "rootfs/etc/init.d/S02clock",
                "rootfs/etc/init.d/S03performance",
                "rootfs/etc/init.d/D01swap",
                "rootfs/etc/init.d/S50overclock",
                "rootfs/sbin/hotplug",
                "rootfs/lib/modules/3.10.37/modules.dep",
                "rootfs/lib/modules/3.10.37/modules.alias",
                "rootfs/lib/modules/3.10.37/usb/xpad.ko",
                "userdata/Profile/modules/3.10.37/cfg80211.ko",
                "userdata/Profile/modules/3.10.37/mac80211.ko",
                "userdata/Profile/modules/3.10.37/rfkill.ko",
                "userdata/Profile/modules/3.10.37/wlan_8188etv.ko",
                "userdata/Profile/modules/3.10.37/wlan_8723bu.ko",
                "userdata/Shaders/Dot_Matrix.glsl",
                "userdata/Tools/RetroAchievements.pak/ra_fetch.py",
            }
            self.assertTrue(expected_arcs.issubset(by_arc.keys()))
            self.assertEqual(hashlib.sha256(by_arc["boot/uImage"]).hexdigest(), EXTREME_UIMAGE_SHA256)
            self.assertEqual(hashlib.md5(by_arc["rootfs/opt/minui/bin/minarch.elf"]).hexdigest(), MINARCH_EXPECTED_MD5)
            self.assertEqual(hashlib.md5(by_arc["rootfs/opt/minui/bin/minui.elf"]).hexdigest(), MINUI_EXPECTED_MD5)
            self.assertEqual(by_arc["userdata/Profile/kernel_profile"], b"extreme\n")
            self.assertTrue(plan_files["userdata/Shaders/Dot_Matrix.glsl"].get("k"))
            shaders = [p for p in plan_files if p.startswith("userdata/Shaders/") and p.endswith(".glsl")]
            self.assertEqual(len(shaders), 10)
            self.assertTrue(all(plan_files[p].get("k") is True for p in shaders))
            cores = [p for p in plan_files if p.endswith("_libretro.so")]
            self.assertEqual(cores, [], f"Selective Update Pack must remain core-free, got {cores}")
            self.assertIn("userdata/Emus/SS.pak/launch.sh", plan_files)
            self.assertIn("userdata/Emus/SS.pak/default.cfg", plan_files)
            self.assertIn("userdata/Emus/N64.pak/default.cfg", plan_files)

            for arc_name, raw in by_arc.items():
                meta = plan_files[arc_name]
                self.assertEqual(len(raw), meta["s"])
                self.assertEqual(hashlib.md5(raw).hexdigest(), meta["h"])
                if arc_name.endswith((".sh", ".conf", "hotplug", "S03performance", "D01swap", "S50overclock", "overclock.elf", "modules.dep", "modules.alias")):
                    self.assertNotIn(b"\r", raw, f"CR found inside archived {arc_name}")
                if arc_name.endswith(".ko"):
                    self.assertIn(EXPECTED_VERMAGIC, raw, f"Bad vermagic in {arc_name}")

            self.assertIn(
                {"p": "/usr/sbin/miaui-web-manager", "l": "/userdata/Profile/bin/miaui-web-manager", "u": 0, "g": 0},
                plan["links"],
            )
            for d in (
                "/etc/sysctl.d",
                "/lib/modules/3.10.37",
                "/lib/modules/3.10.37/usb",
                "/userdata/Profile/bin",
                "/userdata/Profile/modules",
                "/userdata/Profile/modules/3.10.37",
                "/userdata/Cheats",
            ):
                self.assertIn(d, {x["p"] for x in plan["dirs"]})

    def test_zip_permissions_and_lf(self):
        ver = _version()
        zip_path = REPO_ROOT / "release" / f"MiaUI-Unofficial-Update-Pack_v{ver}.zip"
        with zipfile.ZipFile(zip_path, "r") as zf:
            zi = zf.getinfo("Updater.pak/launch.sh")
            self.assertEqual((zi.external_attr >> 16) & 0o755, 0o755)
            self.assertNotIn(b"\r", zf.read("Updater.pak/launch.sh"))

    def test_plan_series_compatibility(self):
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
        for req in (
            "skeleton/SYSTEM/usr/sbin/usbnet.sh",
            "skeleton/SYSTEM/usr/sbin/wifinet.sh",
            "skeleton/SYSTEM/sbin/hotplug",
            "skeleton/SYSTEM/etc/init.d/S02clock",
            "skeleton/SYSTEM/etc/init.d/S03performance",
            "skeleton/SYSTEM/etc/init.d/D01swap",
            "src/kernel-rg35xx/patches/0034-zram-fix-disksize-comp_algorithm-TOCTOU-race.patch",
            "src/kernel-rg35xx/patches/0035-input-xpad-add-Xbox-One-protocol-and-modern-XInput-v.patch",
            "src/kernel-rg35xx/patches/0038-arm-owl-optional-cortex-a9-tune-and-GPU-NANDPLL-OC.patch",
            "src/kernel-rg35xx/patches/0039-owlfb-hdmi-mirror-null-guards-and-clean-disable.patch",
            "src/kernel-rg35xx/patches/0040-atc260x-gauge-silence-discharge-resistor-err-on-extr.patch",
            "src/kernel-rg35xx/patches/0041-sound-owl-fix-mono-playback-double-speed.patch",
            "src/kernel-rg35xx/patches/0042-usb-dwc3-fix-dangling-xhci-and-plugstate-guards.patch",
            "src/common/zram_ctl.h",
            "src/common/gpu_ctl.h",
            "src/common/hdmi_ctl.h",
            "src/common/debug_hud_parse.h",
            "src/webmanager/internal/api/wifi.go",
            "src/minui/gameinfo.c",
            "src/minui/wifi_ui.c",
            "src/common/sys_monitor.h",
            "src/minarch/cheats.c",
            "tests/c/test_zram_ctl.c",
            "tests/c/test_debug_hud_extreme.c",
            "tests/c/test_v302_features.c",
        ):
            self.assertIn(req, names)
        for name in names:
            self.assertFalse(name.startswith(".git"), f"Unexpected .git entry: {name}")
            self.assertFalse(name.startswith(("src/romstore/", "tests/romstore/")), f"Excluded RomStore entry: {name}")
            self.assertNotIn("/build/", f"/{name}", f"Unexpected build entry: {name}")
            self.assertFalse(name.endswith((".o", ".elf", ".ko", ".so", ".png", "miaui-web-manager")), f"Unexpected binary in src tarball: {name}")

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
        git_log_raw = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "log", "--all", "--format=%an <%ae>%n%cn <%ce>", "-p"],
        )
        git_meta = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "log", "--all", "--format=%an <%ae> | %cn <%ce>"],
        )
        for pat in SENSITIVE_PATTERNS:
            self.assertNotIn(pat, git_meta, f"Sensitive pattern {pat!r} in git commit authors")
            self.assertNotIn(b"Kam" + b"il", git_log_raw, "Personal name leaked in git history!")

        for folder in ("updater", "tools", "docs"):
            for p in (REPO_ROOT / folder).rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts:
                    raw = p.read_bytes()
                    for pat in SENSITIVE_PATTERNS:
                        self.assertNotIn(pat, raw, f"Sensitive pattern {pat!r} in {p}")

        for p in REPO_ROOT.glob("*"):
            if p.is_file():
                raw = p.read_bytes()
                for pat in SENSITIVE_PATTERNS:
                    self.assertNotIn(pat, raw, f"Sensitive pattern {pat!r} in {p}")

        ver = _version()
        zip_path = REPO_ROOT / "release" / f"MiaUI-Unofficial-Update-Pack_v{ver}.zip"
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
        readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("````carousel", readme_text)
        expected = (
            "webui-files.png",
            "webui-bios.png",
            "webui-scraper.png",
            "webui-cheats.png",
            "webui-wifi.png",
        )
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
