# MiaUI RG35XX Unofficial Update Pack

[![Version: v4.1.0](https://img.shields.io/badge/Release-v4.1.0-blue.svg)](https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack/releases/tag/v4.1.0)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-green.svg)](LICENSE)
[![Target: MiaUI v3.0.0–v3.0.2](https://img.shields.io/badge/Target-MiaUI%20v3.0.0--v3.0.2-orange.svg)](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX)
[![Device: Anbernic RG35XX](https://img.shields.io/badge/Device-Anbernic%20RG35XX%20(OG)-black.svg)](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX)
[![Installer: Native Updater.pak](https://img.shields.io/badge/Installer-MiaUI%20Updater.pak-purple.svg)](updater/local_updater.py)

A **selective, core-free** unofficial community update pack for [**MiaUI v3.0.0–v3.0.2**](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX) on the **Anbernic RG35XX (2023 / OG)** — updates the **Extreme KERNEL** (`38` `.ko` modules), **`minui.elf`**, **`minarch.elf`** (with Wave 10 save-state crash hotfix), **`miaui-web-manager`**, **10 GLSL shaders**, **curated `640×480` overlays**, **HDMI OUT**, **opt-in `128 MB LZ4` ZRAM**, and **emulator defaults** (`SS.pak`, `FLY.pak`, `N64.pak`, `PSP.pak`, `PS.pak` at `1488 / 400 MHz`) **without overwriting your `/userdata/Cores/`, ROMs, saves, BIOS files, or ports**.

> **Looking for everything in one download?** For a ready-to-flash SD card image or complete all-in-one package (including all 20 cores), see **[MiaUI-Extended-Extreme-RG35XX](https://github.com/v3n0m3n0/MiaUI-Extended-Extreme-RG35XX)**. To update heavy/custom cores selectively alongside this pack, use **[RG35XX-Libretro-Cores-Updater](https://github.com/v3n0m3n0/RG35XX-Libretro-Cores-Updater)**.

---

## What's New in `v4.1.0`
- **Fixed Black Screen on USB Switching:** Includes the updated Extreme KERNEL that prevents black screens when switching between **Wi-Fi**, **USB Host (OTG)**, and **Charge Only**.
- **Stable USB Wi-Fi Connection:** Fixed an issue where USB Wi-Fi dongles kept disconnecting every few seconds during network scanning or gameplay.
- **Better Dreamcast & Emulator Compatibility:** Updated the game launcher for more accurate game timing and reliable Save/Load State support with the latest Dreamcast core.
- **Dreamcast Option Unlocked:** The Dreamcast *Render to Texture Buffer* setting can now be toggled per game if needed (stays off by default for best speed).

### Previously in `v4.0.0`
- **Save-State Crash Fix (`minarch.elf`):** Fixed uninitialized `IO_Job.seal_data` pointer in `IO_writeFile()` / `IO_commitMappedWithSeal()` that caused `SIGSEGV` crashes when saving states, SRAM, or thumbnails.
- **`About → Version` String (`minui.elf`):** Now cleanly displays **`MiaUI Extended Extreme`** on the Extreme kernel.
- **Updated Extreme KERNEL (`2,752,392 B`, SHA-256 `b0a1811e…`) & `38` Modules:** `31` USB + `5` Wi-Fi + `loop.ko` + `tun.ko`, plus `hdmi-ctl.sh`.
- **10 GLSL Shaders (`"k": true`):** Added **`CRT_Lottes_Fast`** and **`LCD_Unlit`** (user-modified shaders preserved).
- **Sega Saturn Support & Unified `1488 / 400 MHz` Defaults:** Added `SS.pak` launcher/config, `Bios/{SS,PSP}/` & `Roms/Sega Saturn (SS)/` directories, Sega Saturn support in Web Manager (upload/scraper/cheats), and unlocked **`1488 MHz CPU / 400 MHz GPU`** defaults on `PSP`, `SS`, `N64`, `FLY`, and `PS`.
- **Audio & QoL:** Fixed `28 ms` audio buffer underrun headroom, `Debug Log` disabled by default (`debug_log_enable` deleted on install), `Timezone`, `Menu Haptics`, `Y` Game Info & Playtime, `START` Quick Switcher, `Delete Save`, `Audio Quality/Latency`, and `16 MB Rewind` (8/16-bit).

---

## Installation (Native `Updater.pak`)
1. Download **`MiaUI-Unofficial-Update-Pack_v4.1.0.zip`** from the [latest release](https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack/releases/latest) (verify with `SHA256SUMS.txt`).
2. Extract and copy **`Updater.pak`** into `/Tools/` on your SD card.
3. Make sure your battery is above **30%** (or plugged in), open **Tools → Updater**, and confirm.
4. Your **`/userdata/Cores/`, ROMs, saves, BIOS files, custom shaders/overlays, and ports are preserved**.

---

## Web Manager Screenshots

| Box Art & Descriptions Scraper | Cheats Hub |
| :---: | :---: |
| ![WebUI Scraper](docs/images/webui-scraper.png) | ![WebUI Cheats](docs/images/webui-cheats.png) |

| 48-System BIOS Manager | File Manager |
| :---: | :---: |
| ![WebUI BIOS](docs/images/webui-bios.png) | ![WebUI Files](docs/images/webui-files.png) |

| USB Wi-Fi Settings |
| :---: |
| ![WebUI Wi-Fi](docs/images/webui-wifi.png) |

---

## Companion Selective Repositories
- **[RG35XX-Extreme-Kernel-Updater](https://github.com/v3n0m3n0/RG35XX-Extreme-Kernel-Updater)** (`v2.1.0`) — standalone Extreme KERNEL + `38` `.ko` modules.
- **[RG35XX-Libretro-Cores-Updater](https://github.com/v3n0m3n0/RG35XX-Libretro-Cores-Updater)** (`v2.1.0`) — 11 heavy & custom-patched cores (PSP, Saturn, N64, Dreamcast, PSX, Arcade, VB, WSwan, Fake-08).
- **[MiaUI-Extended-Extreme-RG35XX](https://github.com/v3n0m3n0/MiaUI-Extended-Extreme-RG35XX)** (`v1.0.0`) — all-in-one SD card image (`.img.gz`) + full pack with all 20 cores.

---

## License & Source
- **Base Firmware:** [**MiaUI `v3.0.0` / `v3.0.2`**](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX) (credit to **D_Skywalk** / `miaui-cfw`).
- **Kernel Base:** [`rg35xx-cfw/s500_kernel`](https://github.com/rg35xx-cfw/s500_kernel) (GPL-2.0).
- **License:** **GPL-3.0** ([`LICENSE`](LICENSE)), **WITHOUT ANY WARRANTY**. Complete anonymized corresponding source is shipped as `MiaUI-RG35XX-Extensions-src_v4.1.0.tar.gz`. See [`NOTICE`](NOTICE).
