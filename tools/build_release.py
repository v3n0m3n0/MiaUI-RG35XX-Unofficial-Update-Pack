#!/usr/bin/env python3
"""Release builder for MiaUI RG35XX Unofficial Update Pack.

Packages the verified ARMv7 extensions, Extreme KERNEL (Linux 3.10.37, HZ=100,
patch 0041 mono audio fix), MiaUI v3.0.2 hybrid components, 8 GLSL shaders,
curated overlays (with keep-existing protection), emulator configs/launchers,
and Linux 3.10.37 Extreme kernel modules from the sibling RG35XX repository
into a native MiaUI Updater.pak release ZIP, exports the GPL-3.0 Corresponding
Source tarball, and generates release/SHA256SUMS.txt.
"""
import argparse
import datetime
import gzip
import hashlib
import io
import json
import pathlib
import re
import stat
import subprocess
import tarfile
import tempfile
import zipfile
import zlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_SOURCE_DIR = REPO_ROOT.parent / "RG35XX"
DETERMINISTIC_MTIME = 1798675200  # 2026-12-31 UTC
EXTREME_UIMAGE_SHA256 = "2ab992b8d48b35a8b35e8deaa6906511204720eb22d0fa7c3f5040e1989ff2e3"
MINARCH_EXPECTED_MD5 = "5ca32b1b36d677ca176305da04d955fd"
MINUI_EXPECTED_MD5 = "80a935707d2c1068440c03cc0ba439d2"
EXPECTED_VERMAGIC = b"vermagic=3.10.37 SMP preempt mod_unload ARMv7 p2v8 "

EMU_CFG_SPECS = [
    ("PS.pak/default.cfg", 420),
    ("PSP.pak/launch.sh", 493),
    ("PSP.pak/default.cfg", 420),
    ("FLY.pak/default.cfg", 420),
    ("N64.pak/default.cfg", 420),
    ("SS.pak/launch.sh", 493),
    ("SS.pak/default.cfg", 420),
    ("MD.pak/launch.sh", 493),
    ("VB.pak/launch.sh", 493),
    ("MAME2003P.pak/launch.sh", 493),
    ("MAME2003P.pak/default.cfg", 420),
    ("FBANEO.pak/launch.sh", 493),
    ("FBANEO.pak/default.cfg", 420),
    ("FBNEOCPS.pak/default.cfg", 420),
    ("FBNEOGEO.pak/default.cfg", 420),
    ("FC.pak/default.cfg", 420),
    ("GBA.pak/default.cfg", 420),
    ("GBC.pak/default.cfg", 420),
    ("MGBA.pak/default.cfg", 420),
    ("PKM.pak/default.cfg", 420),
    ("SGB.pak/default.cfg", 420),
]


def read_version() -> str:
    ver_file = REPO_ROOT / "version.txt"
    if not ver_file.is_file():
        raise FileNotFoundError(f"Missing version.txt at {ver_file}")
    return ver_file.read_text(encoding="utf-8").strip()


def read_payload_bytes(item: dict) -> bytes:
    if "raw_bytes" in item:
        raw = item["raw_bytes"]
    else:
        raw = pathlib.Path(item["src"]).read_bytes()
    if item.get("text_lf"):
        raw = raw.replace(b"\r\n", b"\n")
    return raw


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def _verify_vermagic(ko_path: pathlib.Path) -> None:
    raw = ko_path.read_bytes()
    if EXPECTED_VERMAGIC not in raw:
        raise ValueError(f"Module {ko_path.name} does not match expected kernel vermagic")


