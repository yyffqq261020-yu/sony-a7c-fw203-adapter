# v0.5.0 → v0.5.1 · 一代 α7C / FW 2.03

> 旧版资料，仅适用于本页标明的版本。要安装或升级到 v1.0，请看 [v1.0 安装指南](V100_INSTALL.md)。

[原作者 waisiwei17 的升级说明](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.5.1) · [本版实测记录](V051_HARDWARE_VALIDATION.md) · [交给 AI Agent 升级](AI_UPGRADE_V051.md)

**只适用于已正常运行本仓库 v0.5.0 的 ILCE-7C，机身显示 `Ver. 2.03`。** 只换 SD 卡上的两个插件。无需连接相机 USB、安装驱动或重装底座。原作者的包面向 FW 2.00，请使用此页的 2.03 包。

| 选择 | 下载 | 使用时机 |
| --- | --- | --- |
| 升级 | [v0.5.1 双插件包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/heads/main/artifacts/A7C-v0.5.1-FW2.03-Update-Only.zip) | v0.5.0 运行正常，希望更新校色和触控 |
| 回退 | [恢复 v0.5.0 两件](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/heads/main/artifacts/A7C-v0.5.1-FW2.03-Rollback-to-v0.5.0.zip) | 升级后出现异常，或希望恢复原版 |

新用户可[直接首装 v0.5.1](V051_INSTALL.md)。已装 v0.4.0 音效修正版的用户可选[从 v0.4.0 直升](V051_FROM_V040.md)。这两种方式也已通过实机验证。

## 换卡前

1. 在相机里核对型号、固件和现有功能。备份照片及相关设置。正常关机，等写卡灯熄灭，断开 USB、取出电池，等待约 30 秒后将卡插入读卡器。
2. 将两个 ZIP 下载到电脑，按 [SHA256SUMS.txt](../artifacts/SHA256SUMS.txt) 核对 SHA-256，分别解压。Windows 可在下载目录打开 PowerShell 运行以下只读命令。

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\A7C-v0.5.1-FW2.03-Update-Only.zip'
Get-FileHash -Algorithm SHA256 -LiteralPath '.\A7C-v0.5.1-FW2.03-Rollback-to-v0.5.0.zip'
```

3. 按升级包里的 `checksums/v050-SD.sha256` 核对 SD 卡原有 10 件。可选柔肤若已安装，另按 `checksums/optional.sha256` 核对。确认盘符、容量和文件均匹配后，备份卡上原有 `mods` 文件夹到电脑，核实备份能读取。版本不明、存在未知插件或哈希不一致时先停下。

## 只替换两个文件

从 **Update-Only** 包的 `mods` 目录复制下表两件到卡上已有的 `mods` 目录，逐个替换同名文件。保留原目录和其他所有文件。不要将两个 ZIP 混解、不要把 `mods` 套成 `mods/mods`，也不要整目录同步。

| 卡上路径 | 新版 | 主要变化 |
| --- | --- | --- |
| `mods/ScreenCal.mod` | 2.2.3 | 修正偏色，增加 sRGB 预设、RGB 和亮度调节 |
| `mods/MenuTouchFull.mod` | 3.5.4 | 翻页后选项同步、Fn 最右列、拍摄参数与确认弹窗触控 |

读回卡上两件，与升级包中的 `SHA256SUMS.txt` 比对，再按 `checksums/v051-SD.sha256` 复核 10 件。确认无误后安全弹卡，在断电状态下装卡和电池。若任何一步写入或校验失败，先不要开机。

## 开机检查

- 冷启动后等 **20–30 秒** 再进 MENU。检查 Mods。进入屏幕校色，退出后再进，试 sRGB、原屏 A/B、RGB、亮度及背屏和取景器切换。
- 记下当前文件格式，触摸翻页后核对右侧显示和弹窗选中项。试滑动、Fn 最右两个格子和普通确认弹窗的取消操作。避免用删除或格式化测试。
- 打开并退出构图、滤镜和快门音效，拍照并回放，再冷启动复查。

## 遇到异常怎样恢复

闪屏、重启、卡住或选项异常时停止操作，不要连续点击。记录最后一步。能安全关机且写卡灯熄灭后，按前面的断电步骤取卡。优先从自己已验证的备份恢复原来的两件，或使用 **Rollback-to-v0.5.0** 包内同名两件。按 `checksums/v050-SD.sha256` 验证 10 件后再安全弹卡、冷启动复查。回退只还原两个插件文件，不会清除个人设置。无法确认卡状态时请[提交问题](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/new)，不要反复写入或重刷固件。

[移植维护 yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter) · [FW 2.03 参考 tinthien7918](https://github.com/tinthien7918/sony-a7c-lut-and-menu) · [署名与许可](../THIRD_PARTY_NOTICES.md)

**严格非商业用途。严禁任何收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。**
