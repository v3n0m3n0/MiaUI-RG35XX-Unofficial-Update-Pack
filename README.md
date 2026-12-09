# MiaUI RG35XX Unofficial Update Pack

[![Version: v1.1.0](https://img.shields.io/badge/Release-v1.1.0-blue.svg)](https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack/releases/tag/v1.1.0)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-green.svg)](LICENSE)
[![Target: MiaUI v3.0.0](https://img.shields.io/badge/Target-MiaUI%20v3.0.0-orange.svg)](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX/releases/tag/miaui-v3.0.0)
[![Device: Anbernic RG35XX](https://img.shields.io/badge/Device-Anbernic%20RG35XX%20(OG)-black.svg)](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX)
[![Installer: Native Updater.pak](https://img.shields.io/badge/Installer-MiaUI%20Updater.pak-purple.svg)](updater/local_updater.py)

An **Unofficial Community Update Pack** for [**MiaUI v3.0.0**](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX/releases/tag/miaui-v3.0.0) on the **Anbernic RG35XX (OG)**, adding **USB OTG Wi-Fi networking** (on-device scanner + OSK, NTP sync, kernel `3.10.37` modules, WebUI Wi-Fi manager), a full **Scraper Studio**, **Cheats Hub**, **in-menu `Y INFO` Game Details Overlay**, and a **Two-Layer RetroArch/RAM Cheats Engine** — packaged using MiaUI's own unmodified [`Updater.pak`](updater/local_updater.py) installer so your ROMs, saves, BIOS files, and ports remain completely untouched.

> [!NOTE]
> **Unofficial Community Add-on:** This repository is maintained independently by [@v3n0m3n0](https://github.com/v3n0m3n0) and is **not** affiliated with the upstream [`miaui-cfw/MiaUI-GPU-RG35XX`](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX) release.

---

## Architecture & Update Flow

```mermaid
flowchart TB
    subgraph UpdatePackage["MiaUI-Unofficial-Update-Pack_v1.1.0.zip"]
        SH["Updater.pak/launch.sh"]
        PY["Updater.pak/local_updater.py (Official MiaUI v3.0.0)"]
        TAR["Updater.pak/update_<crc32>.tar.gz (plan.json: miaui-update-plan/1)"]
        SH --> PY --> TAR
    end

    subgraph TargetRG35XX["Anbernic RG35XX (MiaUI v3.0.0)"]
        MINUI["/opt/minui/bin/minui.elf (Y INFO + Quick Menu Wi-Fi UI)"]
        MINARCH["/opt/minui/bin/minarch.elf (Two-Layer Cheats Engine)"]
        NET["/usr/sbin/{usbnet.sh, wifinet.sh}"]
        WEBBIN["/userdata/Profile/bin/miaui-web-manager (Go + Embedded SPA)"]
        WEBLINK["/usr/sbin/miaui-web-manager (Symlink)"]
        KMODS["/userdata/Profile/modules/3.10.37/*.ko (Wi-Fi Drivers)"]
        CHEATS["/userdata/Cheats (Created if missing)"]

        TAR -->|"Updates rootfs ELFs & scripts"| MINUI
        TAR -->|"Updates rootfs ELFs & scripts"| MINARCH
        TAR -->|"Updates rootfs ELFs & scripts"| NET
        TAR -->|"Installs Go binary on /userdata"| WEBBIN
        TAR -->|"Installs 3.10.37 .ko modules on /userdata"| KMODS
        TAR -->|"Links /usr/sbin -> /userdata/Profile/bin"| WEBLINK
        WEBLINK -.-> WEBBIN
    end
```

### Rootfs-Safe Placement Contract
MiaUI's official `local_updater.py` checks free space strictly before writing and treats the active `miaui-web-manager` daemon on `/` as busy (`old = 0`). Placing the `6.8 MB` static Go binary at `/userdata/Profile/bin/miaui-web-manager` (with a symlink from `/usr/sbin/miaui-web-manager`) and storing the `3.5 MB` Linux `3.10.37` wireless kernel modules under `/userdata/Profile/modules/3.10.37/` keeps `/` temporary headroom minimal while keeping all ROMs, saves, BIOS files, and installed ports intact.

---

## Key Improvements Over Stock MiaUI v3.0.0

- **USB OTG Wi-Fi & USB-Ethernet Connectivity (`Quick Menu -> Network -> Wi-Fi`, `usbnet.sh`, `wifinet.sh`):**
  - Connect a compatible USB Wi-Fi dongle via an OTG adapter and activate Wi-Fi manually from `Quick Menu -> Network -> Wi-Fi` (zero background polling or battery drain when offline).
  - Native SSID scanner, on-screen controller keyboard (`OSK`), shared `/userdata/Profile/wifi.conf` (`0600`), automatic `udhcpc` lease, background NTP / HTTP Date clock sync, SSH/SFTP (`dropbear`), and full Web Manager access over Wi-Fi.
  - Bundled Linux `3.10.37` modules (`cfg80211.ko`, `mac80211.ko`, `rfkill.ko`, `wlan_8188etv.ko` for Realtek RTL8188EU/EUS/ETV e.g. TP-Link TL-WN725N, and `wlan_8723bu.ko`), plus kernel built-in USB-Ethernet (`RTL8152`, `ASIX`, `AX88179`, `CDC_ETHER`).
- **Rewritten `miaui-web-manager` (`Go` Static ARMv7 + Embedded Gzipped SPA on Port `80`):**
  - **Files & 48-System BIOS Manager:** Confined path handling (`SafeJoin`), atomic streaming uploads (`.part` + `Sync` + `Rename`), `Fix Permissions`, and streaming MD5 verification across all 48 MiaUI systems.
  - **Box Art & Descriptions Studio (`#scraper`):** Browser port of `Mini Scrapper.pak` (`git/trees` GitHub Libretro lookup — zero calls to offline `thumbnails.libretro.com`, synced `scraper_config.json`), plus `Mix Composite`, `640×480` folder `bg.png`, local image upload, ArcadeDB fallback, English Wikipedia `.txt` overviews, and **Batch Auto-Scrape Missing**.
  - **Cheats Hub (`#cheats`):** Full MiaUI-to-`libretro-database/cht` system mapping, **1-Click Fetch** (with multi-variant picker), **Batch Auto-Fetch Missing**, bulk `.cht` / `.zip` upload, Core (`handler=0`) & RAM (`handler=1`) cheat editor, and `.cht.sel` active-variant synchronization.
  - **Wi-Fi Networks (`#wifi`):** Pre-configure WPA/WPA2 or Open SSIDs over USB before plugging in your Wi-Fi dongle (`/userdata/Profile/wifi.conf` without exposing plaintext PSKs in `GET /api/wifi/networks`), plus live interface/IP status (`GET /api/wifi/status`).
- **Native `minui.elf` Enhancement (`Y INFO` Game Details Overlay):**
  - Preserves the clean, distraction-free MiaUI game list unchanged while adding a `Y INFO` pill when `.media/<stem>.txt` exists (for both standard ROMs and collapsed `.m3u` multi-disc folders).
  - Opens a scrollable GPU modal with dimmed backdrop, rounded boxart, UTF-8 word-wrapped game summary (`UP`/`DOWN`/`L1`/`R1`), `B BACK`, and `A PLAY`.
- **Native `minarch.elf` Enhancement (Two-Layer Cheats Engine & Pause Menu):**
  - Lossless `.cht` parser/serializer supporting up to `4,096` cheats with verbatim tail preservation and atomic `fsync` + `rename` flush on menu exit.
  - **Layer 1 (`handler=0`):** Native Libretro core cheats (`retro_cheat_reset` / `retro_cheat_set`).
  - **Layer 2 (`handler=1`):** Per-frame `RETRO_MEMORY_SYSTEM_RAM` engine supporting 1/2/4/8/16/32-bit widths, endianness, `repeat_*`, `RUN_NEXT_IF_*` conditionals, and one-shot `Inc`/`Dec`.
  - In-game Pause Menu **`Cheats`** screen with Row `0` `.cht` variant switcher (`.cht.sel`), `L1`/`R1` paging, `X` Disable All, and RetroAchievements Hardcore confirmation prompt.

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

## Installation (`v1.1.0` for MiaUI `3.0.0`)

Prebuilt update packages and SHA-256 checksums live in [`release/`](release/) (see [`release/README.md`](release/README.md) and [`release/SHA256SUMS.txt`](release/SHA256SUMS.txt)).

### Standard MiaUI Updater Flow (Recommended)
1. Download `MiaUI-Unofficial-Update-Pack_v1.1.0.zip` from the [**v1.1.0 Release**](https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack/releases/tag/v1.1.0).
2. **Unzip it** on your PC and **copy the `Updater.pak` folder into the `Tools` folder** on your RG35XX SD card (either via USB Web Manager `Files` tab or directly onto `/userdata/Tools/Updater.pak` on `ext4`).
3. On the console, **press `MENU`, open `Tools` (the wrench icon), and launch `Updater`**.
4. Confirm the update prompt — MiaUI's native installer checks CRC32, MD5 checksums, battery level, and partition space before writing, then reboots cleanly and removes `Updater.pak`.
5. **Your saves, ROMs and BIOS files are never touched, and no installed port is ever deleted.**

*(Need to revert to stock? Run the official `Updater.pak` from [`miaui-cfw/MiaUI-GPU-RG35XX` v3.0.0](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX/releases/tag/miaui-v3.0.0); see [`docs/guide.md`](docs/guide.md).)*

---

## Building & Verifying Releases from Source

Corresponding Source for all modified Go, C, and shell components is attached to every release (`MiaUI-RG35XX-Extensions-src_v1.1.0.tar.gz`) under **GPL-3.0**.

```powershell
git clone https://github.com/v3n0m3n0/MiaUI-RG35XX-Unofficial-Update-Pack.git
cd MiaUI-RG35XX-Unofficial-Update-Pack

# Repackage update_<crc32>.tar.gz, Updater.pak zip, and SHA256SUMS.txt (requires ../RG35XX built artifacts)
py tools/build_release.py

# Run integrity, permissions, privacy/anonymization, and checksum verification tests
py -m unittest tests/test_release_pack.py -v
```

---

## Documentation Links

- [**User & Controls Guide (`docs/guide.md`)**](docs/guide.md)
- [**Release Notes (`RELEASE_NOTES.md`)**](RELEASE_NOTES.md) & [**`v1.1.0` Details**](docs/releases/v1.1.0.md) ([`v1.0.0` Archive](docs/releases/v1.0.0.md))
- [**Release Policy (`RELEASE.md`)**](RELEASE.md)
- [**Developer & AI Architecture Guide (`AGENTS.md`)**](AGENTS.md)

---

## License & Attribution

- **License:** GNU General Public License v3.0 (`GPL-3.0`). See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
- **Extensions Author:** [@v3n0m3n0](https://github.com/v3n0m3n0).
- **Upstream Firmware:** Built for [**MiaUI-GPU-RG35XX**](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX) (`v3.0.0`), bundling MiaUI's unmodified `Updater.pak` (`launch.sh` + `local_updater.py`).
