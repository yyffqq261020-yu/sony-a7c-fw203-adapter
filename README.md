# Sony α7C 一代 · FW 2.03 插件中文版 v1.0

基于 **[waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)** 的 [v1.0 中文版](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v1.0)，仅适用于 **一代 ILCE-7C · Ver. 2.03**。保留原作的安装菜单和六个默认插件。

> **第一次用，下载主包就够了。** 先备份重要资料，准备 SD 卡、读卡器和 USB 数据线。首装和旧版升级都要通过 USB 安装机身底座。不要混用其他机型或 FW 2.00 的文件。

**[下载 v1.0 中文主包](artifacts/a7c-open-plugin-v1.0-sd-boot-FW2.03.zip?raw=true)**　·　[安装、升级与卸载](docs/V100_INSTALL.md)　·　[AI 协助](docs/AI_INSTALL.md)　·　[校验值](artifacts/SHA256SUMS.txt)

**已装好 v1.0？** 柔肤和 OpenGate 3:2 可单装或同装，无需重装底座。柔肤强度会保存在机身，OpenGate 仅限 NTSC 全画幅 4K 24p。[先看注意事项，再选装](docs/V100_OPTIONAL.md)。

机主反馈六项均显示、拍照正常，两个选装插件实测可用。[看实机图与录像比例对照](docs/V100_PHOTOS.md)　·　[验证范围](docs/V100_RELEASE.md#实机验证)

## 六个默认插件

| 插件 | 版本 | 按原作设计可做什么 |
| --- | --- | --- |
| **背屏 60 fps** · `RearLcd60fps` | 2.2 | 提高待机取景的背屏刷新率，约 59.94 或 50 fps，录像帧率不变 |
| 创意滤镜 · `LookPicker` | 2.3.1 | 选择和微调滤镜，加载卡上的扩展滤镜包 |
| 菜单触控 · `MenuTouchFull` | 3.5.4 | 触控操作菜单、Fn 面板和确认弹窗 |
| 构图裁切 · `AspectCrop` | 1.1 | 预览构图画幅，按需裁切 JPEG |
| 屏幕校色 · `ScreenCal` | 2.3.0 | 调整背屏显示的色彩和亮度 |
| 快门音效 · `ShutterSound` | 2.2 | 试听并选择自定义快门音 |

## 按你现在的版本选择

| 机身现状 | 建议操作 |
| --- | --- |
| 从未安装插件，或已确认完整卸载 | [首次安装](docs/V100_INSTALL.md#首次安装)，无需先安装旧版 |
| 本仓库 v0.4.0 音效修正版 SS001、v0.5.0、v0.5.1 | [用原卡和 USB 升级](docs/V100_INSTALL.md#升级和重装)，这三条路径已完成本地模拟 |
| 本次 v1.0 已正常运行 | [加装或移出选装插件](docs/V100_OPTIONAL.md)，只用读卡器 |
| 装过旧选装、来自其他项目、版本不明或混装 | [先核对现有状态](KNOWN_ISSUES.md#安装前如何判断)，不要直接覆盖 |

首装或升级请解压**主包**，进入 `v0.3-sd-boot`。这是原作沿用的目录名。Windows 双击 `install_windows.bat`，其他系统看包内 `MANUAL_INSTALL.md` 和平台说明。仓库根目录的旧工具只适用于历史版本。

## 让 AI Agent 协助

复制下方指令给能读取本地文件的 AI，或直接选用[首装与升级指令](docs/AI_INSTALL.md#首装升级与卸载)和[选装与移出指令](docs/AI_INSTALL.md#选装或移出插件)。

```text
请按 https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter 的 docs/AI_INSTALL.md 协助我使用一代 α7C FW 2.03 插件 v1.0。
先核对机型、固件、安装经历和校验值。默认只装主包。若我指定选装，先确认六项正常，按 docs/V100_OPTIONAL.md 解释柔肤设置残留和录像开关限制，再下载。
逐步说明当前操作、覆盖范围和风险。修改驱动、写卡、连接机身、安装或卸载前分别等我确认。出现冲突或结果不明时停止，保留日志。
```

## 使用中遇到问题

- **看不到 Mods**　正常冷启动后稍等再打开菜单。仍未出现时请保留日志，避免连续开关机或反复重装。
- **只想停用或需要卸载**　先看[停用与卸载](docs/V100_INSTALL.md#停用与卸载)。卸载清空机身项目目录，卡上文件保留，旧版本不会自动恢复。
- **反馈异常**　请用[问题模板](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/new?template=fw203.md)，附机型、版本、操作步骤及脱敏提示。请遮住机身编号、用户名和本地路径。

[已知问题](KNOWN_ISSUES.md) · [v0.5.1 历史记录](docs/V051_HARDWARE_VALIDATION.md) · [原作者项目及讨论群入口](https://github.com/waisiwei17/sony-a7c-open-plugin)

## 来源与使用范围

原作 [waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)，FW 2.03 研究参考 [tinthien7918](https://github.com/tinthien7918/sony-a7c-lut-and-menu)，适配与维护 [yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)。感谢原作者、贡献者和实机测试者。转载及制作教程请保留以上来源与[完整致谢](THIRD_PARTY_NOTICES.md)。

**严格非商业用途，严禁任何收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。** 请保留 [LICENSE](LICENSE) 和 [NOTICE](NOTICE)。本项目与 Sony Corporation 无关。
