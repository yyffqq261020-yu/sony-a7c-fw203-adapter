<h1 align="center">Sony α7C 插件</h1>

<p align="center">一代 <strong>ILCE-7C</strong> · <strong>FW 2.03</strong> · v1.2.0</p>
<p align="center"><a href="README_EN.md"><strong>English</strong></a> · <strong><a href="#ai-安装指令">AI 安装指令</a></strong> · <a href="#首次安装">首次安装</a> · <a href="#原卡升级">原卡升级</a></p>

**首次安装选一个完整包。** 先[核对机身版本](docs/images/v100-fw203-version.jpg)，备份整张 SD 卡。原作者的 FW 2.00 包不能混用。

> **装过选装插件？** 关机前在全画幅拍照 P 档取景确认 OpenGate 为普通 `OFF`。停用柔肤前先把原厂「美肤效果」设回「关」。[查看注意事项](docs/V120_OPTIONAL.md)

**英文版仅模拟验证，未上机。** English build verified in simulation only. No hardware testing.

**已装本项目纯版 v1.x，切换语言用十插件全量包。** 只用读卡器，保留原底座和选装。

| 用途 · Choose one | 简体中文 | English · Simulation only |
| --- | --- | --- |
| 首次安装、重装或更新底座 · Full installation | **[中文完整包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-sd-boot-FW2.03.zip)** | **[Full installer](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-sd-boot-en-FW2.03.zip)** |
| 切换语言或更新全部插件 · Switch language | [十插件全量包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-all-mods-zh-FW2.03.zip) | [All 10 plugins](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-all-mods-en-FW2.03.zip) |
| 同语言更新 · Same language only | [v1.1.0 六件增量](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-update-only-zh-FW2.03.zip) | [Refresh 6 files](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-update-only-en-FW2.03.zip)¹ |

¹ 英文增量包只用于已有英文版且其余四项校验一致的卡。For a Chinese card, use **All 10 plugins**. The six-file refresh requires an English card matching `RETAINED.sha256`.

