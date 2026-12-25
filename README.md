# Sony α7C 一代 · FW 2.03 中文插件 v1.1.0

基于 [waisiwei17 的 v1.1.0](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v1.1.0) 适配。仅适用于 **ILCE-7C 一代 · Ver. 2.03**。新增**对焦包围**，机主已试拍一组 9 张，确认焦点有变化。[看实机菜单和滤镜演示](docs/V110_PHOTOS.md)

> [!IMPORTANT]
> **已装本项目 v1.0，原卡六项正常**　只用读卡器升级，不用接相机 USB，不用重装底座。
>
> 先备份原卡。装过 OpenGate 的用户，关机前先在全画幅拍照 P 档实时取景确认普通 `OFF`。若要停用或移出柔肤，先在原厂菜单将「美肤效果」调回「关」。[选装注意事项](docs/V110_OPTIONAL.md)

## 选一个包

| 当前情况 | 下载 | 操作 |
| --- | --- | --- |
| 本项目 v1.0 中文版，六项正常 | **[五件快速升级包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.1.0/a7c-open-plugin-v1.1.0-update-only-zh-FW2.03.zip)** | 只更新卡上的 5 个文件 |
| 第一次安装、卸载后重装，或从支持的 v0.x 升级 | **[中文完整包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.1.0/a7c-open-plugin-v1.1.0-sd-boot-FW2.03.zip)** | [先写卡，再用 USB 安装底座](docs/V110_INSTALL.md#首次安装) |

**原卡升级**　正常关机，等读写结束后取卡。将升级包解压到电脑，把 `mods` 里的 **5 个文件**合并进原卡的 `mods`，覆盖 4 个同名文件，新增 `FocusBracket.mod`。保留原文件夹、其他插件、滤镜和音效。安全弹卡，关机状态下取出电池至少 **30 秒**，装回卡和电池再开机。稍等后按 **MENU → Mods** 查看对焦包围。

底座和预置滤镜正常、只需补齐默认插件时，可用[七件全量插件包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.1.0/a7c-open-plugin-v1.1.0-all-mods-zh-FW2.03.zip)。它只含 `mods`。版本不明、启动有异常或装过其他项目，请[先核对现状](KNOWN_ISSUES.md#安装前如何判断)。

[安装、退回与卸载](docs/V110_INSTALL.md) · [让 AI 协助](docs/AI_INSTALL.md) · [校验值](artifacts/SHA256SUMS.txt) · [更新记录](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/tag/v1.1.0)

## 这次更新了什么

| 默认插件 | 版本 | 主要功能与变化 |
| --- | --- | --- |
| **对焦包围** | 新增 2.5 | 设定近远两点、从当前焦点向远处拍摄，或按步距连续拍摄 |
| 创意滤镜 · Look Picker | 2.4.0 | 连续拖动、长按调节，可用顶部和背部拨轮 |
| 屏幕校色 · Screen Cal | 2.3.1 | 双拨轮选预设和调数值，关闭时刷新显示 |
| 构图裁切 · Aspect Crop | 1.2 | 滑动浏览 9 种比例，长按翻页，拖出取消 |
| 快门音效 · Shutter Sound | 2.3 | 横向拖动选择时避免连续播放试听音 |
| 菜单触控 · Menu Touch Full | 3.5.4 | 沿用原版的菜单、Fn 和弹窗触控 |
| 背屏 60 fps · Rear LCD | 2.2 | 沿用原版的待机取景刷新功能，录像帧率不变 |

前五项在屏幕向左翻开、朝向拍摄者时，面板可自动移到左侧。[功能说明与实测范围](docs/V110_RELEASE.md)

**人像柔肤与 OpenGate 3:2** 仍是独立选装，可单装或同装。原 v1.0 正式选装不用换。柔肤强度保存在机身，OpenGate 仅用于 NTSC 全画幅 4K 24p。[先读注意事项，再下载选装包](docs/V110_OPTIONAL.md)

<details>
<summary>复制给 AI 的安装指令</summary>

```text
请按 https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/v1.1.0/docs/AI_INSTALL.md 协助使用一代 α7C FW 2.03 插件 v1.1.0。
先核对机型、固件、已有版本和选装设置，备份资料并校验 ZIP。已装本项目 v1.0 且六项正常时，只用五件增量包更新原卡，不连接相机、不重装底座。选装前先说明注意事项。
先说明改动和风险，写卡、改驱动、连接、安装或卸载前分别等我确认。遇到异常就停止并保留提示。
```

</details>

## 使用中遇到问题

- **看不到 Mods**　正常冷启动后稍等再打开菜单。仍未出现时请保留日志，避免连续开关机或反复重装。
- **只想停用或需要卸载**　先看[停用与卸载](docs/V110_INSTALL.md#停用与卸载)。卸载清空机身项目目录，卡上文件保留，旧版本不会自动恢复。
- **反馈异常**　请用[问题模板](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/new?template=fw203.md)，附机型、版本、操作步骤及脱敏提示。请遮住机身编号、用户名和本地路径。

[已知问题](KNOWN_ISSUES.md) · [v1.0 历史版本](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/tag/v1.0) · [原作者项目及讨论群入口](https://github.com/waisiwei17/sony-a7c-open-plugin)

## 来源与使用范围

原作 [waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)，FW 2.03 研究参考 [tinthien7918](https://github.com/tinthien7918/sony-a7c-lut-and-menu)，适配与维护 [yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)。感谢原作者、贡献者和实机测试者。转载及制作教程请保留以上来源与[完整致谢](THIRD_PARTY_NOTICES.md)。

**严格非商业用途，严禁任何收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。** 请保留 [LICENSE](LICENSE) 和 [NOTICE](NOTICE)。本项目与 Sony Corporation 无关。
