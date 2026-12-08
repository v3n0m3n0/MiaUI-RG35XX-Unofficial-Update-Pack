# Release Notes

## v1.0.0 (2026-12-08)

First public **Unofficial Update Pack** release for **MiaUI v3.0.0 (RG35XX OG)** using MiaUI's native `Updater.pak` installer (`local_updater.py` + `plan.json` schema `miaui-update-plan/1`).

### Highlights
- **Web Manager (`miaui-web-manager`):** Replaced closed stock binary with an open-source Go ARMv7 (`-trimpath`) server featuring Stock Files, 48-system BIOS verification, **Scraper Studio** (Libretro `git/trees`, Mix Composite, `bg.png`, ArcadeDB, English Wikipedia descriptions, Batch Auto-Scrape), and **Cheats Hub** (1-Click/Batch Libretro `.cht` fetch, Core & RAM code editor, `.cht.sel` variant sync, bulk `.cht`/`.zip` upload).
- **MinUI (`minui.elf`):** Added lazy `.media/<stem>.txt` detection and scrollable `Y INFO` Game Details Overlay (`Y`, `UP/DOWN/L1/R1`, `B BACK`, `A PLAY`) for both ROMs and `.m3u` multi-disc folders.
- **Minarch (`minarch.elf`):** Added Two-Layer Cheats Engine (`handler=0` core + `handler=1` per-frame RAM patcher up to 4,096 entries) and Pause Menu `Cheats` screen with `.cht.sel` variant switcher and RetroAchievements Hardcore prompt.
- **Rootfs Space & User-Data Safety:** Places `miaui-web-manager` in `/userdata/Profile/bin/` symlinked from `/usr/sbin/miaui-web-manager` and creates `/userdata/Cheats` while leaving ROMs, saves, BIOS, and ports untouched.

See [`docs/releases/v1.0.0.md`](docs/releases/v1.0.0.md) for installation instructions and asset details.
