<h1 align="center">Sony α7C 插件</h1>

<p align="center">一代 <strong>ILCE-7C</strong> · <strong>FW 2.03</strong> · v1.1.0</p>
<p align="center"><strong><a href="#ai-安装指令">AI 安装指令</a></strong> · <a href="#首次安装">首次安装</a> · <a href="#从-v10-升级">原卡升级</a></p>

**第一次装，只下载中文完整包。**<br>先[核对机身版本](docs/images/v100-fw203-version.jpg)，备份好 SD 卡。

> **已装 OpenGate**　关机前在全画幅拍照 P 档实时取景中确认普通 `OFF`。<br>**停用柔肤前**　把「美肤效果」调回「关」。[选装注意事项](docs/V110_OPTIONAL.md)

| 查看步骤 | 只选一个包 |
| --- | --- |
| [首次安装](#首次安装) | **[中文完整包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.1.0/a7c-open-plugin-v1.1.0-sd-boot-FW2.03.zip)** |
| [v1.0 六项正常](#从-v10-升级) | **[五件升级包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.1.0/a7c-open-plugin-v1.1.0-update-only-zh-FW2.03.zip)** |

版本不明？[先核对现状](KNOWN_ISSUES.md#安装前如何判断)。

## AI 安装指令

**可以先让 AI 帮你选包。** 点下方代码框右上角的复制按钮，把整段发给 AI。

```text
请带我安装 α7C 中文插件。
先读下方 v1.1.0 指南，一次只教一步。
确认一代 ILCE-7C、FW 2.03，
问清已装版本和选装设置，再选包。
首次安装只装默认七项。
本项目 v1.0 六项正常时，
只用读卡器升级，不接相机。
先备份并校验安装包。改驱动、写卡、
连接相机、安装或卸载前逐项等我确认。
信息不明或异常就停止，保留提示。
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/v1.1.0/docs/AI_INSTALL.md
```

AI 打不开链接？[复制对应的详细指令](docs/AI_INSTALL.md)。选装或移出插件请用[选装指令](docs/AI_INSTALL.md#选装或移出插件)。

## 首次安装

适用于 **Windows 首次安装或完整卸载后重装**。备份 SD 卡，相机充好电，准备读卡器和 USB 数据线。先不要连接相机。

1. **打开安装器**　电脑需有 Python 3.10 或更新版本。下载[中文完整包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.1.0/a7c-open-plugin-v1.1.0-sd-boot-FW2.03.zip)，[校验](docs/V110_INSTALL.md#完整安装前)后解压，进入 `v0.3-sd-boot`，阅读 `MANUAL_INSTALL.md`，双击 `install_windows.bat`。
2. **写入 SD 卡**　用读卡器接入 SD 卡。先选 `[1] 离线自检`，通过后选 `[2] 制卡`。确认盘符选对了再写入。完成后安全弹卡，在相机关机时装回 SD 卡。
3. **连接相机**　开机，打开蓝牙，关闭飞行模式，USB 连接设为「大容量存储器」。用数据线连接电脑，选 `[3] 机身体检`。看到 `Preflight PASS` 才继续。
4. **安装到机身**　选 `[4] 安装`，核对提示后输入 `YES`。等安装成功、USB 会话关闭且读写停止，再正常关机、拔线，取出电池至少 **30 秒**。

**怎样算装好了？** 装回电池开机，等 10～20 秒，按 **MENU → Mods** 翻页，确认七个默认插件都在，再试拍一张，检查保存和回放。

出现异常就停下，保留提示，不强行断电或重复安装。[完整安装教程](docs/V110_INSTALL.md#完整安装前) · [排查问题](KNOWN_ISSUES.md)

## 从 v1.0 升级

本项目 v1.0 的六个默认插件都能正常使用时，**只用读卡器，无需连接相机或重装底座**。

1. 装了柔肤或 OpenGate？[先看关机注意事项](docs/V110_OPTIONAL.md)。正常关机，等读写结束后取卡并备份。下载[五件升级包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.1.0/a7c-open-plugin-v1.1.0-update-only-zh-FW2.03.zip)，在电脑上[校验](artifacts/SHA256SUMS.txt)并解压。
2. 把包内 `mods` 里的 **5 个文件**复制到原卡已有的 `mods`。覆盖 4 个同名文件，新增对焦包围。保留原文件夹和其他文件。
3. 核对后安全弹卡。关机状态下取出电池至少 **30 秒**，装回卡和电池再开机。稍等后按 **MENU → Mods**，查看「对焦包围」。

[升级与退回步骤](docs/V110_INSTALL.md#从本项目-v10-快速升级) · [停用与卸载](docs/V110_INSTALL.md#停用与卸载)

<details>
<summary>从 v0.x 升级或补齐默认插件</summary>

- **v0.4.0 音效修正版 SS001、v0.5.0、v0.5.1**　用完整包[更新原卡和机身](docs/V110_INSTALL.md#升级和重装)。
- **已有正常底座和预置滤镜**　缺少默认插件时可用[七件全量插件包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.1.0/a7c-open-plugin-v1.1.0-all-mods-zh-FW2.03.zip)。仅含七个默认插件，不能用于首次安装。

</details>

## 七个默认插件

### 对焦包围 · 一次拍下多个焦点

<p align="center">
  <a href="docs/images/v1.1.0/focus-menu.jpg"><img src="docs/images/v1.1.0/focus-menu.jpg" width="42%" alt="FW 2.03 的 Mods 菜单，新版对焦包围与两项选装同页显示"></a>
  <a href="docs/images/v1.1.0/focus-settings.jpg"><img src="docs/images/v1.1.0/focus-settings.jpg" width="42%" alt="FW 2.03 翻转屏，左侧面板设置为当前到远、闭环九张"></a>
</p>
<p align="center"><strong>FW 2.03 实拍</strong>　Mods 菜单 · 对焦包围</p>

拍小物件时，可以设定近、远两个点，让相机逐张移动焦点。也可以从当前焦点向远处拍，或选择「步进」。

**FW 2.03 实测**　机主反馈，相机自动拍完 **9 张**，焦点有变化。图中选的是「当前→远」，张数可调。[查看实机设置](docs/V110_PHOTOS.md#对焦包围)

### 创意滤镜 · Look Picker

内置 18 种风格。用顶部或背部拨轮切换预设，进入「微调」调整对比度、阴影等参数。

**FW 2.03 实操**　[看 14 秒无声视频](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/tags/v1.1.0/docs/images/v1.1.0/look-picker.mp4) · 前半段切换滤镜，约第 7 秒进入微调。

<details>
<summary>看理光正片与负片对照 · 原作者 FW 2.00 样张</summary>

下图由 [waisiwei17](https://github.com/waisiwei17/sony-a7c-open-plugin) 提供，展示 **FW 2.00** 上的调色变化。左边是参考原图，右边上排是旧版，下排是新版。

[![FW 2.00 原作者样张，理光正片与负片风格的新旧调色对比](https://raw.githubusercontent.com/waisiwei17/sony-a7c-open-plugin/v1.1.0/docs/assets/color_compare_17_18_ricoh.jpg)](https://raw.githubusercontent.com/waisiwei17/sony-a7c-open-plugin/v1.1.0/docs/assets/color_compare_17_18_ricoh.jpg)

[查看原作者的 18 种风格对照（FW 2.00）](https://github.com/waisiwei17/sony-a7c-open-plugin#2-α7c-专属机内色彩优化内置-18-档全面重调--实拍对比)

</details>

### 取景与操控

- **构图裁切**　9 种画幅，可裁切 JPEG。
- **屏幕校色**　用拨轮选预设、调背屏颜色。
- **快门音效**　滑动选音效，减少重复试听。
- **菜单触控**　可点按菜单、Fn 面板和弹窗。
- **背屏 60 fps**　取景更流畅，录像帧率不变。

屏幕向左翻开并朝向拍摄者时，对焦包围、滤镜、裁切、校色和音效面板可自动移到左侧。[各插件版本与验证范围](docs/V110_RELEASE.md)

## 两个选装插件

实拍菜单里的 OpenGate 和 Soft Skin Menu 需另装。默认七项正常后，可单装或同装。已装 v1.0 正式选装的用户可以保留原文件。

> [!WARNING]
> **人像柔肤**　用于静态 JPEG。强度会保存在机身里，停用、移出或卸载前，先在原厂菜单把「美肤效果」调回「关」。
>
> **OpenGate 3:2**　仅限 NTSC 全画幅 4K 24p。在全画幅拍照 P 档实时取景中开关，关机前确认普通 `OFF`。若上次没关，下次开机不要直接录像。

**[先看开关步骤，再下载选装包](docs/V110_OPTIONAL.md)** · [查看 FW 2.03 录像比例对照](docs/V100_PHOTOS.md#录像的显示比例)

<details>
<summary>查看美肤菜单与录像画面 · FW 2.03 实拍（v1.0）</summary>

<p align="center">
  <a href="docs/images/v100-fw203-skin.jpg"><img src="docs/images/v100-fw203-skin.jpg" width="46%" alt="FW 2.03 原厂拍摄辅助菜单中出现美肤效果"></a>
  <a href="docs/images/v100-fw203-rec.jpg"><img src="docs/images/v100-fw203-rec.jpg" width="46%" alt="FW 2.03 录像画面，左下角显示 REC 和时长"></a>
</p>

左图是「拍摄辅助」里的美肤入口，右图是录制状态。

</details>

## 常见问题

- **找不到 Mods**　冷启动后等 10～20 秒，再按一次 MENU。仍未出现时保留日志，避免连续开关机或反复安装。[排查方法](KNOWN_ISSUES.md)
- **想停用或卸载**　[先恢复选装设置，再按步骤操作](docs/V110_INSTALL.md#停用与卸载)。卸载会清空机身项目目录，保留卡上文件。
- **报告 FW 2.03 问题**　[到本仓库提交反馈](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/new?template=fw203.md)，附现象和操作步骤，遮住机身编号、用户名和本地路径。

## 原作者与社区

<p align="center">
  <a href="https://raw.githubusercontent.com/waisiwei17/sony-a7c-open-plugin/main/docs/assets/wechat_group_2_qr.jpg"><img src="https://raw.githubusercontent.com/waisiwei17/sony-a7c-open-plugin/main/docs/assets/wechat_group_2_qr.jpg" width="244" alt="原作者 waisiwei17 的微信讨论二群 a7c-open-plugin (2)，点开查看原图"></a>
</p>
<p align="center"><strong>原作者微信讨论二群</strong> · 点击图片放大<br>群满或过期请看 <a href="https://github.com/waisiwei17/sony-a7c-open-plugin#-反馈问题bug-与讨论组">原作者最新入群说明</a>。</p>

[原作与使用说明](https://github.com/waisiwei17/sony-a7c-open-plugin) · [CardPick 安卓选片工具](https://github.com/niubima948-ctrl/CardPick) · [v1.1.0 更新记录](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/tag/v1.1.0) · [v1.0 历史版本](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/tag/v1.0)

原作 [waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)，FW 2.03 研究参考 [tinthien7918](https://github.com/tinthien7918/sony-a7c-lut-and-menu)，适配与维护 [yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)。感谢原作者、贡献者和实测机主。转载和制作教程请保留以上来源与[完整致谢](THIRD_PARTY_NOTICES.md)。

**仅限非商业用途**，严禁收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。请保留 [LICENSE](LICENSE) 和 [NOTICE](NOTICE)。本项目与 Sony Corporation 无关。
