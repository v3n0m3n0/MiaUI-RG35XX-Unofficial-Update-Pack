# MiaUI RG35XX Unofficial Update Pack

[![Version: v2.0.0](https://img.shields.io/badge/Release-v2.0.0-blue.svg)](https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack/releases/tag/v2.0.0)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-green.svg)](LICENSE)
[![Target: MiaUI v3.0.0](https://img.shields.io/badge/Target-MiaUI%20v3.0.0-orange.svg)](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX/releases/tag/miaui-v3.0.0)
[![Device: Anbernic RG35XX](https://img.shields.io/badge/Device-Anbernic%20RG35XX%20(OG)-black.svg)](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX)
[![Installer: Native Updater.pak](https://img.shields.io/badge/Installer-MiaUI%20Updater.pak-purple.svg)](updater/local_updater.py)

An **Unofficial Community Update Pack** for [**MiaUI v3.0.0**](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX/releases/tag/miaui-v3.0.0) on the **Anbernic RG35XX (OG)**, delivering a **hardened Linux `3.10.37` (`HZ=100`) kernel** (`exFAT` SD2, `100 Hz` gamepad polling, Xbox One / XInput `xpad` + USB Audio hotplug, opt-in `64 MB LZ4` ZRAM), **USB OTG Wi-Fi networking**, **1-Hz Extended Debug HUD**, **Extreme OC (`1608 MHz`) safety confirmation**, a full **Web Manager** (`Files`, `BIOS`, `Scraper Studio`, `Cheats Hub`, `Wi-Fi`), **`Y INFO` Game Details Overlay**, and a **Two-Layer Cheats Engine** — packaged using MiaUI's own unmodified [`Updater.pak`](updater/local_updater.py) installer so your ROMs, saves, BIOS files, and ports remain completely untouched.

> [!NOTE]
> **Unofficial Community Add-on:** This repository is maintained independently by [@v3n0m3n0](https://github.com/v3n0m3n0) and is **not** affiliated with the upstream [`miaui-cfw/MiaUI-GPU-RG35XX`](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX) release.

---

## Architecture & Update Flow

```mermaid
flowchart TB
    subgraph UpdatePackage["MiaUI-Unofficial-Update-Pack_v2.0.0.zip"]
        SH["Updater.pak/launch.sh"]
        PY["Updater.pak/local_updater.py (Official MiaUI v3.0.0)"]
        TAR["Updater.pak/update_<crc32>.tar.gz (plan.json: boot=true, rootfs=true)"]
        SH --> PY --> TAR
    end

    subgraph TargetRG35XX["Anbernic RG35XX (MiaUI v3.0.0)"]
        BOOT["boot:/uImage (HZ=100, exFAT, 100Hz Pad, xpad, ZRAM)"]
        MINUI["/opt/minui/bin/{minui.elf, minarch.elf, overclock.elf}"]
        SYS["/sbin/hotplug, /etc/init.d/{S03performance,D01swap,S50overclock}, /etc/sysctl.d/90-zram.conf"]
        NET["/usr/sbin/{usbnet.sh, wifinet.sh}"]
        USBMODS["/lib/modules/3.10.37/usb/*.ko + modules.{dep,alias}"]
        WEBBIN["/userdata/Profile/bin/miaui-web-manager (Go + Embedded SPA)"]
        WEBLINK["/usr/sbin/miaui-web-manager (Symlink)"]
        WIFIMODS["/userdata/Profile/modules/3.10.37/*.ko (5 Wi-Fi Drivers)"]
        CHEATS["/userdata/Cheats (Created if missing)"]

        TAR -->|"Updates p1 boot kernel"| BOOT
        TAR -->|"Updates rootfs ELFs"| MINUI
        TAR -->|"Updates init, sysctl & hotplug"| SYS
        TAR -->|"Updates USB/Wi-Fi scripts"| NET
        TAR -->|"Installs 15 USB OTG .ko modules"| USBMODS
        TAR -->|"Installs Go binary on /userdata"| WEBBIN
        TAR -->|"Installs 5 Wi-Fi .ko modules on /userdata"| WIFIMODS
        TAR -->|"Links /usr/sbin -> /userdata/Profile/bin"| WEBLINK
        WEBLINK -.-> WEBBIN
    end
```

### Rootfs-Safe Placement Contract
MiaUI's official `local_updater.py` checks free space strictly across `boot`, `/`, and `/userdata` before writing and treats the active `miaui-web-manager` daemon on `/` as busy (`old = 0`). Placing the `6.8 MB` static Go binary at `/userdata/Profile/bin/miaui-web-manager` (with a symlink from `/usr/sbin/miaui-web-manager`) and the `3.5 MB` Wi-Fi `.ko` modules under `/userdata/Profile/modules/3.10.37/` keeps `/` headroom comfortable while placing the `478 KB` USB OTG HID/Audio modules and `modules.{dep,alias}` in `/lib/modules/3.10.37/` for `/sbin/hotplug` (`modprobe`).

---

## Key Improvements Over Stock MiaUI v3.0.0

- **Production Linux `3.10.37` (`HZ=100`) Kernel, Hotplug & ZRAM (`boot:/uImage`):**
  - **Input & Storage:** `100 Hz` (`10 ms`) gamepad polling, native `CONFIG_EXFAT_FS=y` for exFAT SD2 cards (`mmcblk1` `read_ahead_kb=512`), quiet USB charger logging (`dmesg`), and Dirty COW / ZRAM TOCTOU fixes (`0031`–`0037`).
  - **USB OTG Controllers & Audio (`hotplug` + `USB Host (OTG)`):** Backported **Xbox One GIP (`xpad`)**, wireless Xbox 360 (`0x2c0..0x2c3`), 8BitDo, PowerA, GameSir, ShanWan, Razer, PDP, Hori, Logitech, and Sony HID drivers plus `snd-usb-audio` (`15` `.ko` modules under `/lib/modules/3.10.37/usb/`), paired with `Quick Menu -> Network -> USB Host (OTG)` (`PLAT_rescanExtPads()`).
  - **Opt-In ZRAM (`64 MB LZ4`):** Disabled by default (`Off`), toggleable live and across reboots from **`Settings -> System -> ZRAM (64 MB LZ4)`** (`/userdata/Profile/zram_enable`), with `D01swap` protection on `[SWAP]` game exits and LMK/sysctl VM tuning (`90-zram.conf`, `S03performance`).
- **USB OTG Wi-Fi & USB-Ethernet (`Quick Menu -> Network -> Wi-Fi`, `usbnet.sh`, `wifinet.sh`):**
  - Manual activation with zero idle battery drain, native SSID scanner, controller `OSK`, shared `/userdata/Profile/wifi.conf` (`0600`), automatic `udhcpc` + NTP / HTTP `Date` clock sync, SSH/SFTP (`dropbear`), and bundled `3.10.37` Wi-Fi modules (`RTL8188EU/EUS/ETV`, `RTL8723BU`) + USB-Ethernet.
- **MinUI (`minui.elf`) & MinArch (`minarch.elf`) Enhancements:**
  - **1-Hz Extended `Debug HUD`:** Single-line top/bottom telemetry (`SRCxSRC (DSTxDST) SCALER  R:used/totalM  Z:origM/OFF` and `FPS/CPU_FPS USE%  MHz tempC dcdc1V [THR]`) refreshed once per second with zero per-frame TTF cache churn.
  - **`Extreme OC` (`1608 MHz`) Safety Gate:** Double `A/B` confirmation prompt before enabling `Extreme` (`1608 MHz`) in `Frontend -> CPU Speed` (session-only; `Config_write` and game load clamp back to `1524 MHz`), backed by `overclock.elf` and `S50overclock`.
  - **`Y INFO` Game Details Modal (`minui.elf`) & Two-Layer Cheats Engine (`minarch.elf`):** Scrollable boxart + UTF-8 overview modal for ROMs & `.m3u` folders, plus Libretro (`handler=0`) & RAM (`handler=1`) cheat engine up to `4,096` entries with `.cht.sel` variant switching and RetroAchievements Hardcore confirmation.
- **Open-Source `miaui-web-manager` (`Go` Static ARMv7 + Embedded SPA on Port `80`):**
  - **Files**, **48-System BIOS Manager**, **Box Art & Descriptions Studio (`#scraper`)**, **Cheats Hub (`#cheats`)**, and **USB Wi-Fi Networks (`#wifi`)**.

---

## Web Manager Screenshots

| Files Manager *(Mock `/userdata`)* | BIOS Manager *(48 Systems, Mock `/userdata`)* |
|---|---|
| ![MiaUI Web Manager — Files Tab](docs/images/webui-files.png) | ![MiaUI Web Manager — BIOS Tab](docs/images/webui-bios.png) |

| Box Art & Descriptions Studio *(Live RG35XX)* | Cheats Hub *(Live RG35XX)* |
|---|---|
| ![MiaUI Web Manager — Box Art & Descriptions Studio](docs/images/webui-scraper.png) | ![MiaUI Web Manager — Cheats Hub](docs/images/webui-cheats.png) |

| USB Wi-Fi Networks *(Mock `/userdata/Profile/wifi.conf`)* |
|---|
| ![MiaUI Web Manager — Wi-Fi Tab](docs/images/webui-wifi.png) |

---

## Installation (`v2.0.0` for MiaUI `3.0.0`)

Prebuilt update packages and SHA-256 checksums live in [`release/`](release/) (see [`release/README.md`](release/README.md) and [`release/SHA256SUMS.txt`](release/SHA256SUMS.txt)).

### Standard MiaUI Updater Flow (Recommended)
1. Download `MiaUI-Unofficial-Update-Pack_v2.0.0.zip` from the [**v2.0.0 Release**](https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack/releases/tag/v2.0.0).
2. **Unzip it** on your PC and **copy the `Updater.pak` folder into the `Tools` folder** on your RG35XX SD card (either via USB Web Manager `Files` tab or directly onto `/userdata/Tools/Updater.pak` on `ext4`).
3. On the console, **press `MENU`, open `Tools` (the wrench icon), and launch `Updater`**.
4. Confirm the update prompt — MiaUI's native installer verifies CRC32, MD5 checksums, battery level, and partition space (`boot`, `/`, `/userdata`) before writing, updates `boot:/uImage` and system files cleanly, reboots, and removes `Updater.pak`.
5. **Your saves, ROMs and BIOS files are never touched, and no installed port is ever deleted.**

*(Need to revert to stock? Run the official `Updater.pak` from [`miaui-cfw/MiaUI-GPU-RG35XX` v3.0.0](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX/releases/tag/miaui-v3.0.0); see [`docs/guide.md`](docs/guide.md).)*

---

## Building & Verifying Releases from Source

Corresponding Source for all modified Go, C, kernel patch, and shell components is attached to every release (`MiaUI-RG35XX-Extensions-src_v2.0.0.tar.gz`) under **GPL-3.0**.

```powershell
git clone https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack.git
cd MiaUI-RG35XX-Unofficial-Update-Pack

# Repackage update_<crc32>.tar.gz, Updater.pak zip, and SHA256SUMS.txt (requires ../RG35XX built artifacts)
py tools/build_release.py

# Run integrity, vermagic, permissions, privacy/anonymization, and checksum verification tests
py -m unittest tests/test_release_pack.py -v
```

---

## Documentation Links

- [**User & Controls Guide (`docs/guide.md`)**](docs/guide.md)
- [**Release Notes (`RELEASE_NOTES.md`)**](RELEASE_NOTES.md) & [**`v2.0.0` Details**](docs/releases/v2.0.0.md) ([`v1.1.0`](docs/releases/v1.1.0.md), [`v1.0.0`](docs/releases/v1.0.0.md))
- [**Release Policy (`RELEASE.md`)**](RELEASE.md)
- [**Developer & AI Architecture Guide (`AGENTS.md`)**](AGENTS.md)

---

## License & Attribution

- **License:** GNU General Public License v3.0 (`GPL-3.0`). See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
- **Extensions Author:** [@v3n0m3n0](https://github.com/v3n0m3n0).
- **Upstream Firmware:** Built for [**MiaUI-GPU-RG35XX**](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX) (`v3.0.0`), bundling MiaUI's unmodified `Updater.pak` (`launch.sh` + `local_updater.py`).
