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

### Quick Menu — `Settings -> System` (`ZRAM 64 MB LZ4`)
- **Opt-In by Default (`Off`):** ZRAM stays off after clean updates so default memory behavior is unchanged.
- **Toggle Live & Persistent:** Open **Settings -> System** and toggle **`ZRAM (64 MB LZ4)`** (`On` creates `/userdata/Profile/zram_enable` and activates `64M` LZ4 swap with priority `100` immediately; `Off` removes the flag and disables `/dev/zram0` cleanly).
- Live status line displays current state (`ZRAM: Active (64 MB, LZ4)`, `ZRAM: Off`, or `ZRAM: Active (off on next reboot)` if RAM is too tight for live `swapoff`).

### Quick Menu — `Network -> Wi-Fi` & `USB Host (OTG)`
- **`USB Host (OTG)`:** Switches USB-C to Host mode (`usbnet.sh host`), rescans connected external controllers (`PLAT_rescanExtPads()`), and shows detected USB gamepads/audio devices (supports Xbox One GIP, Xbox 360 wireless `0x2c0..0x2c3`, 8BitDo, Sony, Logitech, and `snd-usb-audio` via `/sbin/hotplug`).
- **`Wi-Fi`:** Plug a supported USB Wi-Fi dongle (e.g., RTL8188EU / RTL8188EUS `0bda:8179` / RTL8188ETV or RTL8723BU) or USB-Ethernet adapter into a USB-C OTG adapter, then open **Quick Menu -> Network -> Wi-Fi**:
  - Native SSID scanner (`/tmp/wifi_scan.txt`) + on-screen controller keyboard (`OSK`).
  - Saved credentials stored atomically (`0600`) in `/userdata/Profile/wifi.conf`; all transient `wpa_supplicant` / scan / `udhcpc` files stay in `/tmp` (`tmpfs`).
  - Starts `miaui-web-manager` (port `80`), `dropbear` SSH/SFTP (port `22`), and runs background NTP / HTTP `Date` clock sync.

### In-Game Pause Menu — `Cheats`, `Debug HUD` & `Extreme OC` (`minarch.elf`)
- **Cheats (`Menu -> Cheats`):** Hidden automatically in Kids Mode. `LEFT`/`RIGHT` on Row `0` switches `.cht` variants (`.cht.sel`), `A` toggles codes (`handler=0` Libretro core + `handler=1` per-frame RAM up to `4,096` entries), `L1`/`R1` pages, `X` disables all, with RetroAchievements Hardcore confirmation prompt.
- **Extended `Debug HUD` (`Frontend -> Debug HUD`):** Updates once per second (`1 Hz`) on the top and bottom single-line overlays:
  - Top bar: `SRCxSRC (DSTxDST) SCALER  R:<used>/<total>M  Z:<orig>M` (or `Z:OFF`)
  - Bottom bar: `FPS/CPU_FPS USE%  <MHz>MHz <temp>C <V>V [THR]` (temp >= 75°C and throttling `THR` highlighted red)
- **`Extreme OC (1608 MHz)` (`Frontend -> CPU Speed -> Extreme`):** Requires confirming two sequential `A/B` instability prompts. Active only for the current session (`Config_write` and game startup clamp saved config back to `1524 MHz` `Overclock`).

---

## MiaUI Web Manager (Port `80`)

Connect your RG35XX via USB Network (`http://192.168.137.100/` by default) or connect via **USB OTG Wi-Fi** and browse to your console's DHCP IP address (SSH/SFTP default `root` / `linux` when enabled):

| Tab | Capabilities | Key API Endpoints |
|---|---|---|
| **Files** | Browse SD card, drag-and-drop/chunked uploads, mkdir, rename, delete, `Fix Permissions` | `GET /api/list`, `POST/PUT /api/upload`, `POST /api/files/fix-permissions` |
| **BIOS** | Check SHA/MD5 integrity across 48 MiaUI systems + verified upload | `GET /api/bios`, `POST /api/bios/upload` |
| **Scraper** | Fetch Libretro `git/trees` artwork, Mix Composite, `bg.png`, ArcadeDB, English Wikipedia summaries, Batch Auto-Scrape | `GET /api/roms`, `GET/POST /api/scraper/config`, `POST /api/art/save` |
| **Cheats** | Map systems to `libretro-database/cht`, 1-Click/Batch Auto-Fetch, Core & RAM code editor, `.cht`/`.zip` bulk import, `.cht.sel` sync | `GET /api/cheats`, `POST /api/cheats/save`, `POST /api/cheats/upload` |
| **Wi-Fi** | Add/remove pre-saved Wi-Fi networks in `/userdata/Profile/wifi.conf` (PSKs never exposed by `GET`) and inspect live mode/interface/IP | `GET/POST/DELETE /api/wifi/networks`, `GET /api/wifi/status` |

---

## Troubleshooting & Reverting to Stock

- **Install stopped with a space warning on `/` or `boot`?**  
  MiaUI's `local_updater.py` verifies free headroom before touching any partition. `miaui-web-manager` (`6.8 MB`) and the Wi-Fi `.ko` modules (`3.5 MB`) stay on `/userdata` so rootfs `/` only holds ELFs, scripts, and the `478 KB` USB HID/Audio modules.
- **How to revert cleanly to stock MiaUI v3.0.0?**  
  Download the official `MiaUI-Update_v2.x.x-v3.0.0.zip` from [`miaui-cfw/MiaUI-GPU-RG35XX`](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX/releases/tag/miaui-v3.0.0), copy `Updater.pak` to `Tools/`, and run it on-device to restore stock `boot:/uImage` and rootfs binaries without losing saves, ROMs, BIOS, or ports.
