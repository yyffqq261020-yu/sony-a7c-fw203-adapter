# Sony A7C Open Plugin v0.4.0 — FW 2.03 移植适配版

> **紧急维护（2026-12-11）：快门音效存在死机 BUG。首次点击菜单无响应，再点一次会死机；测试者取下电池后恢复。不要点击“快门音效”菜单或继续试听。当前整包暂停新安装及写卡，详见 [已知问题](KNOWN_ISSUES.md)。**

已制作 [14 处地址修正的离线候选包](artifacts/A7C-v0.4.0-FW2.03-SS001-Candidate-14site.zip)，仅供此前已安装同版底座的测试者按[专项步骤](docs/SS001_CANDIDATE_TEST.md)替换 SD 上单个音效插件。**尚未实机确认修复；通用安装指引和安装暂停保持不变。** 普通 Mods 内翻页/进入插件的延迟另见[系统审计](docs/SYSTEM_AUDIT.md)，未宣称已优化。

本项目移植自 **waisiwei17 主仓库 `sony-a7c-open-plugin v0.4.0`**，目标是一代 Sony α7C（`ILCE-7C`）原厂 FW 2.03，内部版本 `39119_08.2026013101`。适配依据包括 tinthien7918 的 2.03 方案。

**已实机测试：首次安装、回读校验、断电冷启动和 Mods 菜单通过；触控、照片输出及回退已获实机反馈确认。** 快门音效随后报告死机，现已撤回该项通过结论并暂停整包新安装。2026-12-11 测试记录与照片见 [实机报告](docs/HARDWARE_TEST.md)。EVF/LCD 切换、滤镜实时预览/导入的逐项结果及长期稳定性待补充；开发离线测试另行记录。

可复制 [AI 安装指令](docs/AI_INSTALL.md) 给 Codex，目前只进行离线核验与日志整理，等待修复后再恢复安装。成功经验重点是：**文件准备完整、两种 USB 模式驱动匹配、严格回读校验、真正断电冷启动。**

