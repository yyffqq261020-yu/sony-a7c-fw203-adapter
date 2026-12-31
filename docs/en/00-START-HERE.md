# Sony α7C · English plugin menus · v1.2.0

**Original ILCE-7C, body firmware 2.03 only.** This English build was checked in simulation. It has not been tested on a camera. It changes the plugin language. Sony's own menu language stays as set on the camera.

## Choose the shortest route

| What you have | What to do |
| --- | --- |
| Working Chinese v1.2.0, pure v1.0 or v1.1.0 from this FW 2.03 project | Use the ten English files in `sd_card_files/mods/` or the English all-mods ZIP. Follow the [card-only guide](UPGRADE_AND_FAQ.md). No camera USB connection. |
| Never installed, or fully uninstalled with normal startup | Use the [full installation](MANUAL_INSTALL.md). |
| Verified working v0.5.0, v0.5.1 or v0.4.0 SS001 from this project | Use the full installation to update in place. Keep the old card and installer. |
| Uncertain version, boot protection, conflicting tools or earlier failed install | Stop. Keep the logs and existing files. Confirm the history before proceeding. |

## Before shutdown or card changes

If OpenGate is installed, check for plain `OFF` in full-frame P stills live view. Stop on `OFF(130)`, rollback or an unknown state. Never start recording to test an uncertain state. If removing, skipping or disabling Soft Skin, first set Sony's Soft Skin Effect to Off, exit the menu and confirm that it stayed Off. Back up the whole card to the computer and verify the backup.

## Ask an AI assistant

> Read DEPLOY_FOR_AGENT_EN.md here. Check my OS, model, firmware, installation history and optional plugins. Use card-only steps when possible. For a full install, guide me through the Python commands one at a time. Never drive the interactive menu. Ask separately before driver changes, card writes, USB checks, installation or removal. Verify closure and wait for my cold-start confirmation before reconnecting. Stop on errors.

## After a cold start

Wait 10–20 seconds. Open MENU → Mods. Expect ten core items plus any retained optional plugins. Gallery Touch v1.1.1 starts off. For gestures, enable Sony Touch Operation and set **Mods → Gallery Touch → Mod Status → ON**. Try swiping between ordinary still photos and spreading two fingers to zoom.

[External filters](LUT_IMPORT_GUIDE.md) · [English Sound Studio](../../README_EN.md#tools) · [Original project by waisiwei17 and contributors](https://github.com/waisiwei17/sony-a7c-open-plugin) · [FW 2.03 community port by yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)

Independent community project for noncommercial use. Keep the original credits and notices. See LICENSE, NOTICE and THIRD_PARTY_NOTICES.md.
