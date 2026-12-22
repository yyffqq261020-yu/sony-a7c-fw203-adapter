# AI Agent 协助安装 · 一代 α7C FW 2.03 v1.0

基于 [waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin) 的中文标准包。只操作本次 FW 2.03 完整包。请先看[安装与卸载](V100_INSTALL.md)、[实测范围](V100_RELEASE.md)和[已知问题](../KNOWN_ISSUES.md)。

**操作前先确认版本。** 使用旧版说明维护原有环境时，请分别回到 [v0.4.0 SS001](AI_INSTALL_V040.md)、[v0.5.0](AI_INSTALL_V050.md) 或 [v0.5.1](AI_V051.md)。不要用仓库根目录的旧工具处理 v1.0。

## 可复制给 AI Agent

```text
请协助我使用 https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter 的一代 Sony α7C FW 2.03 插件 v1.0。
先确认目标是首装、升级、查询、卸载还是重装，核对 ILCE-7C、机身 Ver. 2.03、旧版来源和已装的选装模块。
不能确认机身或卡上文件来源、存在其他项目底座、遇到启动保护或上次写入中断时，先停下核实。不要自行删除文件、强行重试或刷固件。

读取同一版本的 docs/V100_INSTALL.md、docs/V100_RELEASE.md 和 artifacts/SHA256SUMS.txt。
只使用 a7c-open-plugin-v1.0-sd-boot-FW2.03.zip，SHA-256 应为
2bd8ebfdf524d8e859328d0c81156b0e4809810b1cb3ad0b8e8e2c037964102b
完整解压，进入 v0.3-sd-boot，阅读 MANUAL_INSTALL.md、DEPLOY_FOR_AGENT.md 和 UPGRADE_AND_FAQ.md。先做 [1] 离线检查。
说明覆盖范围、手动备份和卸载限制。修改驱动、写卡、连接相机、安装、卸载前分别等我确认。不能操作电脑时，一次只指导一步。
首装或升级先用读卡器准备原卡，安全弹出后装回相机，再更新机身。Windows 体检通过后可在同一会话继续安装，只体检请选 [0] 结束。
体检和状态查询会暂存连接文件。每次独立会话结束先确认 USB 关闭和读写停止，再按手册正常关机断开并取电池至少 30 秒。
卸载会清空整个机身项目目录，包含其中未知文件，不会恢复旧版本。不要代我确认。
只用六个默认插件。若卡上有原有选装文件，先停下核实，勿自动清理。
出错或结果不明时停止，不强制断电、不重复写入。请分开记录程序输出、我的机身反馈和待确认项，不上传完整日志。
```

**人像柔肤（SoftSkinMenu）和 OpenGate 3:2 暂不发布。** 两个可选插件会分别进行 FW 2.03 实机测试，验证通过后再更新。