原项目：[waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)；2.03 参考：[tinthien7918/sony-a7c-lut-and-menu](https://github.com/tinthien7918/sony-a7c-lut-and-menu)；Jiritsu 连接依据：[dino2048/zv-e10-toolkit](https://github.com/dino2048/zv-e10-toolkit)。固定版本见 [SOURCES.json](SOURCES.json)。

## 这个仓库包含什么

| 内容 | 本仓库 |
| --- | --- |
| 一键适配工具、源码、测试和研究记录 | 包含 |
| 已完成的 v0.4.0 → FW 2.03 精确适配规则 | 包含，绑定原版文件 SHA-256 |
| 适配完成的插件运行包 | 原实测包保留于 `artifacts/` 供核对；另有未实机验证的单插件修复候选，均暂停新安装 |
| Sony 官方 2.03 固件、原版预编译输入 | 不入库 |

因此，本仓库既提供可复用的适配工具，也保存本次已完成的适配方案。它处理原版发布二进制并生成在原厂 2.03 上使用的插件；未从闭源组件源码重新编译，也不生成 Sony 固件。新版本若改变组件，会停止并要求重新研究。

已适配成品：[A7C-v0.4.0-FW2.03-Runtime-Experimental.zip](artifacts/A7C-v0.4.0-FW2.03-Runtime-Experimental.zip)，校验值见 [SHA256SUMS.txt](artifacts/SHA256SUMS.txt)。将成品包解压到本仓库的 `output/v0.4.0-fw203-final/`，可按 [本版安装说明](docs/INSTALLER.md) 做离线验证，当前不要写卡或安装。本次保留经过实测的原 ZIP 字节与哈希；包内“未实机测试”是首次打包时的历史文字，当前状态以 [实机报告](docs/HARDWARE_TEST.md) 为准。

## 实机预览

<img src="docs/images/mods-menu.jpg" alt="FW 2.03 实机正常显示 Mods 菜单" width="420">

[查看版本页、裁切、滤镜照片与完整测试经验](docs/HARDWARE_TEST.md)。感谢参与实测并提供报告、照片和后续功能反馈的朋友。

## 致谢

- 感谢 **waisiwei17** 和 `sony-a7c-open-plugin` 项目贡献者，提供本次移植所基于的 **v0.4.0 主项目**、插件功能及发布包。
- 感谢 **tinthien7918** 和 `sony-a7c-lut-and-menu` 项目贡献者，提供 **Sony A7C FW 2.03 的移植参考与实现**，帮助核对本次适配。
- 感谢 **dino2048** 和 `zv-e10-toolkit` 项目贡献者，提供 Jiritsu 连接层的实现依据。

原插件功能与相应代码、组件的署名和权利归原作者及贡献者所有。本项目是基于上述成果的实验性移植与适配工具，保留原有许可和声明。

## 本地使用

需要 Python 3.10+。离线适配只使用标准库。

1. 从原项目 [v0.4.0 Release](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.4.0) 自行取得完整的 `a7c-open-plugin-v0.4.0-sd-boot.zip`。
2. 把 ZIP 拖到 `ONE_CLICK_ADAPT.cmd`，或双击后在文件选择框中选取它。
3. 新目录 `output/fw203-run-N/` 保存本地适配结果，`ADAPTATION_REPORT.json` 与 `MANIFEST.sha256` 保存校验结果。此步骤不连接相机。

也可使用命令行：

```powershell
python adapter.py audit --source "path/to/a7c-open-plugin-v0.4.0-sd-boot.zip" --report last-audit.json
python adapter.py adapt --source "path/to/a7c-open-plugin-v0.4.0-sd-boot.zip" --output output/v0.4.0-fw203-final
```

不要使用 `new-mods-only.zip` 代替完整包。工具拒绝覆盖原输入或已有输出，也拒绝未知输入哈希、损坏文件和没有规则的新插件。以后更新时，可以复用未变组件的规则；变更后的闭源组件仍需单独研究，不能保证所有未来版本自动适配。

## 首次安装

教程参考原主仓库 **v0.4.0** 的 [手动安装指南](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.4.0/docs/MANUAL_INSTALL.md)、[升级与日常使用说明](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.4.0/docs/UPGRADE_AND_FAQ.md)。原教程面向 FW 2.00；本版 2.03 的固件校验、连接和安装命令以本仓库的说明为准。本版已有实机安装案例，先看 [安装经验与照片](docs/HARDWARE_TEST.md)，也可使用 [Codex 安装指令](docs/AI_INSTALL.md)。

先阅读 [安装说明](docs/INSTALLER.md) 与 [连接层说明](docs/TRANSPORT.md)。仓库附带实验性插件成品；原版输入与第三方连接 loader 需在本地准备。可显式下载固定依赖供本地测试/连接使用：

```powershell
python tools/prepare_inputs.py --download
```

该脚本只下载、校验、提取到被 `.gitignore` 排除的目录；不会执行下载文件、安装驱动或连接相机。

上游同名 v0.4.0 ZIP 于 2026-12-11 重新打包，本工具接受已逐文件核验的两份压缩包：`6647d712…66c6aa` 与 `db0f7108…f4ee09`。两包内 79 个文件内容完全一致，详见 [依赖包核验记录](evidence/dependency-archive-validation.json)。未知 ZIP 仍会停止，并输出预期/实收 SHA-256、字节数和可能的 HTML 错误页提示；不要跳过校验。若旧脚本仍只显示 `SHA-256 mismatch`，先更新本仓库再运行准备命令。

连接层使用 Jiritsu；即使业务模式叫 `check-only`，启动连接也会在相机 `/tmp/jiritsu` 暂存 helper，不能视作零写入。安装需要单独执行带 `--confirm-install` 的命令，先备份、逐文件回读，再最后启用引导。默认安装脚本仅验证本地包。

## 验证与研究

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-research.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

缺少本地输入时，依赖上游发布包、固定 transport 或原厂固件的测试会明确跳过；跳过不能算作通过。`tools/prepare_inputs.py --download` 可准备发布包与 transport 的本地输入。FSYS 的研究测试另需自行提供原厂 2.00/2.03 解包库。

本地完整开发环境当前 77 项离线测试通过；其中 SS-001 新增真实 ARM/Thumb 局部负回归及候选包拒绝未知输入/保持安装暂停的测试。研究测试需要另行准备原厂 2.00/2.03 ELF 和原版组件；公开源码缺这些输入时会跳过对应测试，不能把跳过写成通过。实机报告与开发离线测试分别记录，见 [实机记录](docs/HARDWARE_TEST.md) 和 [系统审计](docs/SYSTEM_AUDIT.md)。

- [四插件位置迁移](evidence/smod-fw203-port-report.md)
- [FSYS 桥接补充](evidence/fsys-fw203-port-report.md)
- [core 指令仿真](evidence/core-menu-emulation.md)
- [连接层证据](evidence/transport-analysis.md)
- `profiles/v0.4.0-fw203.json` 是最终组合规则；其余 profile 是有先后依赖的中间研究规则。
- `research/`、`evidence/*.py` 的再生成流程依赖未入库的原始固件/发布输入。不要自动运行相机操作来替代缺失资料。

## 署名与许可

保留 [LICENSE](LICENSE)、[NOTICE](NOTICE)、[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 和 [licenses/](licenses/)。这些是上游与第三方原有声明；参考项目的 MIT 声明不会覆盖原项目的非商业条款。未经确认不要把本库整体重新标成 MIT。

原项目 NOTICE 对尚未开源的预编译组件移植、再分发提出书面许可要求。请保留移植来源、作者致谢与全部许可声明；本库不授予超出原有许可的再分发权利。Sony 固件不入库。
