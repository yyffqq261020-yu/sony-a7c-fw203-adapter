# Sony α7C 一代 · FW 2.03 插件适配版

将 **[waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)** 的五个默认插件移植到一代 **ILCE-7C · Ver. 2.03**。原作者的发行包面向 FW 2.00，两版文件不能混用。柔肤菜单另有独立候选包。

**v0.5.1 可以直接安装。** 首次安装选完整包。已装本仓库 v0.4.0 音效修正版或 v0.5.0，只需更新 SD 卡。已有 v0.5.1 的用户无需重复操作。

[让 Codex 帮我选版本](docs/AI_V051.md) · [首次安装指南](docs/V051_INSTALL.md) · [文件校验](artifacts/SHA256SUMS.txt) · [实机反馈](docs/V051_HARDWARE_VALIDATION.md)

## 按你现在的版本选择

| 你的相机 | 对应下载 | 怎么安装 | 验证情况 |
| --- | --- | --- | --- |
| **从未安装或已确认完整卸载** | [下载仓库，含首装包和安装器](https://codeload.github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/zip/refs/heads/main) | [直接安装 v0.5.1](docs/V051_INSTALL.md) · [单独下载运行包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/heads/main/artifacts/A7C-v0.5.1-FW2.03-Runtime.zip) | **首装实机验证通过** |
| **v0.4.0 音效修正版** | [v0.4.0 直升包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/heads/main/artifacts/A7C-v0.5.1-FW2.03-From-v0.4.0.zip) | [替换触控，新增校色](docs/V051_FROM_V040.md) | **直升实机验证通过** |
| **v0.5.0** | [v0.5.1 双插件升级包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/heads/main/artifacts/A7C-v0.5.1-FW2.03-Update-Only.zip) | [替换触控和校色](docs/V051_UPGRADE.md) · [回退到 v0.5.0](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/heads/main/artifacts/A7C-v0.5.1-FW2.03-Rollback-to-v0.5.0.zip) | **11 项实机检查通过** |
| **v0.5.1** | 无需下载 | 保留当前版本 | 可进行[开机检查](docs/V051_UPGRADE.md#开机检查) |

**装过其他项目的插件底座？** 先备份，按原项目说明完整卸载。**确认机身恢复原厂运行状态后，再按[首次安装指南](docs/V051_INSTALL.md)预检。**清空 SD 卡或重置菜单不能代替卸载，请勿自行重刷固件。

**版本不明、文件混装或用过旧音效故障版？** 不要直接覆盖。先让 Codex 只读检查 SD 卡，再看[旧插件怎么处理](KNOWN_ISSUES.md#旧插件怎么处理)。空卡不能证明机身从未安装。

> - **冷启动**　开机后等 **20–30 秒** 再按 `MENU`。没看到 `Mods` 时，退回拍摄界面，稍等再进。
> - **首次安装时连接 USB**　装好驱动后相机可能提示「请检查所连接的设备」。电脑端识别和预检都正常时可继续。已有本仓库底座的 SD 卡升级无需连接相机 USB。

### 直接复制给 Codex

```text
请按 https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter 的 README.md 和 docs/AI_V051.md 协助我安装或升级 v0.5.1。
先确认一代 ILCE-7C、Ver. 2.03 和安装经历，使用仓库的 inspect_sd.py 只读核对 SD 卡，帮我选包。装过其他项目、版本不明、混装或旧音效故障时先停，按 KNOWN_ISSUES.md 核实恢复条件，不自动卸载、清卡或刷固件。
确认无插件底座且满足首装条件后用 v0.5.1 完整包。本仓库 v0.4.0 音效修正版和 v0.5.0 各用对应升级包，已是 v0.5.1 就不重复安装。
校验文件、明确风险和回退方法，经我确认后备份，分阶段写入和读回。异常即停。不要混用 FW 2.00 文件，不自动安装可选柔肤。
```

如需分步安装，也可以[从零安装 v0.5.0](docs/AI_INSTALL_V050.md) 或[从 v0.4.0 升至 v0.5.0](docs/V050_UPGRADE_FROM_V040.md)，再[升级到 v0.5.1](docs/V051_UPGRADE.md)。

## v0.5.1 更新了什么

从 v0.4.0 音效修正版或 v0.5.0 直升都只改两个插件，保留底座和其他文件。两版卡上的旧文件不同，请使用上表对应的包和回退说明。

| 本次更新 | 新版本 | 使用时能看到的变化 |
| --- | --- | --- |
| **屏幕校色** · `ScreenCal.mod` | **2.2.3** | 修正偏绿、偏粉，新增 sRGB D65 预设和 RGB、亮度调节，可按住滑条连续拖动。 |
| **菜单触控** · `MenuTouchFull.mod` | **3.5.4** | 修复翻页后选项跳回第一项和 Fn 最右列难以点中的问题，改进滑动、拍摄参数列表和确认弹窗触控。 |

**首次安装、从 v0.4.0 音效修正版直升、从 v0.5.0 升级均已通过实机验证。** 其中，从 v0.5.0 升级的机主反馈 11 项检查全部通过，包括背屏与 EVF 切换、照片保存回放及两次冷启动。[查看测试汇总](docs/V051_HARDWARE_VALIDATION.md) · [v0.5.0 升级与回退](docs/V051_UPGRADE.md) · [原作者 v0.5.1 完整说明](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.5.1)

<details>
<summary><strong>屏幕校色 2.2.3</strong>　预设、八轴微调和取景器切换</summary>

- 上游修正了色彩矩阵的排列方式，改善调节饱和度时的偏色。默认预设为「01 sRGB 标准」，另有 sRGB 柔和、通透自然、户外强光，可随时切换原屏 A/B 对照。
- 「微调」可调冷暖、绿品、饱和度和反差。「RGB」页可分别调红、绿、蓝和亮度，共八轴。灰色半透明侧栏支持按住滑条左右拖动。
- 按原作者设计，校色默认仅作用于背屏，切到 EVF 恢复原显示。屏幕校色只调节屏幕观感，不改变 JPG / RAW 的照片色彩。机内滤镜请使用 Look Picker。

</details>

<details>
<summary><strong>菜单触控 3.5.4</strong>　菜单翻页、Fn 和确认弹窗</summary>

- 点击页签、页点或左右滑动后，右侧显示和二级菜单的高亮项跟随当前设置，避免 JPEG 被误显示为 RAW。修正第一组选项第 4 页及空「我的菜单」的滑页问题。
- Fn 十二格的最右上、最右下触控区域得到修正，底部选择条支持横滑或点按。拍摄与 Fn 左侧的 ISO、白平衡、对焦等参数列表可拖动、切换和点选。
- 确认及警告弹窗支持触控。轻点未选中的选项会先高亮，再点已高亮项才会确认。谨慎处理删除、格式化等不可撤销操作。

</details>

## 原项目与适配版的功能对照

功能设计来自 [waisiwei17 的原项目](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.5.1/README.md)。下表列出本仓库 v0.5.1 的 **FW 2.03** 文件。五个默认插件中，构图、滤镜和快门音效沿用 v0.5.0。

| 插件 | 版本 / 本版大小 | 功能 | 分发 |
| --- | --- | --- | --- |
| `ScreenCal.mod` | v2.2.3 / 16.1 KiB | 背屏校色、sRGB 预设、八轴微调和原屏 A/B | 默认 · 本次更新 |
| `MenuTouchFull.mod` | v3.5.4 / 11.3 KiB | 原生菜单触控、翻页、Fn 十二格和弹窗 | 默认 · 本次更新 |
| `LookPicker.mod` | v2.2.3 / 61.6 KiB | 机内创意外观、胶片模拟、六轴微调和 SD 卡扩展滤镜 | 默认 |
| `AspectCrop.mod` | v1.0 / 23.8 KiB | 九种构图比例、遮幅和可选 JPEG 裁切，输出到 `SD:/CROP/` | 默认 |
| `ShutterSound.mod` | v2.1 / 13.4 KiB | 三种内置音色、音量调节和 SD 卡自定义快门音效 | 默认 |
| `SoftSkinMenu.mod` | 社区 PR #5 / 304 B | 显示原厂柔肤效果菜单，用于静态 JPEG | [独立可选候选](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/heads/main/artifacts/A7C-v0.5.0-FW2.03-Optional-SoftSkinMenu-Candidate.zip) |

柔肤功能来自 [@reproducepark 的 PR #5](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/5)。本次升级保留已安装的柔肤模块。此前的柔肤测试基于 v0.5.0，移除前务必将柔肤设为「关」。[风险与回退说明](docs/SOFTSKIN_FW203_OPTIONAL.md) · [柔肤专用 AI 指令](docs/AI_SOFTSKIN_FW203.md)

## 实机画面与验证范围

**[v0.5.1 实机验证记录](docs/V051_HARDWARE_VALIDATION.md)**　含从 v0.5.0 升级的 11 项检查与截图。下图是 v0.5.0 的校色界面，供对照。

<img src="https://raw.githubusercontent.com/yyffqq261020-yu/sony-a7c-fw203-adapter/main/docs/images/v050-fw203-screen-cal-real-test.jpg" alt="v0.5.0 屏幕校色面板实拍" width="620">

*本仓库 FW 2.03 机身实拍：修正后的屏幕校色面板。v0.5.1 的界面与预设已更新。*

- **v0.4.0 / FW 2.03：** 两台机身有成功运行反馈；[第二台的三图记录](docs/V040_SECOND_CAMERA.md)。
- **v0.5.0 / FW 2.03：** 一台原先运行 v0.4.0 的机身，只新增修正版屏幕校色后，菜单、预设、LCD / EVF、照片回放、旧模块共存和冷启动短测通过；[分步记录](docs/V050_HARDWARE_VALIDATION.md)。
- **从零安装 v0.5.0：** 另有一位用户反馈，在一代 ILCE-7C、Ver. 2.03 上使用本仓库完整包首次安装后可以正常使用；见[首次安装反馈](docs/V050_FRESH_INSTALL_FEEDBACK.md)。
- **可选柔肤候选：** 同一台机身的菜单重复进入、柔肤开/关后的 JPEG 保存回放和冷启动短测正常；[记录](docs/SOFTSKIN_FW203_TEST_RECORD.md)。没有模特，尚无同场景人脸 JPEG 效果对照。

**验证范围：** 以上是实际安装与短程使用反馈；长期稳定性和全部效果仍需持续使用验证。

<details>
<summary>更多预览：原项目 Look Picker 效果图</summary>

![原项目 v0.5.0 Look Picker 索尼创意外观对比](https://raw.githubusercontent.com/yyffqq261020-yu/sony-a7c-fw203-adapter/main/docs/images/upstream-lookpicker-01-08-sony.jpg)

图片来自[waisiwei17 原项目](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.5.0/docs/assets/color_compare_01_08_sony.jpg)，展示原项目效果；更多功能与预览请查看[主项目](https://github.com/waisiwei17/sony-a7c-open-plugin)。

</details>

快门音效和屏幕校色的早期故障已修正。[历史问题与旧包识别](KNOWN_ISSUES.md) · [版本来源与校验信息](SOURCES.json)

## 非商业使用、致谢与反馈

**严格非商业用途。严禁任何收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。** 保留随包 [`LICENSE`](LICENSE)、[`NOTICE`](NOTICE) 和[第三方声明](THIRD_PARTY_NOTICES.md)。

转载、制作教程或再分发时，请注明原插件及功能设计：[waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)；FW 2.03 研究参考：[tinthien7918/sony-a7c-lut-and-menu](https://github.com/tinthien7918/sony-a7c-lut-and-menu)；本版移植与维护：[yyffqq261020-yu/sony-a7c-fw203-adapter](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)。可选柔肤模块另感谢 [@reproducepark](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/5)。也感谢 [dino2048/zv-e10-toolkit](https://github.com/dino2048/zv-e10-toolkit) 及其他上游贡献者和实机测试者；完整名单见第三方声明。

Sony / α7C / ILCE-7C 为 Sony Corporation 的商标或注册商标；本项目与索尼公司无关。操作前请严格核对机身固件 `Ver. 2.03`，遵循[安全安装说明](docs/INSTALLER.md)。

FW 2.03 适配问题请在[本仓库 Issues](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/new)反馈，写明机型固件、使用的包、安装阶段与实际现象。原项目问题请到[主项目 Issues](https://github.com/waisiwei17/sony-a7c-open-plugin/issues)。

<details>
<summary>原项目作者联系方式与讨论群</summary>

原作者 waisiwei17 微信号：`wxid_otx86wdj4kxe22`（备注 `a7c`）。这不是本移植版维护者的微信号。讨论群：`a7c-open-plugin`，移植维护者也在群中；FW 2.03 问题仍建议在本仓库 Issues 留档。

<img src="https://raw.githubusercontent.com/yyffqq261020-yu/sony-a7c-fw203-adapter/main/docs/images/a7c-open-plugin-group-qr-2026-12-19.jpg" alt="a7c-open-plugin 微信讨论群二维码，图片注明 2026 年 12 月 19 日前有效" width="300">

图片注明二维码在 2026 年 12 月 19 日前有效；过期请查看[主项目最新入群方式](https://github.com/waisiwei17/sony-a7c-open-plugin)，或在本仓库 Issues 询问。

</details>
