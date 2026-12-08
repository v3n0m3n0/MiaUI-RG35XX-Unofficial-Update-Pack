# User & Technical Guide

## On-Device Console Controls

### Main Menu — `Y INFO` Game Details Overlay (`minui.elf`)
When a selected ROM (or collapsed multi-disc `.m3u` folder) has a `.media/<rom-stem>.txt` overview file:
- A **`Y INFO`** pill appears cleanly alongside the bottom bar without changing the ROM list layout.

| Button | Action |
|---|---|
| **`Y`** | Open the Game Details modal (dimmed backdrop, rounded boxart, UTF-8 text) |
| **`UP` / `DOWN`** | Scroll overview text line-by-line |
| **`L1` / `R1`** | Page overview text up/down faster |
| **`A`** | Launch the selected game directly (`PLAY`) |
| **`B`** | Close the modal (`BACK`) |

### In-Game Pause Menu — `Cheats` (`minarch.elf`)
Open the Pause Menu during gameplay and choose **`Cheats`** (hidden automatically when Kids Mode is active):

| Control | Action |
|---|---|
| **`LEFT` / `RIGHT` on Row `0`** | Switch active `.cht` variant file (persisted via `/userdata/Cheats/<TAG>/<stem>.cht.sel`) |
| **`A` on cheat row** | Toggle cheat ON/OFF (applied immediately on resume; written atomically on menu exit) |
| **`L1` / `R1`** | Page through large cheat files (supports up to `4,096` cheats per file) |
| **`X`** | Disable all active cheats in the current `.cht` file |

> [!NOTE]
> **RetroAchievements Hardcore Mode:** Enabling cheats while Hardcore Mode is active prompts a confirmation dialog. Confirming temporarily unloads `rcheevos` for the active session while keeping your saved configuration flags intact.

---

## MiaUI Web Manager (Port `80`)

Connect your RG35XX to your PC with a USB cable (Stock MiaUI USB Network defaults to `http://192.168.137.100/`, SSH/SFTP default `root` / `linux` when enabled in MiaUI network tools):

| Tab | Capabilities | Key API Endpoints |
|---|---|---|
| **Files** | Browse SD card, drag-and-drop/chunked uploads, mkdir, rename, delete, `Fix Permissions` | `GET /api/list`, `POST/PUT /api/upload`, `POST /api/files/fix-permissions` |
| **BIOS** | Check SHA/MD5 integrity across 48 MiaUI systems + verified upload | `GET /api/bios`, `POST /api/bios/upload` |
| **Scraper** | Fetch Libretro `git/trees` artwork, Mix Composite, `bg.png`, ArcadeDB, English Wikipedia summaries, Batch Auto-Scrape | `GET /api/roms`, `GET/POST /api/scraper/config`, `POST /api/art/save` |
| **Cheats** | Map systems to `libretro-database/cht`, 1-Click/Batch Auto-Fetch, Core & RAM code editor, `.cht`/`.zip` bulk import, `.cht.sel` sync | `GET /api/cheats`, `POST /api/cheats/save`, `POST /api/cheats/upload` |

---

## Troubleshooting & Reverting to Stock

- **Install stopped with a space warning on `/`?**  
  MiaUI's `local_updater.py` requires free margin on `/` before copying `/opt/minui/bin/{minui.elf,minarch.elf}`. Ensure `/` has not been filled with custom rootfs packages (`miaui-web-manager` itself is placed on `/userdata/Profile/bin/` to minimize rootfs usage).
- **Web Manager didn't start after reboot?**  
  Verify `/usr/sbin/miaui-web-manager` points to `/userdata/Profile/bin/miaui-web-manager` (`ls -la /usr/sbin/miaui-web-manager`).
- **How to revert cleanly to stock MiaUI v3.0.0?**  
  Download the official `MiaUI-Update_v2.x.x-v3.0.0.zip` from [`miaui-cfw/MiaUI-GPU-RG35XX`](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX/releases/tag/miaui-v3.0.0), copy `Updater.pak` to `Tools/`, and run it on-device to restore stock binaries without losing saves, ROMs, BIOS, or ports.
