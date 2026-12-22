# 选装人像柔肤与 OpenGate 3:2

**两个插件可单装，也可同时装。** 适用于一代 ILCE-7C、Ver. 2.03，已装本站 v1.0 中文版且六项可用。只需读卡器，不用重装底座或连接相机 USB。

[下载选装包](../artifacts/a7c-open-plugin-v1.0-optional-mods-FW2.03.zip?raw=true)　·　[实测图](V100_PHOTOS.md)　·　[复制给 AI](AI_INSTALL.md#选装或移出插件)　·　[还没装主包](V100_INSTALL.md)

## 加到原卡

1. 备份重要资料。下载 `a7c-open-plugin-v1.0-optional-mods-FW2.03.zip`，在电脑上[核对 SHA-256](../artifacts/SHA256SUMS.txt)，单独解压。不要把整个 ZIP 解压到卡上。
2. 如果已在使用 OpenGate，先在全画幅拍照 P 档确认普通 `OFF`。正常关机，等读写结束再取卡。用读卡器打开原卡的 `mods` 文件夹，核对盘符和现有插件。
3. 从解压出的 `mods` 中**只复制要加的文件**到卡上已有的 `mods`。已有一项只补另一项。遇到同名文件先核对，不覆盖。不要混入 FW 2.00、历史版或 `OpenGateCheck.mod`。
4. 核对文件后安全弹卡。正常关机且停止读写后，取电池至少 30 秒，再装卡和电池启动。稍等后打开 **MENU → Mods**，装一个共七项，两个都装共八项，可翻页查看。

| 想用什么 | 复制的文件 | 菜单入口 |
| --- | --- | --- |
| 人像柔肤 | `SoftSkinMenu.mod` | Soft Skin Menu |
| 3:2 录像 | `OpenGate32.mod` | OpenGate 3:2 |
| 两个都要 | 上面两个文件 | 两项同时出现 |

<details>
<summary>核对卡上文件（只读，建议复制前后各检查一次）</summary>

在选装包解压目录打开 PowerShell。把 `X:\` 换成已核对的原卡盘符。按卡上**当前组合**选一条运行，用 Python 3.10 或更新版本。

| 当前组合 | 命令 |
| --- | --- |
| 只有默认六项 | `python -I -B verify.py base X:\` |
| 只加柔肤 | `python -I -B verify.py skin X:\` |
| 只加录像 | `python -I -B verify.py video X:\` |
| 两项都加 | `python -I -B verify.py both X:\` |

出现「卡端文件匹配」再继续。失败时保留提示，不要自动清卡。脚本只核对文件，机型、固件和菜单状态由机主确认。

</details>

## 人像柔肤

拍照 P 档打开 **Mods → Soft Skin Menu**，退出菜单回到取景，再进 **相机设置 1 → 拍摄辅助（14/14）→ 美肤效果**。部分界面称「柔肤效果」。在这里选强度，建议拍两张 JPEG 对比。

## OpenGate 3:2

**仅限 NTSC、全画幅、4K 24p（23.98p）。** 不支持 PAL 25p 或 APS-C 裁切。不要为试用切换制式或格式化卡。开关都在全画幅拍照 P 档操作，首次建议先空测一次开关，确认回到 `OFF`。

1. 拍照 P 档实时取景时，在 Mods 点一次 **OpenGate 3:2**，看到 `3:2 ON` 再转到视频档。
2. 先试录几秒。停录并等写卡结束，**回拍照 P 档**，点一次关闭，看到普通 `OFF` 再关机。不要在录像中切换。
3. 复查保存和回放。视频仍可显示 3840 × 2160，播放器显示比例应为 3:2（1.5:1）。

> 若上次没关就关机，下次开机先别录像。回全画幅拍照 P 档查看状态。出现 `OFF(130)`、「写入已回滚」或状态不明，先停测并记录。回滚后可能仍开启，不要连续点按、强行断电或取卡。

## 移出一项或两项

- **先在机内关闭。** 已装 OpenGate 时确认普通 `OFF`。要移出柔肤，先把「美肤效果」设为「关」，退出再进确认保存，再关闭 Soft Skin Menu。直接移出会隐藏入口，可能保留上次强度。
- 确认状态正常后关机，等读写停止再取卡。用读卡器把要移出的 `.mod` 移回电脑，只动对应文件，另一项可以留在卡上。按剩余组合核对后冷启动，复查菜单、拍照和普通录像。无需卸载底座。

---

基于 [waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin) 的 v1.0 选装包。柔肤由 [@reproducepark](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/5) 贡献，OpenGate 由 [jerry / @jbera123](https://github.com/jbera123) 贡献。感谢 [tinthien7918](https://github.com/tinthien7918/sony-a7c-lut-and-menu) 的研究，FW 2.03 适配与维护 [yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)。仅供非商业使用，请保留署名及[许可说明](../THIRD_PARTY_NOTICES.md)。
