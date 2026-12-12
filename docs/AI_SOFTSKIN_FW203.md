# 给 Codex 的可选柔肤模块试用指令

将下面整段发给能读取本地 SD 卡的 Codex。**这只适用于已运行本仓库 v0.5.0 / FW 2.03 的一代 ILCE-7C；不是首次安装或默认五模块更新。**

```text
请协助我分阶段试用 https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter 的 FW 2.03 独立可选 SoftSkinMenu 候选。先阅读仓库最新 README.md、docs/SOFTSKIN_FW203_OPTIONAL.md、docs/SOFTSKIN_FW203_TEST_RECORD.md、KNOWN_ISSUES.md、artifacts/SHA256SUMS.txt 和包内许可/署名，记录实际 Git 提交和 ZIP/模块 SHA。不要使用原项目的 FW 2.00 SoftSkinMenu.mod，也不要将本候选混入默认五模块安装包。

先请我在机身屏幕确认一代 ILCE-7C、Ver. 2.03，已有本仓库 v0.5.0 的 Mods 和五模块正常；关机、断 USB、取电池约 30 秒后插 SD 读卡器。只读确认卡上原 10 件与仓库 v0.5.0 完整运行 ZIP 的 sd_card_files/ 全部逐字节一致、原无 SoftSkinMenu.mod；任何不符就停止，不修改。备份原 10 件并回读验证；核对可选 ZIP 的 SHA256SUMS 和包内模块 SHA 03a9983b75fee15fa342414f2a43e5e77ce7eaf27ec7b19f9dc632c22e56f181；只复制 sd_card_files/mods/SoftSkinMenu.mod 到 SD:/mods/，再次核对模块及原 10 件。不要操作 USB 安装或 Sony 固件。

由我安全弹卡并冷启动；按顺序检查拍照界面/旧五模块、柔肤菜单第一次进入退出、第二次进入退出，再测试一个柔肤等级的单张 JPEG 回放。每关口等我回答，任何闪屏、重启、黑屏或按键失灵立即停测，不反复点击。若选择过柔肤等级，必须在移除模块前从菜单设回「关」，重新进入确认，并在断电冷启动后复核；菜单无法打开时，不要把删除模块说成已清除设置。区分电脑端直接校验、我的现场反馈和仍未验证的效果；无同场景人脸 JPEG 对照就不能宣称实际柔肤效果通过。GitHub 发布和修改不在这次试用任务内。
```

上游贡献者为 [@reproducepark](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/5)；主项目为 [waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)。本移植版说明、非商业约束和回退步骤以[可选模块说明](SOFTSKIN_FW203_OPTIONAL.md)为准。
