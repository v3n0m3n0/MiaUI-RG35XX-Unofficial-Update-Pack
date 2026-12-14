#!/usr/bin/env python3
"""Release builder for MiaUI RG35XX Unofficial Update Pack.

Packages the verified stable ARMv7 extensions, production HZ=100 kernel
(boot:/uImage), ZRAM/hotplug/overclock system scripts, and Linux 3.10.37
kernel modules from the sibling RG35XX repository into a native MiaUI v3.0.0
Updater.pak release ZIP, exports the GPL-3.0 Corresponding Source tarball,
and generates release/SHA256SUMS.txt.
"""
import argparse
import datetime
import gzip
import hashlib
import io
import json
import pathlib
import stat
import subprocess
import tarfile
import tempfile
import zipfile
import zlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_SOURCE_DIR = REPO_ROOT.parent / "RG35XX"
DETERMINISTIC_MTIME = 1765718400  # 2025-12-14 UTC
PROD_UIMAGE_SHA256 = "c4092e7fc378a95b956e1686ff32a39f2b2d5297eb4e93259a15d0c71a9c079d"
EXPECTED_VERMAGIC = b"vermagic=3.10.37 SMP preempt mod_unload ARMv7 p2v8 "


def read_version() -> str:
    ver_file = REPO_ROOT / "version.txt"
    if not ver_file.is_file():
        raise FileNotFoundError(f"Missing version.txt at {ver_file}")
    return ver_file.read_text(encoding="utf-8").strip()


def read_payload_bytes(item: dict) -> bytes:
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
    uimage_path = source_dir / "src" / "kernel-rg35xx" / "uImage-rg35xx"
    if not uimage_path.is_file():
        raise FileNotFoundError(f"Missing production kernel image: {uimage_path}")
    uimage_sha = hashlib.sha256(uimage_path.read_bytes()).hexdigest()
    if uimage_sha != PROD_UIMAGE_SHA256:
        raise ValueError(
            f"uImage-rg35xx SHA-256 mismatch ({uimage_sha} != {PROD_UIMAGE_SHA256}); "
            "refusing to package non-production kernel"
        )

    specs = [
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
            "src": source_dir / "skeleton" / "SYSTEM" / "etc" / "sysctl.d" / "90-zram.conf",
            "p": "/etc/sysctl.d/90-zram.conf",
            "n": "rootfs/etc/sysctl.d/90-zram.conf",
            "m": 420,  # 0o644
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
    ]

    mod_dir = source_dir / "build" / "modules" / "3.10.37"
    if not mod_dir.is_dir():
        raise FileNotFoundError(f"Missing 3.10.37 kernel modules under {mod_dir}")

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

    for item in specs:
        if not item["src"].is_file():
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
        file_entries.append(entry)

    return {
        "schema": "miaui-update-plan/1",
        "version": f"3.0.0-ext-v{version}",
        "from": ["3.0.0"],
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
            {"p": "/userdata/Profile/bin", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Profile/modules", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Profile/modules/3.10.37", "m": 511, "u": 1000, "g": 100},
            {"p": "/userdata/Cheats", "m": 511, "u": 1000, "g": 100},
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
        "delete": [],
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
    zi = zipfile.ZipInfo(arc_name, date_time=(2026, 12, 14, 0, 0, 0))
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
    if rel.startswith(("src/romstore/", "tests/romstore/")):
        return True
    if "romstore" in pathlib.Path(rel).name.lower() or "build_love" in rel:
        return True
    if rel.endswith((".o", ".elf", ".ko", "miaui-web-manager")) or "/build/" in f"/{rel}":
        return True
    if "uImage" in rel:
        return True
    return False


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
            "skeleton",
            "src",
            "tests",
            "tools",
            ":(exclude)src/romstore",
            ":(exclude)tests/romstore",
            ":(exclude)tools/build_love_armv7.ps1",
            ":(exclude)tools/build_romstore_pak.ps1",
        ],
    )
    changed_files = subprocess.check_output(
        [
            "git",
            "-C",
            str(rg35xx_dir),
            "diff",
            "--name-only",
            "--diff-filter=ACMRT",
            "origin/main..HEAD",
            "--",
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
            for rel in sorted(set(changed_files)):
                if _is_excluded_source(rel):
                    continue
                src_file = rg35xx_dir / rel
                if not src_file.is_file():
                    continue
                raw = src_file.read_bytes()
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
    sums_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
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
