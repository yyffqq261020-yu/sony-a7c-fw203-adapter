# 给 Codex 的 FW 2.03 安装协助指令

**这是 v0.4.0 的历史安装指令。当前新装或升级请使用 [v0.5.0 安装指令](AI_INSTALL_V050.md)。** 以下内容仅供维护旧版时查阅，并须先阅读[实机记录](SS001_HARDWARE_VALIDATION.md)。当前 [安装说明](INSTALLER.md)使用 v0.5.0 命令，不能直接套用到 v0.4.0。

```text
请协助我使用公开仓库 https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter 安装一代 Sony ILCE-7C 原厂 FW 2.03 的 v0.4.0 插件移植版。

先读仓库最新 README.md、KNOWN_ISSUES.md、SOURCES.json、artifacts/SHA256SUMS.txt、docs/INSTALLER.md、docs/TRANSPORT.md、docs/SS001_HARDWARE_VALIDATION.md，并记录实际提交号。只使用标为 Runtime-SS001-Validated 的新 ZIP；旧 Runtime-Experimental ZIP 的快门音效有实机死机记录，历史 Candidate 包仅供追溯。不得用旧包、旧安装器或跳过哈希/固件锁。

先问我相机是否已经安装过插件、是否正常开机、机身是否确为一代 ILCE-7C，以及屏幕版本是否为 Ver. 2.03。若已安装，先核对现状与已有备份/journal，避免重放首次安装；若机型或固件不符，停止。

在独立目录获取最新仓库。保留已有 output、backups、sessions、用户改动，不强制重置。下载推荐包，按 SHA256SUMS.txt 检查 ZIP 的实收 SHA-256；解压到 output/v0.4.0-fw203-final/，再执行 install_fw203.py --mode verify-local --package output/v0.4.0-fw203-final --profile profiles/v0.4.0-fw203.json。确认 11 个目标组件与 SD 九件结构全部通过，尤其 ShutterSound.mod 的 SHA-256 为 5d1c7eac295e466ef1579fff37f746b9f7e02496a1c033cd2805c94df11d270b。校验失败即停止，不自行改 profile 或组件。

可运行 tools/prepare_inputs.py --version v0.4.0 --download 准备固定原版输入、PMCA 与 toolkit；显示原版 ZIP 外层 SHA 变化时检查脚本支持的两份已核验包，不关闭校验。建立项目虚拟环境并安装 requirements-usb.txt，检查 pip 依赖。任何来源或下载校验异常都先停止。

动 SD 前请明确盘符和内容，备份并核对原卡。运行 install_fw203.py --mode prepare-sd --package output/v0.4.0-fw203-final --profile profiles/v0.4.0-fw203.json --sd-dir <明确盘符>，保存 backups 中的备份与回读记录。脚本只处理 mods 四件、ZVC 一件、a7c_boot 四件。不要猜盘符、格式化卡或清理照片。

连接相机前按 docs/TRANSPORT.md 核对 USB 设备 VID/PID、接口与驱动。正常大容量存储 054C:0D29 和服务模式 054C:0336 是两种身份；成功案例均使用 libusb-win32 1.4.0.0。驱动变更应由我在设备管理器/Zadig 中确认并手动操作，你只读复核。超时要保存日志并定位，不自动重试。check-only 虽然只读业务状态，Jiritsu 启动仍会暂存 /tmp/jiritsu，不能称为零写入。

当本地包、SD 回读、驱动和机型版本都通过后，先运行一次带独立 --session-dir、--package output/v0.4.0-fw203-final 和 --profile profiles/v0.4.0-fw203.json 的 check-only。审阅预检输出、现有 preload 与可能冲突；任何版本不符、未知状态、部分完成的旧事务都停止。若确认为首次安装并由我明确决定执行，才运行 install_fw203.py --mode install --confirm-install --package output/v0.4.0-fw203-final --profile profiles/v0.4.0-fw203.json --sd-dir <明确盘符> --session-dir <新目录>。记录七路径备份、六件逐件回读、最终 preload 状态与 journal。USB 超时或状态不确定时不要自动回滚或重复安装。

正常结束后关闭连接，关机、拔 USB、取电池约 30 秒，再插 SD 冷启动。按步骤确认拍照界面、Mods、Aspect Crop、Look Picker、音效菜单第一次进入/退出、第二次进入/退出、一次音效或快门、照片回放保存，最后再断电冷启动复查。每步有异常就停止，不反复点击或压力测试。单机短测不能宣称普遍稳定。

最后给我 REPORT.md：实际仓库提交、ZIP/模块哈希、机型固件、依赖和驱动、SD/机身备份位置、每个步骤的真实结果、日志与未验证范围。区分脚本校验、相机日志和我的主观观察；不要把未执行步骤写成通过。保留上游 waisiwei17、2.03 参考 tinthien7918 与连接项目 dino2048 的署名。
```
