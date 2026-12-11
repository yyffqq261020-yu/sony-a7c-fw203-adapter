# FW 2.03 候选安装入口

`install_fw203.py` 使用 `fw203_transport.py` 的 Jiritsu 连接层。默认只验证本地包，不接触 USB。本次尚未执行相机连接或安装，离线测试不能证明真机功能已通过。

**未实机测试，仅模拟通过。** 本项目为 waisiwei17 主仓库 v0.4.0 的 2.03 移植，感谢原作者与提供 2.03 参考的 tinthien7918。原版教程见 [v0.4.0 手动指南](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.4.0/docs/MANUAL_INSTALL.md) 和 [使用/升级说明](https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.4.0/docs/UPGRADE_AND_FAQ.md)。原教程针对 FW 2.00，本页补充本移植版的 2.03 操作差异。

使用已适配成品时，将 `artifacts/A7C-v0.4.0-FW2.03-Runtime-Experimental.zip` 解压到仓库根目录下的 `output/v0.4.0-fw203-final/`。源码、安装器与依赖仍在本仓库中。

以下命令均在仓库根目录执行。先准备本地输入并建立 USB 虚拟环境：

```powershell
python tools/prepare_inputs.py --download
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-usb.txt
```

然后在项目目录验证完整适配包：

```powershell
.\.venv\Scripts\python.exe install_fw203.py --package output/v0.4.0-fw203-final --mode verify-local
```

它检查 profile 中的 11 个目标 SHA-256、已知容器的结构与校验和、ARM ELF 头/表边界，以及 SD 运行文件的四个别名。任何 `unresolved` 项、漏件、未知插件或不一致都会停止。

## 准备 SD 卡

此候选保留 v0.4.0 的引导与 SD 同步逻辑，只修改固件锁和已核对的运行时位置。本工具统一准备并校验 **完整九件**：

| 目录 | 文件 |
| --- | --- |
| `mods/` | `MenuTouchFull.mod`、`LookPicker.mod`、`AspectCrop.mod`、`ShutterSound.mod` |
| `ZVC/` | `a7c_extra_11.bin` |
| `a7c_boot/` | `core.bin`、`mlv2.req`、`mlv2_guard`、`zvc_fl4.ko` |

将示例 `X:\` 改为实际读卡器盘符；工具不会自动选盘：

```powershell
.\.venv\Scripts\python.exe install_fw203.py --mode prepare-sd --sd-dir X:\
```

会先完整备份这九个目标的有/无状态和已有字节，再写卡并逐文件回读。备份与记录位于 `backups/sd_.../`；照片目录与其他 LUT 不在写入范围。卡内原有 `A7C_OFF` 会保留并在报告中列明。

## 连接与相机操作

`tools/prepare_inputs.py` 会把固定 toolkit 与原版发布包中的 PMCA 源码准备到被忽略的本地目录。USB Python 依赖见 `requirements-usb.txt`。相机操作前需按 [TRANSPORT.md](TRANSPORT.md) 核对实际驱动。本脚本不安装或替换驱动。

| 模式 | 行为 |
| --- | --- |
| `check-only` | 检查双固件版本、内核、`/tmp_bt`、冲突与引导状态 |
| `status` | 读取相同状态和六个引导文件/预加载文件的存在与哈希 |
| `install --confirm-install` | 备份旧六件和 preload，暂存与回读，写六件，最后激活 preload |
| `uninstall --confirm-uninstall` | 备份后只移除已知哈希文件与自身 preload 行 |

`check-only/status` 的业务读取仍通过需要临时写 `/tmp/jiritsu` 的 Jiritsu 启动流程，不能称为相机端零写入。所有相机操作都在同一个服务 callback 内完成。USB 超时不会自动重试。

先执行连接体检（本次没有运行）：

```powershell
.\.venv\Scripts\python.exe install_fw203.py --mode check-only --session-dir sessions/a7c-check-001
```

体检通过后，明确决定安装时使用：

```powershell
.\.venv\Scripts\python.exe install_fw203.py --mode install --confirm-install --sd-dir X:\ --session-dir sessions/a7c-install-001
```

提供 `--sd-dir` 时，连接相机之前还会检查卡内九件哈希；不提供时，相机安装记录仍明确要求另行准备完整卡。预检发现参考项目曾使用的 `/setting/a7c_boot/sd/` 旧副本时会停止并保留现场，避免混用不同引导布局。

## 备份、失败与卸载

相机持久写入白名单固定为 `/setting/a7c_boot/` 下六个引导文件及 `/etc/ld.so.preload`。写入前保存七个路径的有/无状态、原字节、SHA-256 和原权限，再从本地备份重新读回核验。记录在 `backups/install_.../manifest.json` 和 `journal.json`。

全部 RAM 暂存文件通过 SHA-256/字节检查后才写引导；六件再次完整回读后才最后激活 preload。旧的自身 preload 会在替换组件前先停用。中途失败不自动重放操作，日志区分“新 preload 尚未尝试激活”和“激活结果不确定”。

`--rollback-on-failure` 是可选的显式回滚：仅在相机明确报告命令/校验失败时，按本事务备份恢复本事务已尝试改写的路径，preload 最后恢复。USB 错误或超时不触发此回滚；它不是断电事故的恢复工具。

卸载只删除 profile 中已知源/目标哈希的六件，保留未知文件；仅移除自己的 preload 行，逐字节保留第三方行，不递归删除目录。SD 卡九件不会被卸载操作删除。服务正常清理并关闭后，需要关机、拔 USB、取下电池结束剩余 RAM 子进程。

## 离线测试

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_install_fw203.py -v
```

测试使用状态化相机 mock，覆盖最后激活、完整备份、中途部分写失败、显式备份回滚、错误固件无业务写、未知文件/第三方行保留、SD 九件/漏件、未知包和 unresolved 拒绝、默认零 USB。连接层有独立的 `test_fw203_transport.py`。
