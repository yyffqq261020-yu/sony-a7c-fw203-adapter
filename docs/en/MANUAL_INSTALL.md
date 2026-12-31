# Install, update or remove the FW 2.03 boot shell

Read [Start here](00-START-HERE.md) first. This English package has no camera test results. **Changing plugin language on a working v1.x installation?** Use the [card-only steps](UPGRADE_AND_FAQ.md) and stop there.

## 1. Prepare

Confirm **MENU → Setup → Version → ILCE-7C, Ver. 2.03** on the original α7C. Use a fully charged battery, a reliable data cable, a card reader and Python 3.10 or later. Do not use files from the original FW 2.00 release. Stop for unknown installed software, a boot guard or any uncertainty about the last USB session.

Extract once into a new folder on the computer. Verify `a7c-open-plugin-v1.2.0-sd-boot-en-FW2.03.zip` against [the release checksums](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/SHA256SUMS.txt) and check PACKAGE.sha256 before running files. MANIFEST.sha256 covers the 17 runtime files. The upstream copy is retained for attribution only.

Follow the optional plugin precautions in Start here. After card activity stops, turn the camera off, wait for the light to go out and remove the battery for at least 30 seconds. Back up the entire card with a reader, check it is readable and keep your previous installer. Never format the card as part of this procedure.

For AI-guided work, use the [standalone commands](DEPLOY_FOR_AGENT_EN.md). Never use both paths together.

## 2. Windows

1. Leave the camera unplugged. Open `install_windows.bat`. First use creates a Python environment and downloads dependencies. Choose **[1]**. Expect a local manifest pass for 6 boot files (74148 B) and 11 SD files (226952 B), then the offline transport check.
2. With the reader attached, choose **[2]** and confirm the correct SD drive letter. This writes ten files in `mods/` and `ZVC/a7c_extra_11.bin`, replacing namesakes. Check the readback, safely eject and reinstall the card and battery while the camera is off.
3. Turn Bluetooth on, Airplane Mode off and choose USB Connection → Mass Storage. Connect the camera, keep it powered and choose **[3]**. USB checks and status queries temporarily write three helper files. Normal closure removes them. Wait for `Preflight PASS: ILCE-7C FW 2.03`.
4. **Stay in the same window.** At the pause prompt press Space once. Wait for `Enter choice [0-6]`. For a check only, enter **0** and wait for `[PASS] check-only complete.` and `USB session closed`, then cold start and finish. To install, choose **[4]** in that same session and type **YES** yourself only if you agree to replace the six boot files and the project's startup entry. A card backup alone cannot reverse that write.
5. Confirm readback, `[PASS] install complete.` and `USB session closed`. Follow the cold-start procedure below.

### Windows driver prompts

Use [Zadig](https://zadig.akeo.ie/) only when diagnostics identify a missing binding. Run as administrator and enable Options → List All Devices. Check the USB ID on each appearance. Mass Storage is `054C:0D29` and service mode is `054C:0336`. Choose **libusb-win32** only for the matching camera ID. An existing `libusb0` binding is already correct. Leave other devices alone. The binding changes how Windows accesses the camera, so use a card reader for storage.

Once the first binding is ready, use [3] to reach the service device. Keep the camera connected. Confirm the second ID and the actual diagnostics before changing its driver. If the check has returned to the disconnected menu with a missing driver, repeat [3] after that binding is ready. A dark screen or timeout alone cannot establish success. Stop if a session is open or uncertain, existing workspace files are reported, or a conflict is detected. Do not delete old files or force-close the window.

## 3. macOS and Linux

Use Python and libusb. The USB path has not been verified on FW 2.03 hardware on either platform. On macOS install libusb if needed. On Linux provide python3-venv and libusb-1.0. Run each step separately from the extracted folder. Keep the camera unplugged for the first two steps.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B deploy_a7c_sd_boot.py --mode verify-local
```

After the offline pass, replace the example path with the verified card mount point.

```sh
python -B deploy_a7c_sd_boot.py --mode prepare-sd --sd-dir "/Volumes/UNTITLED"
```

Verify the card, safely eject and reinstall it. Apply the same camera settings as Windows step 3 and connect.

```sh
python -B deploy_a7c_sd_boot.py --mode check-only --usb-backend auto
```

After `Preflight PASS: ILCE-7C FW 2.03` wait for `[PASS] check-only complete.`, `USB session closed` and exit code 0. No keys are needed. Complete the cold start below before reconnecting. Only with permission to replace the whole boot shell and startup entry, run the next command.

```sh
python -B deploy_a7c_sd_boot.py --mode install --confirm-install --usb-backend auto
```

Check the same success and closure messages as Windows step 5.

## 4. Cold start and troubleshooting

After each closed USB session, wait for I/O to stop, power off, disconnect, wait for the light to go out and take the battery out for at least 30 seconds. Reinstall it and power on. See [Start here](00-START-HERE.md) for expected behavior. On error or uncertain closure, stop, retain logs and leave the connection intact. Do not force power off, retry writes or manually delete camera files.

## 5. Status, temporary disable and uninstall

Restore optional plugin settings as described in [Start here](00-START-HERE.md) before disabling or removing them. A blank file named `A7C_OFF` on the card root skips loading after a cold start. Removing that marker restores loading after another cold start. This leaves the boot shell installed.

For status choose **[5]** or use `python -B deploy_a7c_sd_boot.py --mode status --usb-backend auto`. If the Windows session is still open, press Space at the pause prompt and choose 0 when the menu appears. Require `[PASS] status complete.` and `USB session closed` before the normal cold start.

**Uninstall clears the project's startup entry and the contents of /setting/a7c_boot/ on the camera, including the boot guard and any unknown files there.** Stop if anything is unfamiliar. It leaves the SD card intact and cannot restore an earlier boot shell. Confirm the installation and backups first. For removal only, choose **[6]** and type **YES** or, on macOS/Linux, explicitly authorize removal before running the following command, which has no second prompt. Run `python -B deploy_a7c_sd_boot.py --mode uninstall --usb-backend auto`. Require `[PASS] uninstall complete.` and normal USB closure. Cold start and confirm Mods is gone. For a later reinstall, first confirm normal operation and follow the full installation procedure.
