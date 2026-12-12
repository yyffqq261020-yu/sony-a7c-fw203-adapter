# FW 2.03 安装说明

> **当前完整包是 v0.5.0。** 下文命令均明确指定 v0.5.0 的包和 profile，不会猜测版本。已安装本仓库 v0.4.0 的机身使用[单模块升级指南](V050_UPGRADE_FROM_V040.md)。首次安装已有用户反馈成功，见[记录](V050_FRESH_INSTALL_FEEDBACK.md)。先核对[成品包哈希](../artifacts/SHA256SUMS.txt)。

> **独立柔肤候选：** `SoftSkinMenu.mod` 不计入上述十件布局，也不由本页 `verify-local` 或首次安装命令部署。只有已运行本仓库 v0.5.0 / FW 2.03 底座的机身，才按[单独试用与回退说明](SOFTSKIN_FW203_OPTIONAL.md)考虑 SD 单文件测试；其影像效果尚未做可比对照。

> **v0.4.0 历史记录：** 音效模块 14 处修正已在一台已安装同版底座的 ILCE-7C FW 2.03 上通过专项短测，详见[专项记录](SS001_HARDWARE_VALIDATION.md)。目前 v0.5.0 完整包包含此修正，并已有从零安装成功反馈。

`install_fw203.py` 使用 `fw203_transport.py` 的 Jiritsu 连接层。`verify-local` 只验证本地包，不接触 USB。现在必须显式传入 `--package` 和 `--profile`；省略会停止。本版已获得实机安装、回读、断电冷启动和功能反馈；具体范围见 [实机记录](HARDWARE_TEST.md)。每台相机仍需完成自身的校验和验收。

