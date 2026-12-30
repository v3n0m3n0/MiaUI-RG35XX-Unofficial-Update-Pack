# Release Notes — `v4.1.0`

Selective **core-free** update for **MiaUI `v3.0.0–v3.0.2`** on **Anbernic RG35XX (OG / 2023)**.

## Changes in `v4.1.0`
- **Fixed Black Screen on USB Switching:** Includes the updated Extreme KERNEL that prevents black screens when switching between **Wi-Fi**, **USB Host (OTG)**, and **Charge Only**.
- **Stable USB Wi-Fi Connection:** Fixed an issue where USB Wi-Fi dongles kept disconnecting every few seconds during network scanning or gameplay.
- **Better Dreamcast & Emulator Compatibility:** Updated the game launcher for more accurate game timing and reliable Save/Load State support with the latest Dreamcast core.
- **Dreamcast Option Unlocked:** The Dreamcast *Render to Texture Buffer* setting can now be toggled per game if needed (stays off by default for best speed).
- **Safe & Selective:** Your `/userdata/Cores/`, ROMs, saves, BIOS files, custom shaders/overlays, and ports are preserved. Pair with [`RG35XX-Libretro-Cores-Updater` `v2.1.0`](https://github.com/v3n0m3n0/RG35XX-Libretro-Cores-Updater/releases/latest) for the updated Sega Saturn and Dreamcast cores.
