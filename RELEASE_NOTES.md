# Release Notes — `v4.0.0`

Selective **core-free** update for **MiaUI `v3.0.0–v3.0.2`** on **Anbernic RG35XX (OG / 2023)**.

## Changes in `v4.0.0`
- **Critical `minarch.elf` save-state crash fix:** zero-initializes `IO_Job` with `calloc(1, sizeof(IO_Job))` in `IO_writeFile()` and `IO_commitMappedWithSeal()`.
- **`minui.elf` About version string:** displays **`MiaUI Extended Extreme`** on Extreme kernel.
- **Extreme KERNEL (`2,752,392 B`, SHA-256 `b0a1811e…`) + `38` `.ko` modules** (`31` USB + `5` Wi-Fi + `loop.ko`, `tun.ko`) and `hdmi-ctl.sh`.
- **10 GLSL shaders** (`CRT_Lottes_Fast` & `LCD_Unlit` added, `"k": true`) + curated `640×480` overlays (`"k": true`).
- **Sega Saturn integration:** `SS.pak`, `Bios/{SS,PSP}/`, `Roms/Sega Saturn (SS)/`, and updated `miaui-web-manager` (Saturn upload/scraper/cheats, artshrink, logs API).
- **Unified heavy-core defaults:** `minarch_cpu_speed = Performance` (`1488 MHz`, `400 MHz GPU`, unlocked for per-game OC) across `PSP`, `SS`, `N64`, `FLY`, and `PS`.
- **Fixed `28 ms` audio buffer underrun headroom** in `minarch.elf` and **`Debug Log` OFF by default** (`debug_log_enable` deleted).
- **Does NOT overwrite `/userdata/Cores/`** — use [`RG35XX-Libretro-Cores-Updater`](https://github.com/v3n0m3n0/RG35XX-Libretro-Cores-Updater) for selective core updates, or [`MiaUI-Extended-Extreme-RG35XX`](https://github.com/v3n0m3n0/MiaUI-Extended-Extreme-RG35XX) for the all-in-one `.img.gz` image.
