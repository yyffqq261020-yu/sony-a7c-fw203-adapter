# 一代 α7C FW 2.03 中文版 · 更新与验证记录

[原作者 waisiwei17 与贡献者](https://github.com/waisiwei17/sony-a7c-open-plugin) · [FW 2.00 对照提交](https://github.com/waisiwei17/sony-a7c-open-plugin/commit/e5b4844a3a836bab29901b1e1c1f0758c4b44d85) · [安装与升级](V120_INSTALL.md) · [选装说明](V120_OPTIONAL.md)

## v1.2.0 · 回放触控、录制红框、直方图与水平仪

- **Gallery Touch v1.1.1**　回放照片可左右滑动换图、双指撑开放大。打开机身「触摸操作」，再把 **Mods → Gallery Touch → Mod Status** 设为 **ON**。机主确认 FW 2.03 已修复曝光补偿拨盘不在 0 时手势失效的问题。[上游修复记录](https://github.com/waisiwei17/sony-a7c-open-plugin/issues/27#issuecomment-8193564001)
- **取景与录制**　新增录制红框。拍照时按 DISP 切到水平仪，可同时看右下角直方图。构图裁切升级至 v1.3。
- **FW 2.03 专项**　修复 Look Picker 无法列出外置滤镜包的问题，同时更新快门音效的文件读取。相较上游四件增量，本版多更新这两个插件。
- **取景器横线**　完整包同步了上游滤镜横线修复。正常使用纯 v1.0 或 v1.1.0 的用户可按需更新底座。只更新卡上插件无需 USB，不改变机身底座。

## 安装流程更新

中英文完整包同步更新。已正常使用 v1.2.0 的用户无需重装。机身底座、插件和滤镜文件均未改动。

- AI 按原作者的 Python 命令逐步操作。单独体检须等命令正常退出、核实会话关闭，冷启动后再连接安装。Windows 手动菜单可在同一会话中继续安装。
- 电脑端在临时文件清理和 USB 关闭后记录结果。体检通过后仍须等待关闭提示。若最后一步报错，机身可能已经写入，请保留日志，勿重复安装。
- 本次安装调整仅做本地模拟，未实机复测。中英文各核对了 19 组命令和会话场景，包含断开异常、旧工作文件保护及重新接机检查。

## 英文版

[English v1.2.0](../README_EN.md) 与下方中文版共用底座和 Gallery Touch v1.1.1。英文版仅模拟验证，未在相机上测试。切换语言用十插件全量包。

## 实机与模拟范围

- **FW 2.03 机主反馈**　v1.2.0 使用正常，后续单独确认 Gallery Touch v1.1.1 对非零曝光补偿的修复有效。原 v1.1 曾出现滑动和双指均失效。未把这次反馈扩展为所有模式、镜头或安装路径均通过。前版照片和视频见 [v1.1.0 实拍](V110_PHOTOS.md)。
- **回放对照**　使用[上游实机记录](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/25#issuecomment-8193602577)的状态值 0x38410。在旧版 FW 2.03 插件模拟中复现，换成 v1.1.1 后换图、缩放和双击选项均恢复。两种环境各通过 185 个手势用例。每个带回放触控的正式包另测 42 组状态。
- **安装和退回**　正式包与实测包内 6 个底座文件、10 个默认插件和 1 个预置滤镜文件一致。对比 v1.1.0，6 个底座文件中只有 `zvc_fl4.ko` 有变化。完整安装仍会写整套底座和启动项。模拟 112 个安装器场景、144 个启动场景、8 组 Windows 菜单。原卡增量、全量与退回共 12 组，选装组合 16 组。macOS / Linux 的 USB 安装尚未实机验证。
- **外置滤镜与音效**　修正 FW 2.03 对应文件接口。模拟扫描能列出中文和英文包，预置 11 款滤镜通过解析，截断、损坏和错误文件头被拒绝。未逐一验证第三方滤镜、取景器横线、所有录制模式或音效素材。[原反馈](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/5)
- **选装**　沿用已发布的两件 FW 2.03 选装，更新核验工具与说明。此前标为待复测的录像组合与柔肤效果对照仍按原记录处理。

## 文件对照

表内是文件 SHA-256 前 12 位。以 [FW 2.03 完整摘要](../profiles/v1.2.0-fw203.json)、[原作清单](upstream/v1.2.0-zh/MANIFEST.sha256)和[各 ZIP 校验表](../artifacts/SHA256SUMS.txt)为准。上游在同一 v1.2.0 发布页更新过文件，本版使用包含 Gallery Touch v1.1.1 的更新件。

| 文件 | 原作 FW 2.00 | 本版 FW 2.03 |
| --- | --- | --- |
| `a7c_bootd.elf` | `781b743701da` | `ebd694a2a73a` |
| `a7c_preload.so` | `c8a6e3356763` | `e71bf894870f` |
| `core.bin` | `8c55dd4dcc3f` | `21814a82c4d7` |
| `mlv2.req` | `c6e6bb199dd2` | `059514339fb0` |
| `mlv2_guard` | `86b63db49c16` | `4acca7cab4b0` |
| `zvc_fl4.ko` | `926b41bee189` | `76416ea81f22` |
| `a7c_extra_11.bin` | `87cba169eec8` | `87cba169eec8` |
| `AspectCrop.mod` | `d9bcacdd3b9f` | `da331a6b992e` |
| `FocusBracket.mod` | `54cfbcd0454e` | `85f6c80f1e1d` |
| `GalleryTouch.mod` | `0dcea95de1e4` | `cb228ead22ce` |
| `HistLevel.mod` | `aa558d1ade20` | `714811110e74` |
| `LookPicker.mod` | `b5b4f0937366` | `62e1179e43a2` |
| `MenuTouchFull.mod` | `1962fdc381ca` | `11167ce6e5e8` |
| `RearLcd60fps.mod` | `b82f327d2fb9` | `810f5ef6e73b` |
| `RecTally.mod` | `2562aa1e2d24` | `7c5b56a1bab4` |
| `ScreenCal.mod` | `f21bdaacb9e7` | `dc89167911d8` |
| `ShutterSound.mod` | `a7709e37949a` | `c5692a69c5b0` |

仅限非商业用途。请保留 [NOTICE](../NOTICE) 与[完整署名](../THIRD_PARTY_NOTICES.md)。

<details>
<summary>核对下载文件的 SHA-256</summary>

- `a7c-open-plugin-v1.2.0-sd-boot-FW2.03.zip`  `24d6a8404fda662e87d54f5120d49613e00c8f4fe5a9c83e70123ca2545f9bf3`
- `a7c-open-plugin-v1.2.0-update-only-zh-FW2.03.zip`  `5ea864e6818660bed4998e056e909137566de964574d2b3f5c6bc8f86c9043be`
- `a7c-open-plugin-v1.2.0-all-mods-zh-FW2.03.zip`  `cfd989dfbefb02249613e6d40fe0c51debcfc2b85847d18709d77cb9923143b1`
- `a7c-open-plugin-v1.2.0-GalleryTouch-v1.1.1-FW2.03.zip`  `d4a5f211da89d676c21c4fbd54af0577af86b24f82dfd713a58236c57a24bc1d`
- `a7c-open-plugin-v1.2.0-optional-mods-FW2.03.zip`  `a2508c94209aa310b146a61a2a609b13b3c4dd8f0ffeda119cf1eeb983f5b3c9`

</details>
