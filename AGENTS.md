# AGENTS.md — Developer & AI Architecture Guide

This document describes the repository layout, MiaUI `Updater.pak` contract, and build/release conventions for **MiaUI RG35XX Unofficial Update Pack**.

## Project Layout

- `updater/launch.sh` — Official MiaUI `Updater.pak` shell entry point (LF line endings, `0755`).
- `updater/local_updater.py` — Unmodified official MiaUI v3.0.0 pygame updater (`miaui-update-plan/1`, CRC32 + MD5 verification, battery check, space check, headless PC/container test mode).
- `tools/build_release.py` — Packages compiled ARMv7 artifacts (`miaui-web-manager`, `minui.elf`, `minarch.elf`), network scripts (`usbnet.sh`, `wifinet.sh`), and `3.10.37` `.ko` modules from sibling `../RG35XX`, generates CRC32-named `update_<crc32>.tar.gz` with `plan.json` as member `0`, builds `release/MiaUI-Unofficial-Update-Pack_v<ver>.zip` and GPL-3.0 `release/MiaUI-RG35XX-Extensions-src_v<ver>.tar.gz`, and writes `release/SHA256SUMS.txt`.
- `tools/publish_release.py` — Provisions/pushes `v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack`, creates tag `v<ver>`, and uploads release assets via `git credential fill` + GitHub REST API.
- `tests/test_release_pack.py` — Automated verification suite (tar member order, CRC32/MD5 integrity, POSIX ZIP modes & LF, `series(["3.0.0"])` check, clean Corresponding Source archive, `SHA256SUMS.txt`, PNG metadata validation, and raw-byte anonymization/sensitive-data scanner).
- `docs/images/` — WebUI screenshots (`webui-files.png`, `webui-bios.png`, `webui-wifi.png` captured against loopback mock `/userdata`, plus `webui-scraper.png` & `webui-cheats.png` captured live on RG35XX).

## MiaUI `plan.json` Placement Contract

- `/opt/minui/bin/minui.elf` (`rootfs/opt/minui/bin/minui.elf`, `mode=493`, `0:0`)
- `/opt/minui/bin/minarch.elf` (`rootfs/opt/minui/bin/minarch.elf`, `mode=493`, `0:0`)
- `/usr/sbin/usbnet.sh` & `/usr/sbin/wifinet.sh` (`rootfs/usr/sbin/*.sh`, LF, `mode=493`, `0:0`)
- `/userdata/Profile/bin/miaui-web-manager` (`userdata/Profile/bin/miaui-web-manager`, `mode=493`, `1000:100`)
- `/userdata/Profile/modules/3.10.37/*.ko` (`userdata/Profile/modules/3.10.37/*.ko`, `mode=420`, `1000:100`)
- Symlink: `/usr/sbin/miaui-web-manager -> /userdata/Profile/bin/miaui-web-manager` (`u=0, g=0`)
- Directories ensured: `/userdata/Profile/bin`, `/userdata/Profile/modules`, `/userdata/Profile/modules/3.10.37`, and `/userdata/Cheats` (`mode=511`, `1000:100`)
- `"from": ["3.0.0"]`, `"boot": false`, `"rootfs": true`, `"meta": []`, `"delete": []`, `"rmdir": []`, `"moves": []`

## Build & Release Commands

```powershell
py tools/build_release.py
py -m unittest tests/test_release_pack.py -v
py tools/publish_release.py --dry-run
py tools/publish_release.py
```
