# 首次安装 v0.5.1 · 一代 Sony α7C / FW 2.03

> 旧版资料，仅适用于本页标明的版本。要安装或升级到 v1.0，请看 [v1.0 安装指南](V100_INSTALL.md)。

**v0.5.1 首次安装已通过[实机验证](V051_HARDWARE_VALIDATION.md)，无需先装旧版。** 仅供一代 `ILCE-7C`、机身显示 `Ver. 2.03`、确认机身没有插件底座的用户。

[下载首装完整包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/heads/main/artifacts/A7C-v0.5.1-FW2.03-Runtime.zip) · [让 AI Agent 按当前状态引导](AI_V051.md) · [v0.5.0 升到 v0.5.1](V051_UPGRADE.md)

> [!WARNING]
> 这是第三方插件。首次安装涉及机身持久文件，有异常启动或数据丢失风险。请备份照片、确保电量充足并使用稳定的数据线。型号、固件、旧安装经历或驱动状态不明时不要继续。也可选择[已收到首次安装成功反馈的 v0.5.0 路径](AI_INSTALL_V050.md)，再按[升级指南](V051_UPGRADE.md)更新。

**曾装过其他项目？** 先按[旧插件怎么处理](../KNOWN_ISSUES.md#旧插件怎么处理)备份并按原项目说明卸载，核实机身已恢复原厂运行状态、冷启动及拍摄回放正常。仅重置菜单或换空卡不满足首装条件。已正常运行本仓库 v0.4.0 音效修正版或 v0.5.0 的用户，请用对应的 SD 卡升级包。

## 1. 先在电脑上核验

以下以 Windows PowerShell、Python 3.10+ 为例。在电脑上下载完整仓库（GitHub **Code → Download ZIP**），解压后进入包含 `install_fw203.py` 的仓库根目录。仓库 `artifacts` 中已包含首装 ZIP，无需再下载一份。只下载成品 ZIP 的用户还需同一提交的安装器与校验文件。

首装包的说明已更新。请使用同一次下载的 ZIP 和[下载清单](../artifacts/SHA256SUMS.txt)。校验不符时请重新下载整份仓库，切勿跳过校验。以下命令按顺序分段执行。有报错、目录冲突或哈希不符就停止，不能跳过校验或覆盖旧目录。

```powershell
$zip = 'artifacts/A7C-v0.5.1-FW2.03-Runtime.zip'
$expected = (Get-Content -LiteralPath 'artifacts/SHA256SUMS.txt' | Where-Object { $_.EndsWith('  A7C-v0.5.1-FW2.03-Runtime.zip') }) -split '  '
if ($expected.Count -ne 2 -or (Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash -ne $expected[0]) { throw 'ZIP SHA-256 mismatch' }
if (Test-Path -LiteralPath 'output/v0.5.1-fw203') { throw 'Output directory already exists' }
Expand-Archive -LiteralPath $zip -DestinationPath 'output/v0.5.1-fw203'
```

在同一 PowerShell 窗口保留以下变量。所有安装阶段使用同一组包和 profile 参数，避免旧版默认路径。

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
$fw = @('--package', 'output/v0.5.1-fw203', '--profile', 'profiles/v0.5.1-fw203.json')
& $py install_fw203.py @fw --mode verify-local
```

应看到 **12 个目标和 10 个 SD 文件通过**。下一步仅在电脑准备依赖。工具会校验上游 v0.5.1 原包和连接工具文件，原包用于提供 PMCA 依赖。禁止运行原版 FW 2.00 安装程序或复制其插件。

```powershell
& $py -m pip install -r requirements-usb.txt
& $py tools/prepare_inputs.py --version v0.5.1 --download
```

## 2. 准备 SD 卡

在机身再次核对型号和固件。正常关机，等写卡灯熄灭，断开 USB、取电池等待约 30 秒后才取卡。把卡插入读卡器，在资源管理器核对盘符和容量。以下 `X:\` 必须换成实际读卡器根目录。备份和仓库都要放在电脑上。

```powershell
$card = 'X:\'
& $py -B inspect_sd.py --sd-dir $card
```

机主须确认从未安装过插件底座，或已按上文核实旧底座完整卸载。只读检查还须返回 `sd_version: null` 且未发现旧插件目录，才可执行下面的写卡步骤。读到版本号、发现冲突或无法确认机身状态时先停止。若上次已写卡但未完成机身安装，检查之前的备份和会话记录，不要重复写卡或把卡的状态当成机身安装成功。

```powershell
& $py install_fw203.py @fw --mode prepare-sd --sd-dir $card
& $py -B inspect_sd.py --sd-dir $card
```

核对返回的备份路径、`v0.5.1` 和 10 件。保持卡在读卡器中，供安装前再次核验。此时只准备了卡，尚未安装到相机。

## 3. 机身预检与安装

先看[连接注意事项](TRANSPORT.md)和[历史实测经验](HARDWARE_TEST.md)。将电池装回相机，用数据线连接电脑。手动核对正常模式和服务模式的设备身份，勿让 AI 自动替换驱动。出现「请检查所连接的设备」时，仍要以电脑识别和预检结果为准。

确认允许预检后再执行。预检会建立临时服务会话，涉及临时写入。每一步使用新的空会话目录。若超时、驱动不明、版本或工作区冲突，请停止并保留日志，勿绕过检查或自动重试。

```powershell
& $py install_fw203.py @fw --mode check-only --session-dir sessions/v051-check-001
```

仅当预检成功、会话已正常清理、已按提示关机断开 USB 并取电池断电后，才重新连接。确认 SD 卡盘符和备份位置，并由机主明确同意写入后单独执行正式安装命令。

```powershell
& $py install_fw203.py @fw --mode install --sd-dir $card --session-dir sessions/v051-install-001 --confirm-install
```

## 4. 验收与异常处理

- 必须看到退出码 0、`installed-readback-verified` 和 `preload_active_verified` 为真。保留 `backups` 中的机身原件、清单和日志。异常中断时先保留现场，不重复运行。
- 会话正常结束后关机、断开 USB，取电池等约 30 秒。安全弹出 SD 卡，装卡及电池，冷启动后等 **20–30 秒** 再按 MENU。按[开机检查](V051_UPGRADE.md#开机检查)验证校色、触控、背屏与 EVF、拍照回放和再一次冷启动。
- 首装异常或需要卸载时先看[备份、失败与卸载](INSTALLER.md#备份失败与卸载)。只在确认本机状态和原始备份后按同版包与 profile 处理。SD 双插件回退包不能撤销机身安装。发现闪屏、重启或卡住请停止并[反馈脱敏记录](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/new)。