**已有实机测试记录。** 本项目是 [waisiwei17 主仓库 v0.5.0](https://github.com/waisiwei17/sony-a7c-open-plugin) 的 2.03 移植，感谢原作者与提供 2.03 参考的 [tinthien7918](https://github.com/tinthien7918/sony-a7c-lut-and-menu)。[原版手动指南](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.5.0/docs/MANUAL_INSTALL.md)针对 FW 2.00；本页提供 2.03 的安装步骤。

使用已适配成品时，将 `artifacts/A7C-v0.5.0-FW2.03-Runtime-SC001-Candidate.zip` 解压到仓库根目录下的 `output/v0.5.0-fw203-sc001-validated/`，并先核对 [SHA-256](../artifacts/SHA256SUMS.txt)。旧 `Runtime-Experimental.zip` 的音效模块曾导致死机，不应用于新安装。源码、安装器与依赖仍在本仓库中。

希望用 Codex 协助时，可复制 [v0.5.0 AI 安装指令](AI_INSTALL_V050.md)。

以下命令均在仓库根目录执行。每一步先核对设备、路径、备份和输出。先准备固定的 v0.5.0 上游输入并建立 USB 虚拟环境：

```powershell
python tools/prepare_inputs.py --version v0.5.0 --download
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-usb.txt
```

然后在项目目录验证完整适配包：

```powershell
.\.venv\Scripts\python.exe install_fw203.py --mode verify-local --package output/v0.5.0-fw203-sc001-validated --profile profiles/v0.5.0-fw203.json
```

它检查 profile 中的 12 个目标 SHA-256、已知容器的结构与校验和、ARM ELF 头/表边界，以及 SD 运行文件的别名。任何 `unresolved` 项、漏件、未知插件或不一致都会停止。

## 准备 SD 卡

本版保留 v0.4.0 的引导与 SD 同步逻辑，并增加已适配的 ScreenCal。本工具统一准备并校验 **完整十件**：

| 目录 | 文件 |
| --- | --- |
| `mods/` | `MenuTouchFull.mod`、`LookPicker.mod`、`AspectCrop.mod`、`ShutterSound.mod`、`ScreenCal.mod` |
| `ZVC/` | `a7c_extra_11.bin` |
| `a7c_boot/` | `core.bin`、`mlv2.req`、`mlv2_guard`、`zvc_fl4.ko` |

将示例 `X:\` 改为实际读卡器盘符；工具不会自动选盘：

```powershell
.\.venv\Scripts\python.exe install_fw203.py --mode prepare-sd --package output/v0.5.0-fw203-sc001-validated --profile profiles/v0.5.0-fw203.json --sd-dir X:\
```

会先完整备份这十个目标的有/无状态和已有字节，再写卡并逐文件回读。备份与记录位于 `backups/sd_.../`；照片目录与其他 LUT 不在写入范围。卡内原有 `A7C_OFF` 会保留并在报告中列明。

## 连接与相机操作

`tools/prepare_inputs.py` 会把固定 toolkit 与原版发布包中的 PMCA 源码准备到被忽略的本地目录。USB Python 依赖见 `requirements-usb.txt`。相机操作前需按 [TRANSPORT.md](TRANSPORT.md) 核对实际驱动。本脚本不安装或替换驱动。

成功案例在正常大容量存储 `054C:0D29` 与服务模式 `054C:0336` 均使用 libusb-win32 1.4.0.0。模式切换后会出现另一种身份，只准备正常模式的驱动可能导致超时。先核对 VID/PID/接口和当前驱动；需要变更时由用户手动操作 Zadig，AI 只读复核，不自动点选或替换设备。超时后先停止并保存日志，查明原因后依据授权使用新 session；不要自动重试。

| 模式 | 行为 |
| --- | --- |
| `check-only` | 检查双固件版本、内核、`/tmp_bt`、冲突与引导状态 |
| `status` | 读取相同状态和六个引导文件/预加载文件的存在与哈希 |
| `install --confirm-install` | 备份旧六件和 preload，暂存与回读，写六件，最后激活 preload |
| `uninstall --confirm-uninstall` | 备份后只移除已知哈希文件与自身 preload 行 |

`check-only/status` 的业务读取仍通过需要临时写 `/tmp/jiritsu` 的 Jiritsu 启动流程，不能称为相机端零写入。所有相机操作都在同一个服务 callback 内完成。USB 超时不会自动重试。

先确认两种模式的驱动及连接体检授权，再执行一次体检；每次使用新的会话目录：

```powershell
.\.venv\Scripts\python.exe install_fw203.py --mode check-only --package output/v0.5.0-fw203-sc001-validated --profile profiles/v0.5.0-fw203.json --session-dir sessions/a7c-check-001
```

体检通过且服务正常清理后，按提示关机、断 USB、取电池物理断电。重新连接前核对 SD 十件和备份位置；明确决定安装时使用：

```powershell
.\.venv\Scripts\python.exe install_fw203.py --mode install --package output/v0.5.0-fw203-sc001-validated --profile profiles/v0.5.0-fw203.json --confirm-install --sd-dir X:\ --session-dir sessions/a7c-install-001
```

提供 `--sd-dir` 时，连接相机之前还会检查卡内十件哈希；不提供时，相机安装记录仍明确要求另行准备完整卡。预检发现参考项目曾使用的 `/setting/a7c_boot/sd/` 旧副本时会停止并保留现场，避免混用不同引导布局。

## 备份、失败与卸载

相机持久写入白名单固定为 `/setting/a7c_boot/` 下六个引导文件及 `/etc/ld.so.preload`。写入前保存七个路径的有/无状态、原字节、SHA-256 和原权限，再从本地备份重新读回核验。记录在 `backups/install_.../manifest.json` 和 `journal.json`。

全部 RAM 暂存文件通过 SHA-256/字节检查后才写引导；六件再次完整回读后才最后激活 preload。旧的自身 preload 会在替换组件前先停用。中途失败不自动重放操作，日志区分“新 preload 尚未尝试激活”和“激活结果不确定”。

`--rollback-on-failure` 是可选的显式回滚：仅在相机明确报告命令/校验失败时，按本事务备份恢复本事务已尝试改写的路径，preload 最后恢复。USB 错误或超时不触发此回滚；它不是断电事故的恢复工具。

卸载只删除 profile 中已知源/目标哈希的六件，保留未知文件；仅移除自己的 preload 行，逐字节保留第三方行，不递归删除目录。SD 卡十件不会被卸载操作删除。服务正常清理并关闭后，需要关机、拔 USB、取下电池结束剩余 RAM 子进程。

## 离线测试

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_install_fw203.py -v
```

测试使用状态化相机 mock，覆盖最后激活、完整备份、中途部分写失败、显式备份回滚、错误固件无业务写、未知文件/第三方行保留、SD 十件/漏件、未知包和 unresolved 拒绝、本地校验零 USB。连接层有独立的 `test_fw203_transport.py`。

## 完成安装后的实机验收

先检查安装退出码 0、`installed-readback-verified` 与 `preload_active_verified=true`，保存备份和 journal。正常清理会话后关机、断 USB，安全弹出 SD 并插回相机；取电池等待约 30 秒后再开机，确认正常启动与 Mods 页。

已有案例的结果不自动代表本机通过；安装日志固定的 `not-performed` 等字段保持原样，人工观察单独写入报告。[先前安装经验](HARDWARE_TEST.md)包含两种驱动、超时定位和照片；[音效专项复测](SS001_HARDWARE_VALIDATION.md)记录这次修正的实机范围。新用户应逐步确认本机的首次/再次音效菜单、拍照保存和冷启动；任何异常立即停止。