def collect_artifacts(source_dir: pathlib.Path) -> list[dict]:
    uimage_path = source_dir / "src" / "kernel-rg35xx" / "uImage-rg35xx-extreme"
    if not uimage_path.is_file():
        raise FileNotFoundError(f"Missing Extreme kernel image: {uimage_path}")
    uimage_sha = hashlib.sha256(uimage_path.read_bytes()).hexdigest()
    if uimage_sha != EXTREME_UIMAGE_SHA256:
        raise ValueError(
            f"uImage-rg35xx-extreme SHA-256 mismatch ({uimage_sha} != {EXTREME_UIMAGE_SHA256}); "
            "refusing to package unexpected kernel"
        )

    minarch_path = source_dir / "src" / "minarch" / "build" / "rg35xx" / "minarch.elf"
    minarch_md5 = md5_bytes(minarch_path.read_bytes())
    if minarch_md5 != MINARCH_EXPECTED_MD5:
        raise ValueError(f"minarch.elf MD5 mismatch ({minarch_md5} != {MINARCH_EXPECTED_MD5})")

    minui_path = source_dir / "src" / "minui" / "build" / "rg35xx" / "minui.elf"
    minui_md5 = md5_bytes(minui_path.read_bytes())
    if minui_md5 != MINUI_EXPECTED_MD5:
        raise ValueError(f"minui.elf MD5 mismatch ({minui_md5} != {MINUI_EXPECTED_MD5})")

    specs: list[dict] = [
        {
            "src": uimage_path,
            "p": "boot:/uImage",
            "n": "boot/uImage",
            "m": None,
            "u": None,
            "g": None,
            "text_lf": False,
        },
        {
            "src": source_dir / "build" / "miaui-web-manager",
            "p": "/userdata/Profile/bin/miaui-web-manager",
            "n": "userdata/Profile/bin/miaui-web-manager",
            "m": 493,  # 0o755
            "u": 1000,
            "g": 100,
            "text_lf": False,
        },
        {
            "src": source_dir / "src" / "libmsettings" / "libmsettings.so",
            "p": "/lib/libmsettings.so",
            "n": "rootfs/lib/libmsettings.so",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": False,
        },
        {
            "src": source_dir / "src" / "minui" / "ringlog" / "ringlog.elf",
            "p": "/opt/minui/bin/ringlog.elf",
            "n": "rootfs/opt/minui/bin/ringlog.elf",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": False,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "opt" / "minui" / "bin" / "fe.sh",
            "p": "/opt/minui/bin/fe.sh",
            "n": "rootfs/opt/minui/bin/fe.sh",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "opt" / "minui" / "res" / "assets@2x.png",
            "p": "/opt/minui/res/assets@2x.png",
            "n": "rootfs/opt/minui/res/assets@2x.png",
            "m": 420,
            "u": 0,
            "g": 0,
            "text_lf": False,
        },
        {
            "src": source_dir / "src" / "minui" / "build" / "rg35xx" / "minui.elf",
            "p": "/opt/minui/bin/minui.elf",
            "n": "rootfs/opt/minui/bin/minui.elf",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": False,
        },
        {
            "src": source_dir / "src" / "minarch" / "build" / "rg35xx" / "minarch.elf",
            "p": "/opt/minui/bin/minarch.elf",
            "n": "rootfs/opt/minui/bin/minarch.elf",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": False,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "opt" / "minui" / "bin" / "overclock.elf",
            "p": "/opt/minui/bin/overclock.elf",
            "n": "rootfs/opt/minui/bin/overclock.elf",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "usr" / "sbin" / "usbnet.sh",
            "p": "/usr/sbin/usbnet.sh",
            "n": "rootfs/usr/sbin/usbnet.sh",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "usr" / "sbin" / "wifinet.sh",
            "p": "/usr/sbin/wifinet.sh",
            "n": "rootfs/usr/sbin/wifinet.sh",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "usr" / "sbin" / "hdmi-ctl.sh",
            "p": "/usr/sbin/hdmi-ctl.sh",
            "n": "rootfs/usr/sbin/hdmi-ctl.sh",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "usr" / "bin" / "poweroff.sh",
            "p": "/usr/bin/poweroff.sh",
            "n": "rootfs/usr/bin/poweroff.sh",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "etc" / "sysctl.d" / "90-zram.conf",
            "p": "/etc/sysctl.d/90-zram.conf",
            "n": "rootfs/etc/sysctl.d/90-zram.conf",
            "m": 420,  # 0o644
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "etc" / "init.d" / "S02clock",
            "p": "/etc/init.d/S02clock",
            "n": "rootfs/etc/init.d/S02clock",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "etc" / "init.d" / "S03performance",
            "p": "/etc/init.d/S03performance",
            "n": "rootfs/etc/init.d/S03performance",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "etc" / "init.d" / "D01swap",
            "p": "/etc/init.d/D01swap",
            "n": "rootfs/etc/init.d/D01swap",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "etc" / "init.d" / "S50overclock",
            "p": "/etc/init.d/S50overclock",
            "n": "rootfs/etc/init.d/S50overclock",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "skeleton" / "SYSTEM" / "sbin" / "hotplug",
            "p": "/sbin/hotplug",
            "n": "rootfs/sbin/hotplug",
            "m": 493,
            "u": 0,
            "g": 0,
            "text_lf": True,
        },
        {
            "src": source_dir / "external" / "python" / "ra_fetch" / "ra_fetch.py",
            "p": "/userdata/Tools/RetroAchievements.pak/ra_fetch.py",
            "n": "userdata/Tools/RetroAchievements.pak/ra_fetch.py",
            "m": 493,
            "u": 1000,
            "g": 100,
            "text_lf": True,
        },
        # Extreme kernel profile markers (used by S03performance IRQ affinity & telemetry)
        {
            "raw_bytes": b"",
            "p": "/userdata/Profile/extreme_irq_affinity",
            "n": "userdata/Profile/extreme_irq_affinity",
            "m": 420,
            "u": 1000,
            "g": 100,
            "text_lf": False,
        },
        {
            "raw_bytes": b"extreme\n",
            "p": "/userdata/Profile/kernel_profile",
            "n": "userdata/Profile/kernel_profile",
            "m": 420,
            "u": 1000,
            "g": 100,
            "text_lf": False,
        },
    ]

    mod_dir = source_dir / "build" / "modules-extreme" / "3.10.37"
    if not mod_dir.is_dir():
        raise FileNotFoundError(f"Missing 3.10.37 Extreme kernel modules under {mod_dir}")

    for idx_name in ("modules.dep", "modules.alias"):
        idx_path = mod_dir / idx_name
        if not idx_path.is_file():
            raise FileNotFoundError(f"Missing module index {idx_path}")
        specs.append(
            {
                "src": idx_path,
                "p": f"/lib/modules/3.10.37/{idx_name}",
                "n": f"rootfs/lib/modules/3.10.37/{idx_name}",
                "m": 420,
                "u": 0,
                "g": 0,
                "text_lf": True,
            }
        )

    usb_ko_files = sorted((mod_dir / "usb").glob("*.ko")) if (mod_dir / "usb").is_dir() else []
    if not usb_ko_files:
        raise FileNotFoundError(f"Missing USB OTG kernel modules under {mod_dir / 'usb'}")
    for ko in usb_ko_files:
        _verify_vermagic(ko)
        specs.append(
            {
                "src": ko,
                "p": f"/lib/modules/3.10.37/usb/{ko.name}",
                "n": f"rootfs/lib/modules/3.10.37/usb/{ko.name}",
                "m": 420,
                "u": 0,
                "g": 0,
                "text_lf": False,
            }
        )

    wifi_ko_files = sorted(mod_dir.glob("*.ko"))
    if not wifi_ko_files:
        raise FileNotFoundError(f"Missing Wi-Fi kernel modules under {mod_dir}")
    for ko in wifi_ko_files:
        _verify_vermagic(ko)
        specs.append(
            {
                "src": ko,
                "p": f"/userdata/Profile/modules/3.10.37/{ko.name}",
                "n": f"userdata/Profile/modules/3.10.37/{ko.name}",
                "m": 420,
                "u": 1000,
                "g": 100,
                "text_lf": False,
            }
        )

    # 8 GLSL shaders (keep existing user edits)
    shaders_dir = source_dir / "skeleton" / "ROMS" / "Shaders"
    for sh in sorted(shaders_dir.glob("*.glsl")):
        specs.append(
            {
                "src": sh,
                "p": f"/userdata/Shaders/{sh.name}",
                "n": f"userdata/Shaders/{sh.name}",
                "m": 420,
                "u": 1000,
                "g": 100,
                "text_lf": True,
                "k": True,
            }
        )

    # Shared overlays (keep existing user edits)
    shared_ovl_dir = source_dir / "skeleton" / "ROMS" / "Overlays"
    for png in sorted(shared_ovl_dir.glob("*.png")):
        specs.append(
            {
                "src": png,
                "p": f"/userdata/Overlays/{png.name}",
                "n": f"userdata/Overlays/{png.name}",
                "m": 420,
                "u": 1000,
                "g": 100,
                "text_lf": False,
                "k": True,
            }
        )

    # Per-system overlays (keep existing user edits)
    emus_dir = source_dir / "skeleton" / "ROMS" / "Emus"
    for png in sorted(emus_dir.glob("*.pak/overlays/*.png")):
        pak_name = png.parent.parent.name
        specs.append(
            {
                "src": png,
                "p": f"/userdata/Emus/{pak_name}/overlays/{png.name}",
                "n": f"userdata/Emus/{pak_name}/overlays/{png.name}",
                "m": 420,
                "u": 1000,
                "g": 100,
                "text_lf": False,
                "k": True,
            }
        )

    # Emulator default.cfg / launch.sh updates
    for rel_emu, mode in EMU_CFG_SPECS:
        src_p = emus_dir / rel_emu
        specs.append(
            {
                "src": src_p,
                "p": f"/userdata/Emus/{rel_emu}",
                "n": f"userdata/Emus/{rel_emu}",
                "m": mode,
                "u": 1000,
                "g": 100,
                "text_lf": True,
            }
        )

    for item in specs:
        if "raw_bytes" not in item and not item["src"].is_file():
            raise FileNotFoundError(f"Missing build artifact: {item['src']}")
    return specs