已装早期中文 v1.2.0 只想修复回放触控？[先核对版本](docs/V120_INSTALL.md#只更新回放触控)，再[单独更新 Gallery Touch v1.1.1](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-GalleryTouch-v1.1.1-FW2.03.zip)。

[旧版 v0.x 或版本不明](KNOWN_ISSUES.md#安装前如何判断) · [核对下载文件](artifacts/SHA256SUMS.txt) · [本次更新](docs/V120_RELEASE.md)

## AI 安装指令

[English AI instructions](README_EN.md#ai-installation) · **可以先让 AI 帮你选包。** 点击代码框右上角的复制按钮，把整段发给 AI。

```text
请一步一步带我安装或升级 α7C 中文插件。
先读下面的指南，确认一代 ILCE-7C、FW 2.03、
电脑系统、已装版本和选装状态，再帮我选一个包。
首次安装只装默认十项。能只更新原卡就不用 USB。
完整安装请逐条运行包内 Python 命令，不代按 Windows 菜单。
先备份和校验。改驱动、写卡、连接相机、体检、
安装或卸载前逐项等我确认。每次 USB 命令结束核对关闭，等我确认冷启动再连接。异常先停。
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/docs/AI_INSTALL.md
```

AI 打不开链接？[复制详细指令](docs/AI_INSTALL.md)。加装或移出插件请用[选装指令](docs/AI_INSTALL.md#选装或移出插件)。

## 首次安装

以下为中文版步骤。英文版请看 [English setup](README_EN.md#installation)。

备好满电电池、读卡器、USB 数据线和 Python 3.10+。**先别接相机。** 解压[中文完整包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/download/v1.2.0/a7c-open-plugin-v1.2.0-sd-boot-FW2.03.zip)一次，打开 `00-先读我.txt`。macOS / Linux 用包内 `MANUAL_INSTALL.md` 第三节的命令行，尚未在 FW 2.03 实机验证。

**Windows 手动安装** 双击 `install_windows.bat`，按顺序操作。

1. **检查电脑**　选 `[1] 离线自检`，通过后再继续。
2. **写入 SD 卡**　插入读卡器，确认备份和盘符，选 `[2] 制卡`。成功后安全弹卡，关机时装回相机。
3. **连接相机**　开机，打开蓝牙，关闭飞行模式，USB 设为「大容量存储器」。连接电脑，选 `[3] 机身体检`。首次装驱动请看包内手册。体检会暂存连接文件。
4. **体检后选择**　看到 `Preflight PASS` 和暂停提示后，按一次空格，等原窗口出现菜单。只体检选 `[0]`，继续安装选 `[4]` 并亲自输入 `YES`。核对本次操作成功和 `USB session closed`。等读写停止再关机、拔线，灯灭后取电池至少 **30 秒**。

装回电池开机，等 10～20 秒，按 **MENU → Mods** 翻页看十个默认插件，试拍并回放一张照片。异常就停下，保留提示，不强行断电或重复安装。[完整教程](docs/V120_INSTALL.md#完整安装) · [排查问题](KNOWN_ISSUES.md)

## 原卡升级

本项目纯 v1.0、v1.1.0 正常升级，或 v1.2.0 切换中英文时，**只用读卡器**。若要修复取景器使用滤镜时的横线，另按[完整流程更新底座](docs/V120_INSTALL.md#完整安装)。

1. 先按上方选装提示处理。等写卡结束再关机，指示灯熄灭后取电池至少 30 秒。用读卡器备份整卡。
2. 在电脑解压对应的插件包，把 `mods` **里面的文件**复制到原卡的 `mods`，只覆盖同名文件。保留选装插件、`ZVC` 和个人文件。
3. 核对后安全弹卡，装回卡和电池再开机。等 10～20 秒，打开 **MENU → Mods**。

[按版本升级和退回](docs/V120_INSTALL.md#原卡升级) · [停用与卸载](docs/V120_INSTALL.md#停用与卸载)

## 十个默认插件

### 新增回放触控、录制红框和直方图

- **Gallery Touch v1.1.1**　打开机身「触摸操作」，将 **Mods → Gallery Touch → Mod Status** 设为 **ON**。回放照片时左右滑动换图，双指撑开放大。FW 2.03 机主实测反馈，曝光补偿拨盘离开 0 时触控也能正常使用。
- **录制红框**　录像时在取景画面边缘显示红框。
- **直方图 + 水平仪**　拍照时按 DISP 切到水平仪，右下角同时显示亮度直方图。

### 对焦包围 · 一次拍下多个焦点

<p align="center">
  <a href="docs/images/v1.1.0/focus-menu.jpg"><img src="docs/images/v1.1.0/focus-menu.jpg" width="42%" alt="FW 2.03 的 Mods 菜单，对焦包围与两项选装同页显示"></a>
  <a href="docs/images/v1.1.0/focus-settings.jpg"><img src="docs/images/v1.1.0/focus-settings.jpg" width="42%" alt="FW 2.03 翻转屏，左侧面板设置为当前到远、闭环九张"></a>
</p>
<p align="center"><strong>FW 2.03 实拍 · v1.1.0</strong>　Mods 菜单 · 对焦包围</p>

拍小物件时，可以设定近、远两个点，让相机逐张移动焦点。也可以从当前焦点向远处拍，或选择「步进」。

**FW 2.03 实测**　机主反馈，相机自动拍完 **9 张**，焦点有变化。图中选的是「当前→远」，张数可调。[查看实机设置](docs/V110_PHOTOS.md#对焦包围)

### 创意滤镜 · Look Picker

本版修复了外置滤镜包无法识别的问题。[导入方法](docs/V120_INSTALL.md#外置滤镜)

内置 18 种风格。用顶部或背部拨轮切换预设，进入「微调」调整对比度、阴影等参数。

**FW 2.03 实操 · v1.1.0**　[看 14 秒无声视频](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/tags/v1.1.0/docs/images/v1.1.0/look-picker.mp4) · 前半段切换滤镜，约第 7 秒进入微调。

<details>
<summary>看理光正片与负片对照 · 原作者 FW 2.00 样张</summary>

下图由 [waisiwei17](https://github.com/waisiwei17/sony-a7c-open-plugin) 提供，展示 **FW 2.00** 上的调色变化。左边是参考原图，右边上排是旧版，下排是新版。

[![FW 2.00 原作者样张，理光正片与负片风格的新旧调色对比](https://raw.githubusercontent.com/waisiwei17/sony-a7c-open-plugin/v1.1.0/docs/assets/color_compare_17_18_ricoh.jpg)](https://raw.githubusercontent.com/waisiwei17/sony-a7c-open-plugin/v1.1.0/docs/assets/color_compare_17_18_ricoh.jpg)

[查看原作者的 18 种风格对照（FW 2.00）](https://github.com/waisiwei17/sony-a7c-open-plugin#2-α7c-专属机内色彩优化内置-18-档全面重调--实拍对比)

</details>

### 取景与操控

- **构图裁切**　v1.3 支持双拨轮选择画幅和裁切 JPEG。
- **屏幕校色**　用拨轮选预设、调背屏颜色。
- **快门音效**　滑动选音效，减少重复试听。
- **菜单触控**　可点按菜单、Fn 面板和弹窗。
- **背屏 60 fps**　取景更流畅，录像帧率不变。

屏幕向左翻开并朝向拍摄者时，对焦包围、滤镜、裁切、校色和音效面板可自动移到左侧。[各插件版本与验证范围](docs/V120_RELEASE.md)

## 两个选装插件

实拍菜单里的 OpenGate 和 Soft Skin Menu 需另装。默认十项正常后，可单装或同装。已装 v1.0 或 v1.1.0 正式选装的用户可以保留原文件。

> [!WARNING]
> **人像柔肤**　用于静态 JPEG。强度会保存在机身里，停用、移出或卸载前，先在原厂菜单把「美肤效果」调回「关」。
>
> **OpenGate 3:2**　仅限 NTSC 全画幅 4K 24p。在全画幅拍照 P 档实时取景中开关，关机前确认普通 `OFF`。若上次没关，下次开机不要直接录像。

**[先看开关步骤，再下载选装包](docs/V120_OPTIONAL.md)** · [查看 FW 2.03 录像比例对照](docs/V100_PHOTOS.md#录像的显示比例)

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
- **想停用或卸载**　[先恢复选装设置，再按步骤操作](docs/V120_INSTALL.md#停用与卸载)。卸载会清空机身项目目录，保留卡上文件。
- **报告 FW 2.03 问题**　[到本仓库提交反馈](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/new?template=fw203.md)，附现象和操作步骤，遮住机身编号、用户名和本地路径。

## 原作者与社区

<p align="center">
  <a href="https://raw.githubusercontent.com/waisiwei17/sony-a7c-open-plugin/main/docs/assets/wechat_group_2_qr.jpg"><img src="https://raw.githubusercontent.com/waisiwei17/sony-a7c-open-plugin/main/docs/assets/wechat_group_2_qr.jpg" width="244" alt="原作者 waisiwei17 的微信讨论二群 a7c-open-plugin (2)，点开查看原图"></a>
</p>
<p align="center"><strong>原作者微信讨论二群</strong> · 点击图片放大<br>群满或过期请看 <a href="https://github.com/waisiwei17/sony-a7c-open-plugin#-反馈问题bug-与讨论组">原作者最新入群说明</a>。</p>

[原作与使用说明](https://github.com/waisiwei17/sony-a7c-open-plugin) · [CardPick 安卓选片工具](https://github.com/niubima948-ctrl/CardPick) · [v1.2.0 更新记录](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/tag/v1.2.0) · [v1.1.0 历史版本](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/tag/v1.1.0) · [v1.0 历史版本](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/releases/tag/v1.0)

原作 [waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)，FW 2.03 研究参考 [tinthien7918](https://github.com/tinthien7918/sony-a7c-lut-and-menu)，适配与维护 [yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)。感谢原作者、贡献者和实测机主。转载和制作教程请保留以上来源与[完整致谢](THIRD_PARTY_NOTICES.md)。

**仅限非商业用途**，严禁收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。请保留 [LICENSE](LICENSE) 和 [NOTICE](NOTICE)。本项目与 Sony Corporation 无关。
