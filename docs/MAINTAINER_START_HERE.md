# 维护者从这里开始

本仓库是 [waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin) 的一代 ILCE-7C / FW 2.03 移植。当前推荐版本为 **v0.5.0**；v0.4.0 保留用于升级与历史验证。仓库中的 `artifacts/` 是已发布的成品，不是源代码工作目录。

## 五分钟找到入口

| 问题 | 文件 |
| --- | --- |
| 哪些上游发布包、哈希与 SD 布局被审核过？ | `release_catalog.py`、`SOURCES.json` |
| 具体哪些二进制位置被修改？ | `profiles/v0.4.0-fw203.json`、`profiles/v0.5.0-fw203.delta.json` |
| 安装器实际读取哪份规则？ | `profiles/v0.5.0-fw203.json`，即完整展开的 profile |
| 如何离线适配、封包？ | `adapter.py`、`tools/package_runtime.py` |
| 如何校验包、准备 SD、连接相机？ | `install_fw203.py`、`fw203_transport.py` |
| 对证据、故障和实机结果如何追溯？ | `evidence/`、`docs/V050_ADAPTATION.md`、`docs/V050_HARDWARE_VALIDATION.md`、`KNOWN_ISSUES.md` |

`SOURCES.json` 还包含打包时的历史测试统计与状态文字；这些不是持续更新的仪表盘。来源哈希由本仓库测试与 `release_catalog.py` 交叉核对，当前实机结论以版本验证文档为准。

安装器只读取**完整展开**的 profile，不在相机操作时动态继承旧版规则。`tools/compose_profile.py` 是离线维护检查：证明 v0.5.0 的前 11 件与 v0.4.0 字节规则相同，唯一新增 ScreenCal。改动共用规则时，先审核两版 profile 和对应二进制证据；不要直接更新增量哈希使检查通过。

## 数据流与边界

1. `tools/prepare_inputs.py --version v0.5.0 --download` 准备固定上游输入并核对 SHA-256，不接触相机。
2. `adapter.py audit --source <已核对输入目录> --profile profiles/v0.5.0-fw203.json` 只审计；`adapt` 还需要显式 `--output <新目录>`。任何未知源字节或未解决规则都停止。
3. `tools/compose_profile.py --check` 检查版本化规则；`tools/package_runtime.py --version v0.5.0 --package <适配输出> --output <新 ZIP>` 封包。不要覆盖 `artifacts/` 中已发布的 ZIP。
4. `install_fw203.py --mode verify-local --package <解压目录> --profile profiles/v0.5.0-fw203.json` 仅验证本地成品。其余模式会准备 SD 或进入 USB 流程，见 [安装说明](INSTALLER.md)。

`--version`、`--profile` 和 `--package` 在入口处显式选择。文件名包含 `v0.5.0` 或目录里有 `ScreenCal.mod` 都不能代替来源校验。`release_catalog.py` 只负责版本、路径和布局的映射；实际补丁和每件目标 SHA-256 仍以 profile 为准。

## 验证阶梯

```powershell
python tools/compose_profile.py --check
python tools/test_suite.py
python tools/test_suite.py --require-complete
```

普通测试可以在公开仓库中运行，但缺少未入库的固件/上游样本时会跳过研究测试；末尾 `skipped` 数值必须随结果报告。`--require-complete` 在任何跳过时返回非零，供拥有完整私有样本的维护者使用。完整回归还需用固定原始样本重建、逐件比对目标 SHA-256、执行 `verify-local`，并分别确认 v0.4.0 与 v0.5.0 的 SD 布局。离线模拟和哈希通过不等于新的相机实测。

## 修改安全边界

- 相机写入白名单、备份顺序、逐件回读和最后激活 preload 位于 `install_fw203.py`。修改这些路径前需针对异常退出、USB 超时和回滚建立状态化测试；不要因为离线 mock 通过就扩大实机结论。
- `fw203_transport.py` 涉及服务模式与临时 loader；即使 `check-only` 也会发生临时写入。测试只用 mock，实机步骤遵照 [传输说明](TRANSPORT.md)。
- 新版本不是改一个版本号：需固定上游 ZIP 哈希，重新审查新增和改变的二进制，更新 profile、回归测试、成品清单与实机记录。
- 已发布 ZIP 与 `artifacts/SHA256SUMS.txt` 是历史证据。生成器中的说明可更新，但不要悄悄重打包并沿用旧哈希或旧实机结论。
- `SOURCE_MANIFEST.sha256` 记录 Git 索引中的规范化文件字节。Windows 检出的 `.ps1` 可能因 CRLF 转换与 Git blob 哈希不同；验证发布源码时应按 Git blob 或 GitHub Raw 字节核对。

## 仍值得继续简化

`install_fw203.py` 目前把离线校验、SD 准备和相机事务放在单文件。下一步可先把**无副作用的验证与布局解析**移到独立模块，保持公开函数和相机事务顺序不变；再以完整回归与实机候选验证评估是否拆分相机写入状态机。历史研究脚本在 `research/` 和 `evidence/`，不参与默认安装路径。
