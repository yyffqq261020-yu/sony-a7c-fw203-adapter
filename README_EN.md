# Sony α7C plugins · FW 2.03

[简体中文](README.md) · [AI installation](#ai-installation) · [Manual](docs/en/MANUAL_INSTALL.md) · [Switch languages](docs/en/UPGRADE_AND_FAQ.md) · [Checksums](artifacts/SHA256SUMS.txt)

**Original Sony α7C (ILCE-7C), body firmware 2.03 only.** Check MENU → Setup → Version. This independent community port is based on [waisiwei17's FW 2.00 project](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/main/README_EN.md). Never mix the two firmware packages.

> **English v1.2.0 has been verified in simulation only. It has not been tested on a camera.** The camera reports and photos in the Chinese guide cover the Chinese build.

## Before downloading

Back up the whole card. If OpenGate is installed, switch it to plain **OFF** in full-frame P stills live view before shutdown. Stop on OFF(130), a rollback message or uncertainty. OpenGate is limited to NTSC full-frame 4K 24p. Before disabling, skipping or removing Soft Skin, turn off Sony's Soft Skin Effect and verify the setting. Keep existing optional plugins separate. The English ZIPs contain core plugins only.

| Your setup | Download one file |
| --- | --- |
| First install, clean reinstall, supported v0.x or authorized boot shell update | **[Full installer](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-sd-boot-en-FW2.03.zip)** |
| Working FW 2.03 v1.0, v1.1.0 or v1.2.0 from this project, including Chinese | **[All 10 plugins](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-all-mods-en-FW2.03.zip)** · card reader only |
| Existing English v1.2.0 with all four retained files matching `RETAINED.sha256` | [Refresh 6 files](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-update-only-en-FW2.03.zip) |

**Switching language?** Use all ten plugins. You can [switch back to Chinese](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-all-mods-zh-FW2.03.zip) the same way. Only the core plugin menus change. Sony's menus, your presets and previously installed optional plugins keep their language. Use the ZIPs above for installation. GitHub's automatic source archives are snapshots of the original tag.

## AI installation

Copy the block below into your AI assistant.

```text
Help me set up English v1.2.0 for my Sony ILCE-7C FW 2.03.
Read https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/docs/en/DEPLOY_FOR_AGENT_EN.md
Confirm my OS, model, firmware, install history and existing optional plugins.
Use all ten plugins for a language switch. Guide me one step at a time.
For a full install use standalone Python commands. Never automate the Windows menu.
Ask before each change or camera operation. Check closure and wait for my cold-start confirmation before reconnecting. Stop on uncertainty.
```

[Open the full AI instructions](docs/en/DEPLOY_FOR_AGENT_EN.md)

## Installation

- **First time** · Extract the full ZIP once on the computer and read [Start here](docs/en/00-START-HERE.md). Keep the camera disconnected for offline checks and prepare the card with a reader first. For manual installation on Windows open `install_windows.bat`. On macOS/Linux use section 3 of the [manual](docs/en/MANUAL_INSTALL.md).
- **Card only** · After the shutdown and backup steps, merge the individual files inside `mods/` into the existing folder. Preserve personal files. No camera USB connection or boot update is needed. Follow [card upgrades and rollback](docs/en/UPGRADE_AND_FAQ.md).
- **Gallery Touch v1.1.1** · Enable Sony Touch Operation and set **Mods → Gallery Touch → Mod Status → ON**. Swipe between stills or spread two fingers to zoom. The plugin defaults to off.
- **USB check** · A Windows preflight can pause before the next prompt. Press Space once at the pause, wait for the menu, then choose [0] to close or [4] for an authorized installation. Wait for normal closure. Never force-quit an open session. Stop on a workspace conflict.

## What's included

| Area | Plugins |
| --- | --- |
| Photos | Look Picker · Aspect Crop · Focus Bracket · Shutter Sound |
| Screen | Menu Touch Full · Screen Cal · Rear LCD 60fps · Hist + Level |
| Video and playback | Rec Frame · Gallery Touch |

Version 1.2.0 includes the Gallery Touch EV and MR fixes, the recording frame and the histogram with level. The FW 2.03 refresh also updates external filter discovery and shutter sound file access. Existing installations can keep their current boot shell for card-only changes. The updated shell for the EVF filter issue is in the full installer.

## Tools

Open `a7c_sound_studio_en.html` from the full ZIP for the author's English Sound Studio. See [external looks](docs/en/LUT_IMPORT_GUIDE.md) for LUT import. Existing optional plugins are outside the English release. The old optional ZIP includes a Chinese-only card check. Use the [updated Windows card check](tools/verify_card_v120.py) for a complete English or Chinese card.

## Verification and credits

The six boot files, Menu Touch Full, Gallery Touch and the preset bundle match the FW 2.03 Chinese build byte for byte. The other eight modules use the author's English binaries adapted to FW 2.03. Local checks covered 112 installer scenarios, 144 modeled startups, 12 card upgrade and rollback scenarios and 185 playback tests in each of two simulated environments. These tests do not establish on-camera compatibility, USB driver behavior or shooting performance.

[Package records](profiles/v1.2.0-fw203-en.json) · [Original English manifest](docs/upstream/v1.2.0-en/MANIFEST.sha256) · [Report an issue](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/new)

Original project by [waisiwei17 and contributors](https://github.com/waisiwei17/sony-a7c-open-plugin), including English UI, Sound Studio and Gallery Touch contributions from [reproducepark](https://github.com/reproducepark). FW 2.03 port by [yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter). See the [FW 2.03 reference](https://github.com/tinthien7918/sony-a7c-lut-and-menu) and [third-party acknowledgements](THIRD_PARTY_NOTICES.md).

Noncommercial use only. Keep attribution and the [license](LICENSE) and [notices](NOTICE). This independent project is unaffiliated with Sony.
