# 一代 α7C · FW 2.03 · v1.2.0 安装、升级与卸载

[AI 安装指令](AI_INSTALL.md) · [下载校验表](../artifacts/SHA256SUMS.txt) · [更新记录](V120_RELEASE.md) · [常见问题](../KNOWN_ISSUES.md)

先核对 **MENU → 设置 → 版本** 中的机型为 **ILCE-7C**、机身版本为 **Ver. 2.03**。插件版本另看原安装记录，机身版本号或菜单数量都不能单独证明安装历史。来源不明、启动保护、混装或读写中断时先停。只在电脑上解压，勿直接解压到卡上。请备份整卡并确认可读。

> **已装选装时先处理**　关机前在全画幅拍照 P 档实时取景确认 OpenGate 是普通 `OFF`。出现 `OFF(130)`、回滚提示或状态不明请停止。停用、移出柔肤、跳过加载或卸载前，先将原厂「美肤效果」设回「关」，退出重进核实，再关插件。[完整注意事项](V120_OPTIONAL.md)

## 原卡升级

只适用于运行正常的本项目纯版。**不用接相机，不用改驱动。** 如果还想更新取景器滤镜横线修复，请直接用下方完整安装流程。

| 原版本 | 下载 | 复制内容 |
| --- | --- | --- |
| v1.1.0 七项 | [六件增量](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-update-only-zh-FW2.03.zip) | 新增 GalleryTouch、RecTally、HistLevel，更新 AspectCrop、LookPicker、ShutterSound |
| 纯 v1.0 六项 | [十件全量](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-all-mods-zh-FW2.03.zip) | 复制全部十个默认插件，不需要先装 v1.1.0 |
| 早期 v1.2.0 | [只更新回放触控](#只更新回放触控) | 核对版本后只替换一个文件 |

1. 核对[同名 ZIP 的 SHA-256](../artifacts/SHA256SUMS.txt)，在新的电脑文件夹解压。等读写结束后正常关机，灯灭取电池至少 30 秒。用读卡器确认原卡并核对备份。遇到来源不明的同名插件，先停下核实。
2. 只复制解压后 `mods` **里面的文件**到原卡根目录已有的 `mods`，合并并覆盖同名插件。保留 `ZVC`、已装的正式选装和其他文件。macOS 若提示替换整个文件夹，请取消并改选文件。
3. 按包内 `SHA256SUMS.txt` 核对复制结果。安全弹卡，关机时装回卡和电池，开机等 10～20 秒，再进 MENU → Mods 翻页。默认十项，加一个选装共十一项，两个共十二项。
4. **只更新卡后退回**　先确认选装状态，按相同关机断电步骤，移出本次新增的插件并用原卡备份恢复同名旧件。保留新拍的照片、视频和个人文件。

## 只更新回放触控

已装本项目 v1.2.0 的早期版本，且其他默认插件正常，可用[回放触控单件包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-GalleryTouch-v1.1.1-FW2.03.zip)。正式完整包、六件增量和十件全量均已包含此修复，不需要重复下载。

在 Mods → Gallery Touch 中把 Mod Status 设为 OFF，按上方步骤备份并确认 `mods/GalleryTouch.mod`。已有 Index swipe 也可能是 v1.1。只更新同名文件，缺失或摘要不在表中时先核实。

| 原卡文件 | GalleryTouch.mod 的 SHA-256 |
| --- | --- |
| v1.2.0 初版，可替换 | `e5577a7b7820430cc7c83beb86f32bef32a024282fbf77674f5528687946cd89` |
| Gallery Touch v1.1，可替换 | `b001463dbdb043bc9323b355f1fe6d66ac38f0a1f53918ec748b114bfd652290` |
| v1.1.1，已是新版 | `cb228ead22ce93faccdd42805191f0782fdaaaa4f1b98cc408869315c956d346` |

开机后打开机身「触摸操作」，再将 **Mods → Gallery Touch → Mod Status** 设为 **ON**。在普通照片回放里左右滑动换图、双指撑开放大。若要核对修复，可在拍照取景时将曝光补偿从 0 调到 +0.3，再回放测试，之后恢复原值。

## 完整安装

首次安装、已确认完整卸载后重装，或从本仓库运行正常的 v0.4.0 音效修正版 SS001、v0.5.0、v0.5.1 升级，使用[中文完整包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-sd-boot-FW2.03.zip)。旧版应先核实[旧插件和安装来源](../KNOWN_ISSUES.md#安装前如何判断)。正常升级无需预先卸载。单纯更新卡上的插件不会更换底座。

如从纯 v1.0 或 v1.1.0 选择更新底座，完整流程会覆盖同名卡文件、整套机身底座及项目启动项。写入机身后，单换卡或卸载不能还原旧底座。请保留原版安装包和整卡备份。

**电脑准备**　建议充满电。准备读卡器、USB 数据线和 Python 3.10+。先别接相机。在电脑核对 ZIP 与[校验表](../artifacts/SHA256SUMS.txt)，解压一次，找到 `00-先读我.txt` 和 `MANUAL_INSTALL.md`。有多个包时各自解压到新目录。

<details>
<summary>查看完整包校验命令</summary>

Windows PowerShell

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath './a7c-open-plugin-v1.2.0-sd-boot-FW2.03.zip'
```

macOS 用 `shasum -a 256`，Linux 用 `sha256sum`，后接下载文件名。预期 SHA-256 为 `24d6a8404fda662e87d54f5120d49613e00c8f4fe5a9c83e70123ca2545f9bf3`。

</details>

使用 AI 时请按[独立命令流程](AI_INSTALL.md#独立命令流程)，不要同时打开手动菜单。

**Windows 手动安装**　双击 `install_windows.bat`。首次运行会建立环境并安装依赖。首次绑定 USB 驱动请逐项对照包内手册。

| 步骤 | 操作 |
| --- | --- |
| 1 | 暂不接相机，选 `[1]` 离线自检，确认通过。 |
| 2 | 用读卡器备份整卡。选 `[2]` 制卡，确认盘符。通过回读后安全弹出，关机时把卡装回机身。 |
| 3 | 蓝牙开、飞行模式关、USB 大容量存储。连接相机后选 `[3]` 体检，看到 `Preflight PASS` 连接仍开着。出现暂停提示时按一次空格，等 `Enter choice [0-6]`。 |
| 4 | 留在原窗口。只体检选 `[0]`，等 `[PASS] check-only complete.`。要安装选 `[4]`，确认后亲自键入 `YES`，核对回读和 `[PASS] install complete.`。两种情况都等 `USB session closed`。 |

**macOS / Linux**　按 `MANUAL_INSTALL.md` 第三节使用 Python 命令行。不要启动 Windows 菜单。独立体检会话关闭后须冷启动再接机安装。两平台未在 FW 2.03 上实机验证。

**关机与验收**　体检和查询也会在机身暂存三个辅助文件，正常结束时清理。遇到 `Existing loader workspace` 先停，保留已有连接文件。每次独立 USB 会话结束后，确认关闭并等读写停止，再关机、断开 USB，等灯灭取电池至少 30 秒。重新开机，等 10～20 秒，查看 Mods、拍照、保存和回放。结果不明请停下，保存提示，不强拔线或反复写入。

## 外置滤镜

将按包内 `LUT_IMPORT_GUIDE.md` 打好的 `.bin` 滤镜包放到卡根目录 `ZVC/`，保留 `a7c_extra_11.bin` 和个人文件。不要直接复制 `.cube`。本版修正了 FW 2.03 上 Look Picker 不列出外置包的问题。[反馈与说明](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/5)

## 停用与卸载
**停用或卸载前先复原选装设置。** 柔肤须在原厂菜单设回「关」，退出再进核实，再关闭 Soft Skin Menu。`A7C_OFF` 或卸载不会清除强度。OpenGate 须在全画幅拍照 P 档确认普通 `OFF`。只[移出选装插件](V120_OPTIONAL.md#移出一项或两项)不用执行 `[6]`。

- **临时停用**　按包内手册在 SD 卡根目录放空文件 `A7C_OFF` 后冷启动。机身底座仍在。移除标记并冷启动可恢复加载。
- **查看状态**　`[5]` 查询机身状态及日志。遵循上方的会话关闭与断电要求。
- **卸载本版**　核对安装来源和资料备份后，选 `[6]` 并确认 `YES`。这会移除本项目启动项，清空机身 `/setting/a7c_boot/`，**包含启动保护记录和该目录中的未知文件**。卡上文件保留。不会自动恢复旧插件或个人设置。
- 看到 `[PASS] uninstall complete.` 并确认 USB 正常关闭、读写结束后按上述方法冷启动。确认 `Mods` 消失并检查拍摄、保存和回放。异常时保留现状，勿用其他版本的卸载工具或手工清理机身目录。

基于 [waisiwei17 原作](https://github.com/waisiwei17/sony-a7c-open-plugin)，FW 2.03 适配 yyffqq261020-yu。仅限非商业用途。
