# Release Policy

1. **Versioning:** Semantic Versioning (`MAJOR.MINOR.PATCH`) tracked in `version.txt` for the **MiaUI v3.0.0** target base.
2. **Privacy & Packaging Gates:** Every release must pass `py -m unittest tests/test_release_pack.py -v` (verifying `miaui-update-plan/1` ordering, `zlib.crc32` archive naming, POSIX ZIP permissions/LF, Corresponding Source cleanliness, and zero local paths/secrets in binaries or git history) plus Linux `local_updater.py --headless` validation.
3. **Artifact Staging:** `tools/build_release.py` stages `MiaUI-Unofficial-Update-Pack_v<ver>.zip`, `MiaUI-RG35XX-Extensions-src_v<ver>.tar.gz`, and generates `release/SHA256SUMS.txt`.
4. **GitHub Publishing:** `tools/publish_release.py` ensures the GitHub repository exists, pushes `main` + `v<ver>` tag, and uploads all staged assets to the GitHub Release.
