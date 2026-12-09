# Release Notes

## v1.1.0 (2026-12-09)

Adds **USB OTG Wi-Fi connectivity** across Quick Menu, system scripts, Linux `3.10.37` modules, and the MiaUI Web Manager, alongside all `v1.0.0` extensions (`Files`, `BIOS`, `Scraper Studio`, `Cheats Hub`, `Y INFO`, `Two-Layer Cheats Engine`).

### Highlights
- **USB OTG Wi-Fi (`usbnet.sh`, `wifinet.sh`, `wifi_ui`, `#wifi`):** Manual activation in `Quick Menu -> Network -> Wi-Fi`, native SSID scan + controller OSK, bundled `3.10.37` modules (`cfg80211.ko`, `mac80211.ko`, `rfkill.ko`, `wlan_8188etv.ko`, `wlan_8723bu.ko` on `/userdata/Profile/modules/3.10.37/`), DHCP + NTP/HTTP clock sync, SSH/Web Manager access, and `#wifi` WebUI network editor.
- **Reliability Fixes:** Unlink binaries before copy to avoid `ETXTBSY`, improved logging, and automatic Web Manager restart in `net`/`wifi` modes.
- **Full Anonymization:** All repository commits, docs, and release builds stripped to `@v3n0m3n0` with `-trimpath` and automated privacy tests.

See [`docs/releases/v1.1.0.md`](docs/releases/v1.1.0.md) for installation instructions and asset details.

---

## v1.0.0 (2026-12-08)

First public **Unofficial Update Pack** release for **MiaUI v3.0.0 (RG35XX OG)** using MiaUI's native `Updater.pak` installer (`local_updater.py` + `plan.json` schema `miaui-update-plan/1`).

- **Web Manager (`miaui-web-manager`):** Open-source Go ARMv7 (`-trimpath`) server featuring Stock Files, 48-system BIOS verification, **Scraper Studio**, and **Cheats Hub**.
- **MinUI (`minui.elf`):** Lazy `.media/<stem>.txt` detection and scrollable `Y INFO` Game Details Overlay for both ROMs and `.m3u` multi-disc folders.
- **Minarch (`minarch.elf`):** Two-Layer Cheats Engine (`handler=0` core + `handler=1` per-frame RAM patcher up to 4,096 entries) and Pause Menu `Cheats` screen with `.cht.sel` variant switcher and RetroAchievements Hardcore prompt.

See [`docs/releases/v1.0.0.md`](docs/releases/v1.0.0.md) for historical `v1.0.0` details.
