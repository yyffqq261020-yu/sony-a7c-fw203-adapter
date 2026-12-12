# Sony α7C 一代 FW 2.03 插件移植版（基于 v0.5.0）

**主项目：[waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)。** 插件、功能设计和 v0.5.0 发布包由原作者及贡献者制作。本仓库借鉴 [tinthien7918 的 2.03 移植研究](https://github.com/tinthien7918/sony-a7c-lut-and-menu)，将主项目的 SD 启动版适配到一代 `ILCE-7C` 原厂固件 **`Ver. 2.03`**（内部版本 `39119_08.2026013101`），并提供按固定上游文件重新生成成品的一键适配工具。

![一代 ILCE-7C FW 2.03 上运行 ScreenCal 修正版的实机照片](docs/images/v050-fw203-screen-cal-real-test.jpg)

*实机图：本次修正后的屏幕校色预设面板。测试者提供。*

## 当前测试状态

这次测试使用**此前已安装本仓库 v0.4.0 底座的同一台 2.03 相机**，只向 SD 卡新增修正版 `ScreenCal.mod`。首次和第二次打开、切换一个预设、背屏与 EVF 切换、拍照回放、原有插件共存，以及取电池后的冷启动复查均正常。电脑端确认新模块写入回读哈希匹配，旧九件没有变化。[查看分步实机记录](docs/V050_HARDWARE_VALIDATION.md)。

**v0.5.0 完整包从未安装过插件的机身上首次安装，尚未实机测试。** 所有预设、自定义参数、JPG/RAW 输出色彩文件对照及长期稳定性也未完成验证。相机回放中能看到照片，只证明文件保存成功。

另有一位群友反馈在**另一台机身成功刷入 v0.4.0 / FW 2.03 适配版**，并提供 Mods、Aspect Crop、Look Picker 照片。[查看三张并排实机图与证据范围](docs/V040_SECOND_CAMERA.md)。因此 v0.4.0 有多机反馈；这不增加 v0.5.0 ScreenCal 的测试机身数。

**独立可选柔肤候选：** 在上述已运行 v0.5.0 的同一台机身上，只新增 `SoftSkinMenu.mod` 后，原五模块、柔肤菜单重复进入、柔肤开/关后的 JPEG 保存回放和断电冷启动均正常。**没有模特，未对同场景人脸 JPEG 做效果对照。** 这是单机短测，不增加受测机身数；柔肤候选不进入默认五模块包。[查看实测记录与边界](docs/SOFTSKIN_FW203_TEST_RECORD.md)。

## 功能与预览

以下功能来自[原项目 v0.5.0 发布说明](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.5.0)。本次移植的实测范围以上一节为准。

| 模块 | 上游功能 |
| --- | --- |
| `ScreenCal.mod` | 5 档背屏校色预设、冷暖/绿品/饱和/反差微调、原屏 A/B 对比、LCD/EVF 切换。v0.5.0 新增。 |
| `LookPicker.mod` | 18 档机内外观与 11 档扩展滤镜，支持微调及 SD 卡 `/ZVC/` 导入。 |
| `AspectCrop.mod` | 9 档构图比例，包括 `65:24` XPan；可选机内 JPEG 裁切。 |
| `ShutterSound.mod` | 内置音色、音量调节和 SD 卡自定义音效。 |
| `MenuTouchFull.mod` | 原生菜单和 Fn 页触控。 |

**可选实验模块：** 原项目 v0.5.0 的 [SoftSkinMenu.mod（社区 PR #5，@reproducepark）](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/5) 是独立可选项。本仓库现提供[FW 2.03 独立候选及分阶段说明](docs/SOFTSKIN_FW203_OPTIONAL.md)，**不在默认五模块包内**。原项目 FW 2.00 模块不能直接用于 FW 2.03。此模块显示原厂柔肤菜单；等级可能保存在机身设置中，移除前必须先设回「关」。

<details>
<summary>查看一张原项目 Look Picker 色彩对比图</summary>

![原项目 v0.5.0 Look Picker 索尼创意外观 01–08 对比](docs/images/upstream-lookpicker-01-08-sony.jpg)

图片来自 [waisiwei17 原项目 v0.5.0](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.5.0/docs/assets/color_compare_01_08_sony.jpg)，展示原项目的 Look Picker 效果，**不是这次 FW 2.03 的实机验收图**。更多预览与完整功能说明请到[主项目](https://github.com/waisiwei17/sony-a7c-open-plugin)。

</details>

## 下载与安装

先核对机身为**一代 `ILCE-7C`，屏幕显示 `Ver. 2.03`**。以下文件只适用于此机型与固件；不要把原项目面向 `Ver. 2.00` 的安装器或 `new-mods-only.zip` 直接用于 2.03。各 ZIP 的完整哈希见 [SHA256SUMS.txt](artifacts/SHA256SUMS.txt)。

| 现有状态 | 使用文件 | 已验证范围 |
| --- | --- | --- |
| 已安装本仓库 v0.4.0 / FW2.03 底座 | [ScreenCal 单模块包](artifacts/A7C-v0.5.0-FW2.03-ScreenCal-SC001-Short-Tested.zip) | 同一台已安装底座的机身短测通过；先备份并核对原九件，只新增 `mods/ScreenCal.mod`。 |
| 从未安装本仓库底座 | [v0.5.0 完整运行包](artifacts/A7C-v0.5.0-FW2.03-Runtime-SC001-Candidate.zip) | 12 件目标组件及 SD 卡 10 件布局通过离线校验；**首次整包实机安装未测试**。 |
| 已运行本仓库 v0.5.0 / FW2.03，想单独试柔肤 | [独立 SoftSkinMenu 候选包](artifacts/A7C-v0.5.0-FW2.03-Optional-SoftSkinMenu-Candidate.zip) | 同一台既有底座机身的菜单与拍照短测通过；影像效果对照未做。先按[单独试用步骤](docs/SOFTSKIN_FW203_OPTIONAL.md)备份并核对原 10 件，只新增 `mods/SoftSkinMenu.mod`。 |

**现有 v0.4.0 用户快速升级：** [按六步操作](docs/V050_UPGRADE_FROM_V040.md)。先确认卡上是已修正音效的 SS-001 底座并备份；只新增修正版 `mods/ScreenCal.mod`，无需重装机身引导。旧 `Runtime-Experimental` 包的音效曾导致死机，仅加 ScreenCal 不会修复旧问题。

修正版 `ScreenCal.mod` 的 SHA-256 为 `a0ba0775114c5fb183d748015bf546b7361d10b8ea8a3b1d4766e44e003534e6`。解压完整包到 `output/v0.5.0-fw203-sc001-validated/` 后，可先运行：

```powershell
python install_fw203.py --mode verify-local --package output/v0.5.0-fw203-sc001-validated --profile profiles/v0.5.0-fw203.json
```

后续按[本仓库 FW2.03 安装说明](docs/INSTALLER.md)做驱动、机型/版本检查、备份、逐件回读及分阶段验收。需要 AI 帮忙时，把[新版 Codex 安装指令](docs/AI_INSTALL_V050.md)发给有本地文件和读卡器操作能力的 Codex。

可选柔肤模块只走 SD 单文件路径；需要 AI 协助时使用[专门的试用指令](docs/AI_SOFTSKIN_FW203.md)，不要把它当作 v0.5.0 首次安装器。

## SC-001 修正与一键适配

首版移植的 `ScreenCal.mod` 在这台机身首次点击时闪屏重启。原因是旧固件中两个函数的地址差值被用于计算面板构造函数，到了 2.03 却指向错误代码。修正版改从已经重定位的函数地址计算；旧、新指令在 ARM 局部仿真中分别得到错误和正确目标，同机实测没有再出现该重启。[查看根因与回退记录](docs/V050_ADAPTATION.md)。

**首版故障模块 SHA-256：** `017788269d421af0e91dad513616179bec7ecabe7169b85162362dda4c423a0b`。旧候选 ZIP 已隔离，不要安装。v0.4.0 历史成品与音效修正记录见[已知问题](KNOWN_ISSUES.md)。

如需从上游固定的完整 `sd-boot.zip` 重新生成移植包，可用 Windows `ONE_CLICK_ADAPT.cmd`，或指定 `profiles/v0.5.0-fw203.json` 运行 `adapter.py`。工具先核对上游组件哈希，再生成本地文件和报告；后续上游版本有二进制变化时会停止，需重新审核规则。[来源与固定哈希](SOURCES.json)、[适配细节](docs/V050_ADAPTATION.md)。

## 非商业使用、致谢与风险

**严格非商业用途。严禁任何收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。** 保留原项目的 [LICENSE](LICENSE)、[NOTICE](NOTICE) 和 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

**转载、制作教程或再分发本移植版时，请同时注明三处来源：** 原插件与功能设计：[waisiwei17 主项目](https://github.com/waisiwei17/sony-a7c-open-plugin)；FW 2.03 移植参考：[tinthien7918 项目](https://github.com/tinthien7918/sony-a7c-lut-and-menu)；本版适配发布与维护：[yyffqq261020-yu/sony-a7c-fw203-adapter](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)。个人使用也请保留随包署名文件。另感谢 [dino2048/zv-e10-toolkit](https://github.com/dino2048/zv-e10-toolkit) 提供连接依据，以及主项目贡献者、其它上游研究者和参与实机测试的朋友；完整署名见第三方声明。

Sony 是注册商标；α7C、ILCE-7C 等名称和标识是 Sony Corporation 的商标或注册商标。本项目是独立社区移植，**与索尼公司无关，也未获索尼授权或背书**。操作前请再次核对 `Ver. 2.03`、包哈希和[安全安装步骤](docs/INSTALLER.md)；机型或固件不符时停止。

## 💬 反馈问题、Bug 与讨论组

使用本仓库 **FW 2.03 适配版**遇到问题，请优先在[本仓库 GitHub Issues](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/new)提交。建议写明机型与固件版本、使用的 v0.4.0 或 v0.5.0 包、是首次安装还是从旧版升级、出错步骤和相机现象；有日志时可一并附上。原项目本身的问题可到[waisiwei17 主项目 Issues](https://github.com/waisiwei17/sony-a7c-open-plugin/issues)反馈。

- **原项目作者 waisiwei17 的微信号：** `wxid_otx86wdj4kxe22`（添加时备注 `a7c`）。这是原作者的联系方式，**不是本移植版维护者的微信号**。
- **微信讨论群：** `a7c-open-plugin`。本移植版维护者 `yyffqq261020-yu` 也在群中；FW 2.03 适配问题仍建议在本仓库 Issues 留档。

<img src="docs/images/a7c-open-plugin-group-qr-2026-12-19.jpg" alt="a7c-open-plugin 微信讨论群二维码；图片注明 2026 年 12 月 19 日前有效" width="360">

*图片注明此二维码在 2026 年 12 月 19 日前有效；过期后请查看[原项目 README 的最新入群方式](https://github.com/waisiwei17/sony-a7c-open-plugin)，或通过本仓库 Issues 询问。*
