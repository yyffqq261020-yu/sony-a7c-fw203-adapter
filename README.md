# Sony A7C Open Plugin v0.4.0 — FW 2.03 移植版

本仓库将 [waisiwei17 主项目 v0.4.0](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.4.0) 的完整 SD 启动版适配至一代 Sony α7C（`ILCE-7C`）原厂 FW 2.03，内部版本 `39119_08.2026013101`。包含**移植成品**和**按固定原版哈希重新生成成品的一键适配工具**。这是插件移植包，不是 Sony 固件更新文件；闭源组件采用经核对的二进制修正，并非源码重新编译。

## 当前版本与实机结果

**推荐包：** [A7C-v0.4.0-FW2.03-Runtime-SS001-Validated.zip](artifacts/A7C-v0.4.0-FW2.03-Runtime-SS001-Validated.zip)，请先核对 [SHA-256](artifacts/SHA256SUMS.txt)。内含音效模块 14 处地址修正，`ShutterSound.mod` SHA-256 为 `5d1c7eac295e466ef1579fff37f746b9f7e02496a1c033cd2805c94df11d270b`。

**一台机身的专项实机验证通过。** 此前已安装本移植版的 ILCE-7C FW 2.03，在备份并仅替换 SD 卡音效模块后，首次及第二次进入音效菜单、退出、音效试听／快门、照片保存与断电冷启动复查均由用户报告正常；电脑端读回了 SD 模块哈希。照片见[专项实机记录](docs/SS001_HARDWARE_VALIDATION.md)。**新成品包的首次整包安装尚未单独实机测试**；不能把单机短程结果视为所有机身或长期稳定性保证。

旧包 `A7C-v0.4.0-FW2.03-Runtime-Experimental.zip` 的音效菜单曾出现第二次点击后死机，仅作为历史对照保留，**不要用于新安装**。详见[已知问题与修复状态](KNOWN_ISSUES.md)及[先前安装记录](docs/HARDWARE_TEST.md)。

<img src="docs/images/ss001-fw203-shutter-sound-menu.jpg" alt="一代 ILCE-7C FW 2.03 上打开修复版快门音效菜单" width="420">

## 使用

1. 阅读[本版安装说明](docs/INSTALLER.md)和[连接层说明](docs/TRANSPORT.md)。原项目的[手动教程](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.4.0/docs/MANUAL_INSTALL.md)与[升级／使用说明](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.4.0/docs/UPGRADE_AND_FAQ.md)用于了解功能及 SD 布局；原教程面向 FW 2.00，本版 FW 2.03 的版本检查和安装命令以本仓库为准。
2. 下载推荐包，按 `artifacts/SHA256SUMS.txt` 核对后，解压到本仓库的 `output/v0.4.0-fw203-final/`。运行 `python install_fw203.py --mode verify-local`；通过后再按安装说明逐阶段准备 SD、检查驱动与相机。脚本默认仅做本地校验，不会自动连机。
3. 如需 AI 协助，把[AI 安装指令](docs/AI_INSTALL.md)复制给有本地文件与 USB 操作能力的 Codex。它要求核对机型、固件、包哈希、SD 回读及已有安装状态，再进行下一阶段。

## 一键重新适配

从原项目 v0.4.0 Release 获取完整的 `a7c-open-plugin-v0.4.0-sd-boot.zip`，拖到 Windows `ONE_CLICK_ADAPT.cmd`，或双击后在文件选择框选择。工具先审计原版 11 个目标组件，再在新的 `output/fw203-run-N/` 生成适配结果及哈希报告；不连接相机。命令行等价形式：

```powershell
python adapter.py audit --source "path/to/a7c-open-plugin-v0.4.0-sd-boot.zip" --report last-audit.json
python adapter.py adapt --source "path/to/a7c-open-plugin-v0.4.0-sd-boot.zip" --output output/fw203-run-new
```

一键规则已包含本次 14 处音效修正。未知或后来重打包且组件内容变化的输入会停止，不能把旧规则直接套到未来版本。`new-mods-only.zip` 不含完整输入。原始固件、上游预编译输入和 USB 驱动不入库；可用 `python tools/prepare_inputs.py --download` 校验并准备固定依赖。

## 范围与致谢

本包保留上游版权和非商业条款，详见 [LICENSE](LICENSE)、[NOTICE](NOTICE)、[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。**感谢 waisiwei17 及主项目贡献者**提供 v0.4.0 插件与发布包；**感谢 tinthien7918 及其项目贡献者**提供 2.03 移植方案与参考；感谢 [dino2048/zv-e10-toolkit](https://github.com/dino2048/zv-e10-toolkit) 提供 Jiritsu 连接实现依据，也感谢参与实机测试并提供照片的朋友。固定来源见 [SOURCES.json](SOURCES.json)。本库不授予超出原许可的再分发权利。
