# Prebuilt Unofficial Update Pack (`v2.0.0`)

This directory contains the release artifacts for **MiaUI RG35XX Unofficial Update Pack (`v2.0.0`)** targeting **MiaUI v3.0.0** on the **Anbernic RG35XX (OG)**, together with the GPL-3.0 Corresponding Source archive and SHA-256 checksums.

---

## Package Contents

| File | Target | Description |
|---|---|---|
| `MiaUI-Unofficial-Update-Pack_v2.0.0.zip` | RG35XX `/userdata/Tools/` | Extractable `Updater.pak` (`launch.sh`, official `local_updater.py`, CRC32-verified `update_<crc32>.tar.gz` with production `HZ=100` `boot:/uImage`, ELFs, hotplug/ZRAM/Wi-Fi scripts, and `3.10.37` USB & Wi-Fi `.ko` modules). |
| `MiaUI-RG35XX-Extensions-src_v2.0.0.tar.gz` | Reference / Build | GPL-3.0 Corresponding Source (`miaui-extensions-v2.0.0.patch` + modified `skeleton/`, `src/`, `tests/`, `tools/`). |
| `SHA256SUMS.txt` | Integrity Check | SHA-256 cryptographic checksums for all release assets. |

---

## Installation on RG35XX

1. Unzip `MiaUI-Unofficial-Update-Pack_v2.0.0.zip`.
2. Copy the `Updater.pak` folder to the `Tools` folder on your RG35XX SD card.
3. Press `MENU`, open **Tools** (the wrench icon), and launch **Updater**.
4. Confirm the update prompt. Your saves, ROMs, and BIOS files are never touched, and no installed port is ever deleted.

## Checksum Verification

```bash
sha256sum -c SHA256SUMS.txt
```
