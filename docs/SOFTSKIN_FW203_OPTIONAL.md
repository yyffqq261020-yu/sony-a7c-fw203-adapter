# 可选实验：SoftSkinMenu / 一代 α7C FW 2.03

**主项目：[waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)。** 本模块由 [@reproducepark 的社区 PR #5](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/5) 提供 FW 2.00 原始实现；本仓库依据 [tinthien7918 的 FW 2.03 研究](https://github.com/tinthien7918/sony-a7c-lut-and-menu) 将它单独适配至 FW 2.03，由 [@yyffqq261020-yu](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter) 维护移植。感谢以上作者及参与实测的朋友。**它不属于默认五模块包，不需要重新刷入底座。**

## 测试范围与下载

2026-12-12，一台此前由本仓库 v0.4.0 升至 v0.5.0 的一代 `ILCE-7C`、屏幕显示 `Ver. 2.03`，在现有 SD 卡上**只新增**此模块后，测试者报告：原五模块正常；原厂「柔肤效果」菜单首次及再次进入、退出正常；柔肤开启和设回「关」后各拍一张 JPEG，照片均能在相机回放；断电冷启动后仍能进入菜单，柔肤显示「关」，拍照与回放正常。电脑端核对了新增模块及原 10 个运行文件的哈希。[详细证据边界](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/docs/SOFTSKIN_FW203_TEST_RECORD.md)。

**没有模特，未做同场景人脸 JPEG 开/关效果对照。** 因此只确认入口与基本拍照链路，不宣称柔肤影像效果、其它机身、首次整包安装或长期稳定性已通过。本包仍标为**可选候选**。上游 FW 2.00 版也以[独立可选实验包](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.5.0)发布。

- 下载：[FW 2.03 独立可选候选 ZIP](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/raw/refs/heads/main/artifacts/A7C-v0.5.0-FW2.03-Optional-SoftSkinMenu-Candidate.zip)。核对仓库 [SHA256SUMS.txt](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/artifacts/SHA256SUMS.txt) 中的 ZIP 哈希。
- `SoftSkinMenu.mod` SHA-256：`03a9983b75fee15fa342414f2a43e5e77ce7eaf27ec7b19f9dc632c22e56f181`，大小 304 字节。
- 原项目 FW 2.00 模块 SHA-256：`cb01b0365fe550f776161b5c57c140f173916a4b2cb8d975db6436a92ca48931`；**不能直接复制到 2.03 卡上**。

## 只给已有 v0.5.0 / FW 2.03 底座的机身试用

1. 在相机屏幕确认一代 `ILCE-7C`、原厂 `Ver. 2.03`，并确认本仓库 v0.5.0 的 Mods 和原有五模块正常。若是从未安装过插件的机身，先按[主安装说明](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/docs/INSTALLER.md)处理；本可选包**不是首次安装器**。
2. 关机、断开 USB、取电池约 30 秒，再将 SD 卡插入电脑读卡器。核对卡上原 10 件与本仓库 v0.5.0 完整运行包的 `sd_card_files/` 对应文件哈希全部一致：`mods/` 五件、`a7c_boot/` 四件、`ZVC/` 一件。任一不符或已有同名 `SoftSkinMenu.mod`，先停止调查，不覆盖。备份原 10 件及个人照片。
3. 校验可选 ZIP 与包内 `sd_card_files/mods/SoftSkinMenu.mod` 哈希。**只把这一件文件**复制到 SD 卡 `mods/SoftSkinMenu.mod`，读回核对哈希；不要把上游 FW 2.00 包混入，也不要覆盖其它文件。
4. 安全弹卡，装回电池冷启动。先确认拍照界面、Mods 和原五模块正常。进入「相机设置 1 → 拍摄辅助（Shooting Assist）→ 14/14」，找「柔肤效果」。若暂时不显示，退出 MENU 后重新进入一次。先只进入/退出，确认按键仍响应；再重复一次。
5. 只有前一步正常，才尝试一个柔肤等级并拍摄单张 JPEG、回放确认。测试完**在菜单中明确设回「关」**，再次进入确认；断电冷启动后再检查菜单仍显示「关」、拍照与回放正常。要判断实际效果，需用同场景人脸、相近光线和构图比较开/关 JPEG；本仓库尚无此证据。

任何闪屏、重启、黑屏或按键失灵都应立即停测，不反复点击。能进入菜单时，**先把柔肤设回「关」再移除模块**。如果菜单无法打开、无法确认已关闭，先不要把“移除模块”当成清除柔肤设置的方法；记录现象并在[本仓库 Issues](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues)求助。若只是新增模块导致启动异常且从未开启柔肤，可断电取出 SD 卡，在读卡器中移走 `mods/SoftSkinMenu.mod` 后冷启动回退；不要修改其它 10 件。

## 复现与署名

适配源码在 [`research/softskin_fw203_candidate.py`](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/research/softskin_fw203_candidate.py)，局部 ARM 回归在 [`tests/test_softskin_fw203.py`](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/tests/test_softskin_fw203.py)。构建需自行提供 SHA 匹配的[上游原模块](https://github.com/waisiwei17/sony-a7c-open-plugin/tree/v0.5.0/experimental/soft_skin_menu_fw200)与合法获取的原厂 FW 2.03 `viewUnified2.so`；本仓库不分发 Sony 固件。

```powershell
python research/softskin_fw203_candidate.py --source <FW200-SoftSkinMenu.mod路径> --firmware <FW203-viewUnified2.so路径> --output output/softskin-fw203-candidate/SoftSkinMenu.mod
```

**严格非商业用途；严禁收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。** 再分发时须保留主项目、社区贡献者、FW 2.03 参考和本移植仓库署名及随包许可。Sony、α7C、ILCE-7C 为 Sony Corporation 的商标或注册商标；本项目与索尼公司无关。