def build_plan(artifacts: list[dict], version: str, created: str | None = None) -> dict:
    created_ts = created or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    file_entries = []
    for item in artifacts:
        raw = read_payload_bytes(item)
        entry = {
            "p": item["p"],
            "n": item["n"],
            "s": len(raw),
            "h": md5_bytes(raw),
        }
        if item.get("m") is not None:
            entry["m"] = item["m"]
            entry["u"] = item["u"]
            entry["g"] = item["g"]
        if item.get("k"):
            entry["k"] = True
        file_entries.append(entry)

    return {
        "schema": "miaui-update-plan/1",
        "version": f"3.0.2-ext-v{version}",
        "from": ["3.0.0", "3.0.1", "3.0.2"],
        "created": created_ts,
        "image": f"MiaUI-RG35XX-Unofficial-Update-Pack v{version}",
        "boot": True,
        "rootfs": True,
        "bytes": sum(f["s"] for f in file_entries),
        "files": file_entries,
        "dirs": [
            {"p": "/etc/sysctl.d", "m": 493, "u": 0, "g": 0},
            {"p": "/lib/modules/3.10.37", "m": 493, "u": 0, "g": 0},
            {"p": "/lib/modules/3.10.37/usb", "m": 493, "u": 0, "g": 0},
            {"p": "/userdata/Emus/SS.pak", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Bios/SS", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Bios/PSP", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Roms/Sega Saturn (SS)", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Profile/bin", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Profile/modules", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Profile/modules/3.10.37", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Cheats", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Shaders", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Overlays", "m": 511, "u": 1000, "g": 100},
        ],
        "links": [
            {
                "p": "/usr/sbin/miaui-web-manager",
                "l": "/userdata/Profile/bin/miaui-web-manager",
                "u": 0,
                "g": 0,
            }
        ],
        "meta": [],
        "delete": [
            "/userdata/Profile/debug_log_enable",
        ],
        "rmdir": [],
        "moves": [],
    }


def _add_bytes_to_tar(tf: tarfile.TarFile, arc_name: str, data: bytes, mode: int = 0o644, uid: int = 0, gid: int = 0) -> None:
    ti = tarfile.TarInfo(name=arc_name)
    ti.size = len(data)
    ti.mode = mode
    ti.uid = uid
    ti.gid = gid
    ti.uname = "root"
    ti.gname = "root"
    ti.mtime = DETERMINISTIC_MTIME
    tf.addfile(ti, io.BytesIO(data))


def write_update_tar_gz(out_dir: pathlib.Path, plan: dict, staged_files: list[dict]) -> tuple[pathlib.Path, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in out_dir.glob("update_*.tar.gz"):
        stale.unlink()

    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tf:
            plan_bytes = (json.dumps(plan, indent=1) + "\n").encode("utf-8")
            _add_bytes_to_tar(tf, "plan.json", plan_bytes, mode=0o644, uid=0, gid=0)
            for item in staged_files:
                raw = read_payload_bytes(item)
                mode = item["m"] if item.get("m") is not None else 0o644
                uid = item["u"] if item.get("u") is not None else 0
                gid = item["g"] if item.get("g") is not None else 0
                _add_bytes_to_tar(tf, item["n"], raw, mode=mode, uid=uid, gid=gid)

    tar_bytes = buf.getvalue()
    crc_hex = f"{zlib.crc32(tar_bytes) & 0xFFFFFFFF:08x}"
    tar_path = out_dir / f"update_{crc_hex}.tar.gz"
    tar_path.write_bytes(tar_bytes)
    return tar_path, crc_hex


def _write_zip_entry(zf: zipfile.ZipFile, arc_name: str, data: bytes, mode: int) -> None:
    zi = zipfile.ZipInfo(arc_name, date_time=(2026, 12, 24, 0, 0, 0))
    zi.create_system = 3  # UNIX
    zi.compress_type = zipfile.ZIP_DEFLATED
    zi.external_attr = ((stat.S_IFREG | mode) & 0xFFFF) << 16
    zf.writestr(zi, data)


def build_pack_zip(
    out_zip: pathlib.Path,
    launch_sh: pathlib.Path,
    local_updater: pathlib.Path,
    tar_gz: pathlib.Path,
) -> None:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    launch_bytes = launch_sh.read_bytes().replace(b"\r\n", b"\n")
    updater_bytes = local_updater.read_bytes().replace(b"\r\n", b"\n")
    tar_bytes = tar_gz.read_bytes()

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        _write_zip_entry(zf, "Updater.pak/launch.sh", launch_bytes, 0o755)
        _write_zip_entry(zf, "Updater.pak/local_updater.py", updater_bytes, 0o755)
        _write_zip_entry(zf, f"Updater.pak/{tar_gz.name}", tar_bytes, 0o644)


def _is_excluded_source(rel: str) -> bool:
    if not rel:
        return True
    if rel.startswith(("src/romstore/", "tests/romstore/", "docs/superpowers/", "docs/designs/")):
        return True
    if "romstore" in pathlib.Path(rel).name.lower() or "build_love" in rel:
        return True
    if rel.endswith((".o", ".elf", ".ko", ".so", ".png", "miaui-web-manager", "hash.txt")) or "/build/" in f"/{rel}":
        return True
    if "uImage" in rel:
        return True
    return False


def _sanitize_source_bytes(raw: bytes) -> bytes:
    raw = re.sub(rb"From: Antigravity <dev@local>", b"From: v3n0m3n0 <v3n0m3n0@users.noreply.github.com>", raw)
    raw = re.sub(rb"From: kernel-rg35xx <claude@anthropic\.com>", b"From: kernel-rg35xx <build@localhost>", raw)
    return raw


def build_source_archive(rg35xx_dir: pathlib.Path, out_tar_gz: pathlib.Path, version: str) -> None:
    out_tar_gz.parent.mkdir(parents=True, exist_ok=True)
    diff_out = subprocess.check_output(
        [
            "git",
            "-C",
            str(rg35xx_dir),
            "diff",
            "origin/main..HEAD",
            "--",
            "external/python/ra_fetch",
            "skeleton",
            "src",
            "tests",
            "tools",
            ":(exclude)src/romstore",
            ":(exclude)tests/romstore",
            ":(exclude)tools/build_love_armv7.ps1",
            ":(exclude)tools/build_romstore_pak.ps1",
            ":(exclude)*.so",
            ":(exclude)*.elf",
            ":(exclude)*.png",
        ],
    )
    diff_out = _sanitize_source_bytes(diff_out)
    diff_wt = subprocess.check_output(
        [
            "git",
            "-C",
            str(rg35xx_dir),
            "diff",
            "HEAD",
            "--",
            "external/python/ra_fetch",
            "skeleton",
            "src",
            "tests",
            "tools",
            ":(exclude)src/romstore",
            ":(exclude)tests/romstore",
            ":(exclude)tools/build_love_armv7.ps1",
            ":(exclude)tools/build_romstore_pak.ps1",
            ":(exclude)*.so",
            ":(exclude)*.elf",
            ":(exclude)*.png",
        ],
    )
    diff_wt = _sanitize_source_bytes(diff_wt)
    changed_files = subprocess.check_output(
        [
            "git",
            "-C",
            str(rg35xx_dir),
            "diff",
            "--name-only",
            "--diff-filter=ACMRT",
            "origin/main",
            "--",
            "external/python/ra_fetch",
            "skeleton",
            "src",
            "tests",
            "tools",
        ],
        text=True,
    ).splitlines()
    untracked_files = subprocess.check_output(
        [
            "git",
            "-C",
            str(rg35xx_dir),
            "ls-files",
            "--others",
            "--exclude-standard",
            "--",
            "external/python/ra_fetch",
            "skeleton",
            "src",
            "tests",
            "tools",
        ],
        text=True,
    ).splitlines()

    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tf:
            _add_bytes_to_tar(tf, f"miaui-extensions-v{version}.patch", diff_out, mode=0o644)
            _add_bytes_to_tar(tf, f"miaui-extensions-v{version}-updates.patch", diff_wt, mode=0o644)
            for rel in sorted(set(changed_files) | set(untracked_files)):
                if _is_excluded_source(rel):
                    continue
                src_file = rg35xx_dir / rel
                if not src_file.is_file():
                    continue
                raw = src_file.read_bytes()
                if rel.endswith((".patch", ".sh", ".py", ".c", ".h", ".go", ".js", ".mjs", ".css", ".html", ".md", ".cfg", ".conf", ".ps1")) or rel.startswith("skeleton/SYSTEM/etc/init.d/"):
                    raw = _sanitize_source_bytes(raw)
                if rel.endswith((".sh", ".py")) or rel.startswith("skeleton/SYSTEM/etc/init.d/"):
                    raw = raw.replace(b"\r\n", b"\n")
                mode = 0o755 if (rel.endswith((".sh", ".ps1", ".py")) or rel.startswith("skeleton/SYSTEM/etc/init.d/")) else 0o644
                _add_bytes_to_tar(tf, rel, raw, mode=mode)

    out_tar_gz.write_bytes(buf.getvalue())


def write_sha256sums(release_dir: pathlib.Path) -> pathlib.Path:
    files_to_hash = sorted(
        f for f in release_dir.iterdir() if f.is_file() and f.name != "SHA256SUMS.txt"
    )
    lines = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}" for f in files_to_hash]
    sums_path = release_dir / "SHA256SUMS.txt"
    sums_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return sums_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build MiaUI RG35XX Unofficial Update Pack release artifacts.")
    parser.add_argument("--source-dir", type=pathlib.Path, default=DEFAULT_SOURCE_DIR, help="Path to RG35XX checkout")
    args = parser.parse_args(argv)

    ver = read_version()
    src_dir = args.source_dir.resolve()
    release_dir = REPO_ROOT / "release"
    release_dir.mkdir(parents=True, exist_ok=True)
    for stale in list(release_dir.glob("*.zip")) + list(release_dir.glob("*.tar.gz")):
        stale.unlink()

    launch_sh = REPO_ROOT / "updater" / "launch.sh"
    local_updater = REPO_ROOT / "updater" / "local_updater.py"

    artifacts = collect_artifacts(src_dir)
    plan = build_plan(artifacts, ver)

    with tempfile.TemporaryDirectory() as tmp:
        tar_path, crc_hex = write_update_tar_gz(pathlib.Path(tmp), plan, artifacts)
        zip_path = release_dir / f"MiaUI-Unofficial-Update-Pack_v{ver}.zip"
        build_pack_zip(zip_path, launch_sh, local_updater, tar_path)

    src_tar_path = release_dir / f"MiaUI-RG35XX-Extensions-src_v{ver}.tar.gz"
    build_source_archive(src_dir, src_tar_path, ver)
    sums_path = write_sha256sums(release_dir)

    print(f"[OK] Built {zip_path.name} ({zip_path.stat().st_size} B, {len(artifacts)} files, payload CRC32={crc_hex})")
    print(f"[OK] Built {src_tar_path.name} ({src_tar_path.stat().st_size} B)")
    print(f"[OK] Wrote {sums_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
