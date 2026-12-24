# MiaUI RG35XX Unofficial Update Pack — `v3.0.0`

**Major release** for **Anbernic RG35XX (2023 / OG)** running **MiaUI `v3.0.0`–`v3.0.2`**, built on the **Extreme KERNEL (`3.10.37`, `HZ=100`, patch `0041`)** and integrating **official MiaUI `v3.0.2` upstream features** (credit: [`miaui-cfw/MiaUI-GPU-RG35XX`](https://github.com/miaui-cfw/MiaUI-GPU-RG35XX)) alongside **8 GLSL shaders**, **77 curated `640×480` overlays**, **HDMI mirroring**, **opt-in `128 MB LZ4` ZRAM**, **USB OTG Wi-Fi / controllers / audio**, and the **Go Web Manager**.

## Highlights in `v3.0.0`
- **Extreme KERNEL (`uImage-rg35xx-extreme`, `patch 0041`):** Stable GPU OC (`400 / 480 MHz`), Cortex-A9 tuning, isolated IRQ affinity (`extreme_irq_affinity`), HDMI mirror/clean disable (`0039`), Mono Audio 2× speed fix (`0041`), `exFAT` SD2, `100 Hz` pad polling, `25` USB OTG `.ko` + `5` Wi-Fi `.ko` modules, and opt-in `128 MB LZ4` ZRAM.
- **Integrated from Official MiaUI `v3.0.2` (`miaui-cfw/MiaUI-GPU-RG35XX`):** Launch Error Modal + `ringlog.elf` + `fe.sh`, `Quick Menu -> MinArch` (`Overlays` + RetroAchievements), `Screen Position` (`Center`/`Top`/`Bottom`), unified Crash Handler (SRAM `.sav.bak` + RTC), zero-copy `mmap` Save States + `.ra` FNV-1a seal + `State_read()` dynamic savestate fix, FDS Disk Control, `A7800`/`NDS` RA, `assets@2x.png`, `S02clock`, `poweroff.sh`, `ra_fetch.py`, `VB.pak` `--32bits`, and Turbo-binds.
- **Shaders, Overlays & UX:** Live Multi-Overlay Picker, `8` GLSL shaders + `77` overlays (installed with `"k": true` so user files are never overwritten), `Settings -> System` (`HW Info`, `HDMI`, `ZRAM 128 MB`, `Time & Date`, `Haptics`), Core Switcher, `1-Hz` Debug HUD, `Extreme OC (1608 MHz)` confirmation gate, `Y INFO` modal, Two-Layer Cheats Engine, and Go Web Manager.

## Companion Packs
- **Optimized Cores:** [RG35XX-Libretro-Cores-Updater](https://github.com/v3n0m3n0/RG35XX-Libretro-Cores-Updater) (`PPSSPP v2.3`, `MAME 2003 Xtreme Amped`, `FBNeo`).
- **Standalone Extreme KERNEL:** [RG35XX-Extreme-Kernel-Updater](https://github.com/v3n0m3n0/RG35XX-Extreme-Kernel-Updater).

## Install
1. Download `MiaUI-Unofficial-Update-Pack_v3.0.0.zip`.
2. Unzip and copy `Updater.pak` to `/Tools/` on your SD card.
3. Press `MENU` -> **Tools** -> **Updater**. Your saves, ROMs, BIOS files, custom shaders/overlays, and ports are never touched.
