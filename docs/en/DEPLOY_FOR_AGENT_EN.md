# AI guide · Sony α7C FW 2.03 English v1.2.0

Start with [the owner guide](00-START-HERE.md), [card upgrades](UPGRADE_AND_FAQ.md) and [the manual](MANUAL_INSTALL.md). Explain one step at a time, wait for the actual result and speak the owner's language. This English build has no camera validation. Never claim the English version was tested on hardware.

1. Confirm original ILCE-7C, Ver. 2.03, OS, prior installation and optional plugins. Never rely on the firmware number or menu count to identify the installed kit. Stop for uncertain history, unknown files, mixed builds, startup protection, existing workspace files or a previous interrupted connection. Do not remove any guards or old workspace files.
2. Follow the OpenGate and Soft Skin precautions in the owner guide before shutdown. Confirm a readable full backup and the exact target. Ask separately before changing drivers, writing the card, connecting for USB checks, installing or removing anything. The owner must type any confirmation personally.
3. Working FW 2.03 project v1.0, v1.1.0 or v1.2.0 changing to English uses **all ten** files on the card. Do not suggest a single Gallery Touch replacement or the incremental ZIP for a language change. Verify the copies and stop after the card-only steps unless the owner requests the v1.2.0 boot update.

## Full installation

Use the original Python commands below for AI-guided work. Run one step at a time and wait for the result. Never drive a batch file, send queued keys or kill a waiting process on timeout. If the Windows menu already shows `USB session open`, let the owner finish in that window as described in [the manual](MANUAL_INSTALL.md). Never open another connection. If you cannot wait for completion, guide the owner in a local terminal.

Explain the effects. Ask separately before changing drivers, writing the card, checking USB, requesting status, installing or uninstalling. Never supply the owner's confirmation.

### 1. Check the kit

Keep the camera unplugged. Check the ZIP against [the release checksums](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/SHA256SUMS.txt). Extract once into a new local folder and verify all names and hashes in `PACKAGE.sha256`. Work in that folder. Confirm the battery charge and cable. Never mix kits or use FW 2.00 files.

### 2. Prepare Python and verify locally

Use Python 3.10 or newer. Get approval before installing dependencies. Windows commands follow. On macOS/Linux ensure libusb is available, create the environment with `python3 -m venv .venv` and replace `.\.venv\Scripts\python.exe` below with `.venv/bin/python`. These platforms have no FW 2.03 hardware validation.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B deploy_a7c_sd_boot.py --mode verify-local
```

Verify 6 boot files and 11 card files in `MANIFEST.sha256` and require `[PASS] Offline payload SHA-256 + Python USB transport check succeeded`.

### 3. Prepare the card with a reader

Wait for idle I/O, power off, wait for the light to go out and remove the battery for at least 30 seconds. Back up the full card, verify the backup and retain the previous installer. Check the target and explain that matching files will be overwritten. Stop for custom file conflicts. Replace `<SD_ROOT>` with the confirmed card root. On Windows use the verified drive letter followed by `:/`. Never use the placeholder literally or format the card.

```powershell
.\.venv\Scripts\python.exe -B deploy_a7c_sd_boot.py --mode prepare-sd --sd-dir "<SD_ROOT>"
```

Require `[PASS] SD card prepared` and verify the ten plugins and `ZVC/a7c_extra_11.bin` by readback. Keep other files. Safely eject and reinstall the card and battery while powered off.

### 4. Run a standalone USB check

Power on with Bluetooth on, Airplane Mode off and USB Mass Storage selected. Connect with approval. Both check and status temporarily write three helper files and remove them on normal exit. On Windows follow the manual for driver changes only after confirming diagnostics, matching camera IDs and separate consent.

```powershell
.\.venv\Scripts\python.exe -B deploy_a7c_sd_boot.py --mode check-only --usb-backend auto
```

After `Preflight PASS: ILCE-7C FW 2.03`, wait for `[PASS] check-only complete.` and `USB session closed`. No keypress is needed. If the owner only requested a check, cold start as described below and finish.

**After each standalone USB command** require exit code 0, the operation's `[PASS]` and `USB session closed`. In the newly created `sd_boot_logs/usb-*/a7c-transport-status.json` require both `usb_session_closed` and `loader_files_removed` to be `true` and `error` to be `null`. A `false` closure flag means normal completion was not confirmed. An earlier log, a dark LCD or a preflight message alone cannot establish closure.

**Cold start after confirmed success.** Wait for idle I/O, power off, disconnect, wait for the light to go out and remove the battery for at least 30 seconds. Reinsert and power on. Wait for the owner's confirmation before reconnecting. The software cannot detect this physical step.

### 5. Install or upgrade in place

Reconfirm the same camera, settings and backup. This replaces six boot files and the project's startup entry. Changing cards cannot undo it. Only after the owner personally confirms this specific write with `YES`, reconnect and run the command. The new session repeats the device checks.

```powershell
.\.venv\Scripts\python.exe -B deploy_a7c_sd_boot.py --mode install --confirm-install --usb-backend auto
```

### 6. Verify

Confirm readback, `[PASS] install complete.` and the closure checks in step 4. Cold start as in step 4, wait 10–20 seconds and follow [the owner checks](00-START-HERE.md). Record only observed results.

### 7. Only on a separate request

For status, require separate permission, `[PASS] status complete.`, confirmed closure and a cold start as in step 4.

```powershell
.\.venv\Scripts\python.exe -B deploy_a7c_sd_boot.py --mode status --usb-backend auto
```

Removal erases the project's startup entry and all of `/setting/a7c_boot/` including any guard or unknown files there. It retains SD files and cannot restore older versions. Check backups and optional settings first. Stop for unknown files or active protection. **This command has no further prompt. Require the owner's separate explicit `YES` to uninstall.** Never uninstall to diagnose a connection.

```powershell
.\.venv\Scripts\python.exe -B deploy_a7c_sd_boot.py --mode uninstall --usb-backend auto
```

Require `[PASS] uninstall complete.`, confirmed closure and a cold start. Confirm normal operation and that Mods is gone before a new installation.

On `Existing loader workspace`, conflicts, errors, interruptions, missing receipts or uncertain results, stop and retain files and logs. The camera may already have received changes when a late error occurs. Do not delete helpers, disconnect, force power off, retry writes or roll back automatically. Share only redacted diagnostics.

Original project by [waisiwei17 and contributors](https://github.com/waisiwei17/sony-a7c-open-plugin). FW 2.03 adaptation by yyffqq261020-yu. Noncommercial use only.

## Download checksums

- `a7c-open-plugin-v1.2.0-sd-boot-en-FW2.03.zip`  `5e566b333d84018747a34f5671ebab86a1785760ce829b255eca7e18ffbbb9de`
- `a7c-open-plugin-v1.2.0-all-mods-en-FW2.03.zip`  `3e6af23deadccd587a705a1ddbd8425df9a8577be8940215649ad5db3d88431a`
- `a7c-open-plugin-v1.2.0-update-only-en-FW2.03.zip`  `2fcfcb6dd07f7e1cbbec2e15dbe73b4fad1e3b6e78b162942c6b45c7c61ecf33`
