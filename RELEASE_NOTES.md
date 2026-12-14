# Release Notes

## v2.0.0 (2026-12-14)

Major stable release adding the **Linux `3.10.37` (`HZ=100`) kernel (`boot:/uImage`)**, **USB OTG Gamepad/Audio hotplug**, **opt-in `64 MB LZ4` ZRAM**, **`1-Hz` Extended `Debug HUD`**, and **`Extreme OC (1608 MHz)` safety confirmation**, built on `v1.1.0` (USB OTG Wi-Fi, Web Manager, `Y INFO`, Two-Layer Cheats Engine).

### Highlights
- **Kernel & Drivers (`boot:/uImage` `HZ=100` + `15` `usb/*.ko` + `5` Wi-Fi `.ko`):** `100 Hz` gamepad polling, `exFAT` SD2 support, `ZRAM LZ4` TOCTOU fix, backported Xbox One GIP (`xpad`) & modern XInput/HID/USB Audio drivers, `/sbin/hotplug` (`modprobe`), and `Quick Menu -> Network -> USB Host (OTG)`.
- **System & Memory (`Settings -> System`):** Opt-in `ZRAM (64 MB LZ4)` (`/userdata/Profile/zram_enable`, `Off` by default), `D01swap` stop guard, `S03performance` coldplug & LMK/sysctl tuning, and `overclock.elf` / `S50overclock`.
- **MinArch (`minarch.elf`):** `1-Hz` Extended `Debug HUD` (`RAM`, logical `ZRAM`, `MHz`, `°C`, `V`, `THR`) and session-only `Extreme OC (1608 MHz)` with double `A/B` instability prompt.
- **Installer & Privacy:** Uses MiaUI's native `Updater.pak` (`boot: true`, `rootfs: true`, `miaui-update-plan/1`) with `-trimpath` ELFs and `@v3n0m3n0` anonymization verified across all artifacts.

See [`docs/releases/v2.0.0.md`](docs/releases/v2.0.0.md) for installation instructions and asset details.

---

## v1.1.0 (2026-12-09)

Adds **USB OTG Wi-Fi connectivity** across Quick Menu, system scripts, Linux `3.10.37` modules, and the MiaUI Web Manager, alongside all `v1.0.0` extensions (`Files`, `BIOS`, `Scraper Studio`, `Cheats Hub`, `Y INFO`, `Two-Layer Cheats Engine`).

See [`docs/releases/v1.1.0.md`](docs/releases/v1.1.0.md) for `v1.1.0` details.

---

## v1.0.0 (2026-12-08)

First public **Unofficial Update Pack** release for **MiaUI v3.0.0 (RG35XX OG)**. See [`docs/releases/v1.0.0.md`](docs/releases/v1.0.0.md).
