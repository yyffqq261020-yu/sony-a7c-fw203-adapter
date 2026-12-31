# 选装人像柔肤与 OpenGate 3:2

**英文版用户**　现有选装包的内置校验仅识别中文核心插件。已装本项目正式选装时保留原文件，核对英文卡请用[新版只读工具](../tools/verify_card_v120.py)。英文版与选装的组合仅做过模拟。

只适用于 **一代 ILCE-7C · Ver. 2.03**，请先确认本仓库 v1.2.0 中文版十项正常。可单装或同装，只用读卡器，无需重装底座。

> [!WARNING]
> **人像柔肤**　机身会记住强度。停用、移出或卸载前，先在原厂菜单把「美肤效果」设回「关」。直接移除会隐藏入口，后续 JPEG 仍可能带柔肤。
>
> **OpenGate 3:2**　仅限 **NTSC 全画幅 4K 24p**。开关都在全画幅拍照 P 档实时取景时操作，关机前确认普通 `OFF`。若未关就关机，下次开机不要直接录像。

**从本项目 v1.0 或 v1.1.0 升级**　已经装好的两个正式选装文件没有变化，可以保留。请用本页新版校验工具核对十项默认插件。六项和七项的旧工具不适用于本版。

## 加到原卡

1. 先备份重要资料并核验选装包。已有 OpenGate 时，先确认普通 `OFF`。正常关机，等读写结束再取卡。核对原卡盘符和卡上文件，命令见文末。
2. 从电脑上解压出的 `mods` 中，**只复制所选的文件**到原卡已有的 `mods`。已有一项只补另一项。遇到同名文件先停，不覆盖，不混用 FW 2.00、旧版或 `OpenGateCheck.mod`。
3. 核对文件并安全弹卡。确认相机已关机、读写停止后，取电池至少 30 秒，装回原卡和电池再启动。稍等后进 **MENU → Mods**，加一项共十一项，两项都加共十二项，可翻页查看。

| 要用的功能 | 复制到卡上 `mods` 的文件 | 菜单入口 |
| --- | --- | --- |
| 人像柔肤 | `SoftSkinMenu.mod` | Soft Skin Menu |
| 3:2 录像 | `OpenGate32.mod` | OpenGate 3:2 |

## 人像柔肤

插件只在内存中显示相机原本隐藏的菜单。按原作者说明，**仅用于静态照片 JPEG**。实时取景和录像预览未观察到柔肤效果。

拍照 P 档打开 **Mods → Soft Skin Menu**。按 **MENU 退回取景，再按 MENU 重新进入**，让菜单完成初始化。进入 **相机设置 1 → 拍摄辅助（14/14）→ 第 4 项「美肤效果」**（部分界面称「柔肤效果」），选强度，拍 JPEG 对比。

**强度由原厂固件保存在机身。** 关闭 Soft Skin Menu、删除文件、用 `A7C_OFF` 跳过加载或卸载底座，都不会自动清除设置。未先设回「关」就停用，会看不到入口，后续直出 JPEG 仍会沿用上次强度。

## OpenGate 3:2

不支持 PAL 25p 或 APS-C 裁切。不要为试用切换制式或格式化卡。第一次建议先在拍照 P 档开关一次，确认能回到普通 `OFF`。

1. 在全画幅拍照 P 档实时取景时进 Mods，点一次 **OpenGate 3:2**。看到 `3:2 ON` 再转视频档，确认 NTSC 全画幅 4K 24p（23.98p）。
2. 试录几秒。停录并等写卡结束，**回全画幅拍照 P 档**，点一次关闭。看到普通 `OFF` 再关机。不要在视频档或录制中点开关。
3. 检查保存和回放。文件可能仍为 3840 × 2160，播放器显示比例应为 3:2（1.5:1）。

若上次未关闭就关机，重启后先回全画幅拍照 P 档，勿直接录像。`OFF(130)` 是恢复提示。见到它、「写入已回滚」或不明确的状态就停下记录。回滚后可能仍在开启，勿反复点按、强行断电或取卡。

## 移出一项或两项

- 已装 OpenGate，先确认普通 `OFF`。要停用柔肤，先在原厂菜单将「美肤效果」设为「关」，退出再进确认已保存，然后关闭 Soft Skin Menu。
- 确认状态正常后关机，等读写结束再取卡。用读卡器把要移出的 `.mod` 移回电脑，另一项可以保留。按剩余组合核对，安全弹出后冷启动，复查菜单、拍照和普通录像。无需卸载底座。

## 下载与核验

[下载选装包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-optional-mods-FW2.03.zip)　·　[校验表](../artifacts/SHA256SUMS.txt)　·　[对焦包围实拍（v1.1.0）](V110_PHOTOS.md) · [选装实拍](V100_PHOTOS.md)　·　[复制给 AI](AI_INSTALL.md#选装或移出插件)

在电脑上核对 `a7c-open-plugin-v1.2.0-optional-mods-FW2.03.zip` 的 SHA-256，确认与校验表中同名文件一致，单独解压。不要把整个包解压到卡上。

macOS / Linux 可按包内 manifest.json 的 card 与 files 核对所选文件的 SHA-256。下方盘符命令仅适用于 Windows。

<details>
<summary>Windows 只读核验命令</summary>

先在下载目录打开 PowerShell 核对 ZIP。

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\a7c-open-plugin-v1.2.0-optional-mods-FW2.03.zip'
```

再从解压目录打开 PowerShell，使用 Python 3.10 或更新版本。把 `X:\` 换成核对过的原卡盘符。复制或移出前后，按卡上**当时的组合**各执行一次。

| 当前组合 | 命令 |
| --- | --- |
| 只有默认十项 | `python -I -B verify.py base X:\` |
| 只加柔肤 | `python -I -B verify.py skin X:\` |
| 只加录像 | `python -I -B verify.py video X:\` |
| 两项都加 | `python -I -B verify.py both X:\` |

出现「卡端文件匹配」再继续。失败时保留提示，不要清卡。机型、固件和菜单状态由机主确认。

</details>

---

基于 [waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin) 的原版选装插件。柔肤由 [@reproducepark](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/5) 贡献，OpenGate 由 [jerry / @jbera123](https://github.com/jbera123) 贡献。感谢 [tinthien7918](https://github.com/tinthien7918/sony-a7c-lut-and-menu) 的研究，FW 2.03 适配与维护 [yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)。仅供非商业使用，请保留署名及[许可说明](../THIRD_PARTY_NOTICES.md)。
