# MiaUI RG35XX Unofficial Update Pack

[![Version: v3.0.0](https://img.shields.io/badge/Release-v3.0.0-blue.svg)](https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack/releases/tag/v3.0.0)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-green.svg)](LICENSE)
[![Target: MiaUI v3.0.0–v3.0.2](https://img.shields.io/badge/Target-MiaUI%20v3.0.0--v3.0.2-orange.svg)](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX)
[![Device: Anbernic RG35XX](https://img.shields.io/badge/Device-Anbernic%20RG35XX%20(OG)-black.svg)](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX)
[![Installer: Native Updater.pak](https://img.shields.io/badge/Installer-MiaUI%20Updater.pak-purple.svg)](updater/local_updater.py)

An **Unofficial Community Update Pack** for [**MiaUI v3.0.0–v3.0.2**](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX) on the **Anbernic RG35XX (2023 / OG)**, built on the **Extreme KERNEL (`3.10.37`, `HZ=100`, patch `0041`)** and combining **official MiaUI `v3.0.2` upstream features**, **8 GLSL shaders**, **77 curated `640×480` overlays**, **HDMI mirroring**, **opt-in `128 MB LZ4` ZRAM**, **USB OTG Wi-Fi / controllers / audio**, **1-Hz Extended Debug HUD**, **Core Switcher**, **`Y INFO` Game Details**, a **Two-Layer Cheats Engine**, and a full **Go Web Manager** — packaged with MiaUI's unmodified native [`Updater.pak`](updater/local_updater.py) installer so your ROMs, saves, BIOS files, and installed ports are never touched.

> [!NOTE]
> **Unofficial Community Add-on & Experimental Kernel:** Maintained independently by [@v3n0m3n0](https://github.com/v3n0m3n0) (not affiliated with [`miaui-cfw/MiaUI-GPU-RG35XX`](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX)). Version `v3.0.0` ships with the **Extreme KERNEL** (`uImage-rg35xx-extreme`), an experimental kernel build verified across dozens of hours of hardware testing.

---

## Detailed Changes vs. Stock MiaUI `v3.0.0`

### 1. Extreme KERNEL (`Linux 3.10.37`, `HZ=100`, Experimental)
- **GPU Overclock (`400 / 480 MHz`) & Cortex-A9 Tuning:** Stable `NANDPLL` GPU overclock (`480 MHz`, selectable in `Frontend -> GPU Speed` from `1524 MHz`+) and Cortex-A9 kernel tuning (`patches/0038`), plus isolated IRQ affinity (`/userdata/Profile/extreme_irq_affinity` in `S03performance`).
- **Mono Audio 2× Speed Fix (`patch 0041`):** Enforces `channels_min = 2` on `atm7059_dai.playback` and `codec_atc2603c_dai.playback` so mono audio plays cleanly at `1.0×` speed.
- **HDMI Mirroring & Clean Disable (`patch 0039`):** Null-safe HDMI mirror path and clean output disablement, paired with `Settings -> System -> HDMI` (`HDMI Output`, `HDMI Audio`, `Device Screen`).
- **Storage, Input & Security:** Native `CONFIG_EXFAT_FS=y` for exFAT SD2 cards (`mmcblk1` `read_ahead_kb=512`), `100 Hz` (`10 ms`) gamepad polling, silenced repetitive charger/battery-gauge log spam (`0033`, `0040`), Dirty COW (`CVE-2016-5195`), and ZRAM TOCTOU fixes (`0031`–`0037`).
- **USB OTG Controllers, Audio & Networking (`30` `.ko` modules):** Backported **Xbox One GIP (`xpad`)**, wireless Xbox 360, 8BitDo, PowerA, GameSir, ShanWan, Razer, PDP, Hori, Logitech, and Sony HID drivers, `snd-usb-audio`, and USB-Ethernet (`25` USB `.ko` in `/lib/modules/3.10.37/usb/` + `modules.{dep,alias}`), plus `5` Wi-Fi drivers (`RTL8188EU/EUS/ETV`, `RTL8723BU`) on `/userdata/Profile/modules/3.10.37/`.
- **Opt-In ZRAM (`128 MB LZ4`):** Disabled by default (`Off`), toggleable live and across reboots from **`Settings -> System -> ZRAM (128 MB LZ4)`** (`/userdata/Profile/zram_enable`), with `D01swap` protection and `90-zram.conf` VM tuning.

### 2. Features & Fixes Integrated from Official MiaUI `v3.0.2`
*(Credit to the original upstream author: [**`miaui-cfw/MiaUI-GPU-RG35XX`**](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX))*
- **Launch Error Modal & Ringlog (`ringlog.elf`, `fe.sh`, `launcherror.c`):** Displays human-readable launch failure diagnostics on screen instead of silently dropping back to the menu.
- **`Quick Menu -> MinArch` & `libmsettings.so`:** Global `Overlays` toggle alongside RetroAchievements settings (`Enabled`, `Sound`, `Notifications`), persisted via updated `libmsettings.so`.
- **`Screen Position` (`Center` / `Top` / `Bottom`):** Vertical viewport positioning in `minarch.elf`.
- **Unified Crash Handler & Save Safety:** Saves SRAM backup (`.sav.bak`) and RTC state on unexpected termination.
- **Zero-Copy `mmap` Save States & RetroAchievements Sealing:** Faster savestates with FNV-1a `.ra` seal + `State_read()` fix (`max(state_size, st.st_size)`) preventing truncation of dynamic PSP savestates.
- **System, RA & Emulator Updates:** FDS Disk Control, `A7800` & `NDS` support in `ra_offline.c`, updated `assets@2x.png`, `S02clock`, `poweroff.sh`, `ra_fetch.py`, `VB.pak` (`--32bits`), and Turbo button bindings for `FC`, `GBA`, `GBC`, `MGBA`, `PKM`, and `SGB.pak`.

### 3. MinUI & MinArch Community Enhancements
- **Live Multi-Overlay Picker (`Options -> Emulator -> Overlay`):** `Left`/`Right` live preview and `A` full list, bundled with **6 shared overlays** (`/userdata/Overlays/`) and **71 per-system `640×480` overlays** (`/userdata/Emus/<SYS>.pak/overlays/`) installed with `"k": true` (your existing custom overlays are never overwritten).
- **8 GLSL Shaders (`/userdata/Shaders/`, `"k": true`):** `Dot_Matrix`, `Fast_Sharpen`, `LCD_3x`, `Scanlines_Lite`, `Sharp_Bilinear`, `Sharp_Bilinear_Exact`, `Sharp_Shimmerless`, and `Sharp_Shimmerless_Grid`.
- **`Settings -> System` & `Quick Menu -> Network`:** `HW Info` (`HW Monitor` + `Console Info`), `HDMI`, `ZRAM (128 MB LZ4)`, `Time & Date`, `Haptics`, plus manual on-demand `Wi-Fi` (SSID scanner + controller OSK + NTP clock sync + SSH/SFTP) and `USB Host (OTG)`.
- **1-Hz Extended `Debug HUD` & `Extreme OC (1608 MHz)` Safety Gate:** Single-line top/bottom telemetry (`SRC/DST`, scaler, RAM, ZRAM, `FPS`, CPU/GPU MHz, temp, `dcdc1` voltage, throttling) + double `A/B` confirmation before enabling session-only `1608 MHz` (`overclock.elf`, `S50overclock`).
- **Game Switcher, Core Switcher & Arcade Configs:** Quick game switcher, expanded core switcher tags, and updated launcher/config defaults for `PS`, `PSP`, `FLY`, `MD`, `MAME2003P`, `FBANEO`, `FBNEOCPS`, `FBNEOGEO`.
- **`Y INFO` Game Details Modal & Two-Layer Cheats Engine:** Scrollable boxart + UTF-8 overview modal (`minui.elf`) and Libretro (`handler=0`) + RAM (`handler=1`) cheat engine up to `4,096` entries with `.cht.sel` variant switching and RetroAchievements Hardcore confirmation (`minarch.elf`).

### 4. Open-Source `miaui-web-manager` (`Go` Static ARMv7 + Embedded SPA on Port `80`)
- **Files Manager**, **48-System BIOS Manager**, **Box Art & Descriptions Studio (`#scraper`)**, **Cheats Hub (`#cheats`)**, and **USB Wi-Fi Networks (`#wifi`)** — stored on `/userdata/Profile/bin/miaui-web-manager` (symlinked from `/usr/sbin/miaui-web-manager`) to keep `/` rootfs headroom clean.

---

## Companion Repositories (Recommended)
- **[RG35XX-Libretro-Cores-Updater](https://github.com/v3n0m3n0/RG35XX-Libretro-Cores-Updater):** Optimized ARMv7 Cortex-A9 NEON cores — **`ppsspp_libretro.so` (`v2.3` hybrid)**, **`km_mame2003_xtreme_amped_libretro.so`**, and **`fbneo_libretro.so`**.
- **[RG35XX-Extreme-Kernel-Updater](https://github.com/v3n0m3n0/RG35XX-Extreme-Kernel-Updater):** Standalone Extreme KERNEL updater with one-click backup/restore.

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

## Installation (`v3.0.0` for MiaUI `3.0.0`–`3.0.2`)

1. Download **`MiaUI-Unofficial-Update-Pack_v3.0.0.zip`** from the [latest release](https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack/releases/latest) (verify with [`release/SHA256SUMS.txt`](release/SHA256SUMS.txt) if desired).
2. Unzip it and copy the **`Updater.pak`** folder into the **`Tools`** folder on your SD card.
3. On your RG35XX, press **`MENU`**, open **Tools** (the wrench icon), and launch **Updater**.
4. Your saves, ROMs, BIOS files, custom shaders/overlays, and installed ports are never touched.

See [`docs/guide.md`](docs/guide.md) and [`docs/releases/v3.0.0.md`](docs/releases/v3.0.0.md) for detailed usage and release notes.

---

## License & Source

- **License:** Distributed under **GNU GPL v3.0 (or later)** ([`LICENSE`](LICENSE)); Linux `3.10.37` kernel & modules under **GNU GPL v2.0**. See [`NOTICE`](NOTICE) for full third-party attributions.
- **Upstream Projects & Credits:** Built on [**`miaui-cfw/MiaUI-GPU-RG35XX`**](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX) (`v3.0.0` base + `v3.0.2` upstream features/fixes), [**`rg35xx-cfw/s500_kernel`**](https://github.com/rg35xx-cfw/s500_kernel), [**MinUI**](https://github.com/shauninman/MinUI-Legacy-RG35XX) (MIT), **Koriki / RedOnion** (overlays), [**rcheevos**](https://github.com/RetroAchievements/rcheevos) (MIT), and **libretro**.
- **Corresponding Source & Modifications:** Modified on `2026-12-24` by `@v3n0m3n0`. Complete Corresponding Source for all modified C, Go, Python, and shell components is provided in **`MiaUI-RG35XX-Extensions-src_v3.0.0.tar.gz`** on each GitHub Release.
- **No Warranty:** Provided as-is, **WITHOUT ANY WARRANTY** of any kind.
