# Change plugin language or refresh the SD card

For verified, working **ILCE-7C FW 2.03** installations from yyffqq261020-yu only. This English build has been checked offline only. First installation or v0.x needs the [full installer](MANUAL_INSTALL.md).

**Before powering down** check for plain `OFF` in OpenGate in full-frame P stills live view. Stop on a rollback warning, `OFF(130)` or uncertainty. Before skipping, disabling or removing Soft Skin, turn Sony's Soft Skin Effect off and verify the setting after reopening the menu. Preserve existing optional plugins. Neither is included in the core packages.

## Working pure v1.0, v1.1.0 or v1.2.0

1. Use **all ten files** to change language. Extract the English all-mods ZIP on your computer. If you already have the full English kit, use its `sd_card_files/mods/` instead. Skip the installer. No camera USB connection is needed.
2. Wait for I/O to finish, power off, wait for the light to go out and remove the battery for at least 30 seconds. Use a reader. Make a complete, verified backup of the original card. Stop for unknown files, a mixed installation, a skip marker or startup protection.
3. Confirm the card and merge just the ten .mod files into the existing `mods/` at the card root. On macOS select the files inside the folder. Never replace the whole directory. Preserve optional files, `a7c_boot/`, `ZVC/`, `SOUNDS/` and all media. Avoid nested folders such as `mods/mods/`.
4. Verify the copies against SHA256SUMS.txt in the all-mods ZIP or MANIFEST.sha256 in the full kit. Safely eject, reinstall card and battery and power on. Wait 10–20 seconds for MENU → Mods. Gallery Touch v1.1.1 starts off. Enable Touch Operation and Gallery Touch → Mod Status for gestures.

Use the ten Chinese files from this project's matching v1.2.0 release to switch back. For an exact rollback after a card-only update, use the verified backup to restore only the files you replaced and remove only the new ones you added. Keep new photos and personal files.

## Update-only ZIP

This project's first English release has no earlier public English v1.1.0. For a Chinese card use all ten. The six-file ZIP is only for an otherwise matching English card. Check the four retained files against RETAINED.sha256 before copying. On mismatch or absence use all ten. This package adds the FW 2.03 external Looks and Shutter Sound fixes to the four files in the author's English update.

## Boot shell and external files

A card-only change keeps the installed boot shell. Owners of v1.0 or v1.1.0 who also want the newer EVF filter fix can separately choose [full installation](MANUAL_INSTALL.md). It overwrites the entire boot shell. Keep your original installer and backup. If Mods does not appear, check Bluetooth, Airplane Mode, the card root and skip markers. Do not keep reinstalling.

Look Picker reads [filter bundles](LUT_IMPORT_GUIDE.md). Use [English Sound Studio](../../README_EN.md#tools) locally for custom shutter sounds. Existing filter and sound filenames, embedded look names and optional plugin labels keep their original language.

## After USB preflight

In the manual Windows menu, `USB session open` means the connection is still active. At the pause prompt press Space once, wait for `Enter choice [0-6]` and choose 0 to finish checking or 4 to install with approval. A standalone `check-only` command requires no keys. Wait for `[PASS] check-only complete.` and `USB session closed`. Follow the [cold-start steps](MANUAL_INSTALL.md) before reconnecting.

On `Existing loader workspace`, stop. Keep existing files and share only redacted diagnostics. Avoid deleting files, uninstalling or retrying the connection.
