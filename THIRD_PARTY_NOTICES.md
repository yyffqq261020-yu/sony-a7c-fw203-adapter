# 致谢与第三方上游许可声明（Acknowledgements & Third-Party Notices）

本项目得以落地，离不开开源相机逆向与微单插件社区诸多先行者的研究、工具与公开文档。
以下完整列出本项目参考、研究或按原许可证封装调用的上游开源项目，致以诚挚感谢，并严格保留其原始版权与许可声明。

---

## 一、上游参考与依赖仓库总表

| 上游仓库 | 参考快照 Commit | 原始许可证 | 本项目致谢与使用范围 |
| --- | --- | --- | --- |
| [`ivica00/bionz-x-research`](https://github.com/ivica00/bionz-x-research) | `5fcef14f` | **MIT**（宿主机仿真器为 **GPL-2.0**） | 感谢其开创性的 SMOD v2 / `mlv2` 模块加载架构、`MenuTouchFull` 思路与仿真沙盒参考。 |
| [`harrisonzhenghanyu-web/a7c-look-picker`](https://github.com/harrisonzhenghanyu-web/a7c-look-picker) | `343c6199` | **PolyForm Noncommercial 1.0.0**（其 `vendor/zvc_fl4.ko` 按原 `NOTICE` 以 **MIT** 分发） | 感谢其率先在 α7C FW 2.00 真机验证 `zvc_fl4.ko` 实时色彩管线与独立悬浮层路径。 |
| [`dino2048/ZV-E10-Custom-LUT`](https://github.com/dino2048/ZV-E10-Custom-LUT) | `a30b0180` | **GPL-3.0**（早期 MIT 分支衍生出 `zvc_fl4.ko`） | 感谢其开创性的 `zvc_fl4` 实时 LUT 管线、`FD_*` 协议与微调 / `/ZVC/` 热导入设计思路。 |
| [`dino2048/zv-e10-toolkit`](https://github.com/dino2048/zv-e10-toolkit) | `c7dc46e6` | **MIT** | 感谢其 Windows 下 Sony USB Service Mode 长度分帧修复（`zve10_senser.py`）与单线程安全会话规范。`vendor_usb/zve10_senser.py` 完整保留其 MIT 许可。 |
| [`ma1co/Sony-PMCA-RE`](https://github.com/ma1co/Sony-PMCA-RE) | `a82f5baa` | **MIT** | 感谢开源索尼相机 USB 逆向基石项目 `Sony-PMCA-RE`。`vendor_usb/pmca/` 仅封装其纯 Python MIT USB 传输层并完整保留原许可。 |
| [`nolan2628/ZVE10-Plugin`](https://github.com/nolan2628/ZVE10-Plugin) | `b5ebe44b` | **GPL-3.0** | 感谢其在 Cortex-A5 `softfp` / `GLIBC` ABI 校验规范方面的工程经验参考。 |
| [`PCIEARIA/A6400-Extra-Menu`](https://github.com/PCIEARIA/A6400-Extra-Menu) | `542bac01` | **PolyForm Noncommercial 1.0.0** | 感谢其在 BIONZ X 原生菜单与纯 RAM 注入领域的早期探索与经验总结。`Required Notice: Copyright 2026 A6400 Extra-Menu contributors.` |
| [`jbera123/sony-a7c-jerry`](https://github.com/jbera123/sony-a7c-jerry) | `3f8b2d5a` | **PolyForm Noncommercial 1.0.0** | 感谢其基于本项目适配 α7C 的早期探索与纯 RAM 快门音效行替换思路参考。 |
| [`AlphaPrism-dev/prism-mods`](https://github.com/AlphaPrism-dev/prism-mods) | `14965ae2` | **MIT** | 感谢其在 BIONZ X Open Gate 传感器模式研究方面的参考思路。 |
| [`751K/sony-look-bridge`](https://github.com/751K/sony-look-bridge) | 社区参考 | **MIT**（代码与工具方法；附带第三方相机配置数据不涵盖 MIT） | 感谢其在索尼创意外观参数对比与管线对齐方法方面的开源研究参考。 |
| [`abpy/FujifilmCameraProfiles`](https://github.com/abpy/FujifilmCameraProfiles) | 社区参考 | **CC BY-NC-SA 4.0** | 感谢社区整理的富士胶片模拟风格参考资料（遵循非商业、署名与同协议共享原则）。 |
| [`zxc8023xiao-cell/a7c-look-focus-dualexp`](https://github.com/zxc8023xiao-cell/a7c-look-focus-dualexp) | 社区参考 | **MIT** | 感谢其分享的 `FocusDist` 屈光度闭环对焦包围思路、写卡丢脉冲重试与稳定窗实证经验（`FocusBracket.mod` 致谢参考）。 |

---

## 二、随发布包分发的上游 MIT 组件完整许可声明

以下 MIT 版权与许可声明适用于随本仓库及发行包一同分发的上游 MIT 组件：

1. **`bionz-x-research` (`mlv2` / SMOD v2 架构参考与衍生)**：`Copyright (c) 2026 ivica00` (MIT License)
2. **`zvc_fl4.ko`（源自早期 MIT `ZV-E10-Custom-LUT` commit `12c8fa4f` 与 `a7c-look-picker` α7C FW 2.00 锚点，已在 `v1.0` 由协作者 `jerry / @jbera123` 升级两代 Grid 回收与零栈 Gamma 路径，并在 `v1.2.0` 修复实时取景 3D-LUT SRAM 按需写入消除 EVF 跳动横线，仅通过 `write(2)` fd 与用户态 `.mod` 隔离）与 `zve10_senser.py` (`zv-e10-toolkit`)**：`Copyright (c) 2026 dino2048` & `Copyright (c) 2026 Sony a7C (ILCE-7C) Open Plugin Project Contributors` (MIT License)
3. **`Sony-PMCA-RE` (`pmca/` USB 通信层)**：`Copyright (c) 2015 ma1co` (MIT License)
4. **`OpenGate32.mod`（`OpenGate 3:2` 开放式取景插件）**：由协作者 **`jerry`（[@jbera123](https://github.com/jbera123)）** 贡献并经项目安全加固，`Copyright (c) 2026 jbera123` & `Sony a7C Open Plugin Project Contributors`（Clean-Room **MIT License**，致谢 `ivica00/bionz-x-research` 与 `AlphaPrism-dev/prism-mods` `14965ae2`）。
5. **`RearLcd60fps.mod`（`背屏 60fps` / `Rear LCD 60fps` 插件）**：`Copyright (c) 2026 Sony a7C (ILCE-7C) Open Plugin Project Contributors`（Clean-Room **MIT License**，致谢 `ivica00/bionz-x-research` `E0740` 概念来源）。
6. **`FocusBracket.mod`（`对焦包围` / `Focus Bracket` 插件）**：`Copyright (c) 2026 Sony a7C (ILCE-7C) Open Plugin Project Contributors`（Clean-Room **MIT License**，单模块零线程零 Hook 重构；致谢协作者 **`@yj455211`** 在 α7C FW 2.00 实机验证 OSAL 对焦/快门/`AF/MF HOLD` 注入协议，以及社区 MIT 项目 **`zxc8023xiao-cell/a7c-look-focus-dualexp`** 提供的 `FocusDist` 屈光度闭环对焦包围思路与稳定窗经验）。
7. **`RecTally.mod`（`录制红框` / `Rec Frame` 插件）与 `HistLevel.mod`（`直方图+水平仪` / `Hist + Level` 插件）与 `AspectCrop.mod`（构图遮罩与无损裁切）**：`Copyright (c) 2026 Sony a7C (ILCE-7C) Open Plugin Project Contributors`（Clean-Room **MIT License**）。
8. **社区生态与贡献致谢**：
   - **`GalleryTouch.mod`（回放全触控与真·双指捏合缩放，PR #20）**：由 **[@reproducepark](https://github.com/reproducepark)** 贡献（按本仓库 **PolyForm Noncommercial 1.0.0** 授权；`v1.2.0` 起已纳入默认核心插件预装，初始 OFF，完整源码保留于 `experimental/gallery_touch_fw200/`）。
   - **`CardPick`（导片）**：[`niubima948-ctrl/CardPick`](https://github.com/niubima948-ctrl/CardPick) — 由 **[@niubima948-ctrl](https://github.com/niubima948-ctrl)** 开发（**PolyForm Noncommercial 1.0.0**，严格非商用，外部独立 Android 配套工具，不随本包分发）。
   - **`SoftSkinMenu.mod`（柔肤菜单解锁，PR #5）与 `NativeT.mod`（USB Remote Transfer，PR #12）**：由 **[@reproducepark](https://github.com/reproducepark)** 贡献（按本仓库 **PolyForm Noncommercial 1.0.0** 发布，独立存放于 `experimental/`，请先阅读各自说明页后再于页底下载）。

```text
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 三、本仓库原创成果的署名、非商业与社区 `.cube` LUT 引用规范

1. **本仓库原创产出（[`LICENSE`](LICENSE) + [`NOTICE`](NOTICE)）**：
   - 本仓库文档、部署工具、UI 设计、α7C 色彩优化方案及预编译分发包采用 **PolyForm Noncommercial License 1.0.0**，**严禁任何商业用途**。
   - 任何引用、移植、二次开发或分发，均必须在显眼位置注明来源 **[https://github.com/waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)** 并保留 `Required Notice:` 声明。
2. **第三方开源 `.cube` 3D LUT 素材说明**：
   - 用户如自行使用 `a7c_pack_lut_bundle.py` 将社区开源 `.cube` LUT（例如采用 MIT 或 CC-BY-4.0 许可的公开胶片/电影模拟 LUT）打包进 SD 卡 `/ZVC/*.bin` 分享给他人进行非商业测试，请务必遵循原 `.cube` 作者的许可证要求，在旁附带 `CREDITS.txt` 注明原 LUT 仓库、作者姓名与许可证类型，切勿将他人的开源 LUT 当作自有商业素材售卖。

## 四、FW 2.03 移植版补充署名

- [v1.0 中文六插件版](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v1.0)的功能、原始底座与插件来自 [waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)。上文保留原作者的完整声明。提到的社区工具和可选模块不随本适配版 v1.0 完整包分发。
- FW 2.03 v1.0 另附[独立选装包](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/docs/V100_OPTIONAL.md)。人像柔肤来自 [@reproducepark 的 PR #5](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/5)，适用 PolyForm Noncommercial 1.0.0。[OpenGate 3:2](https://github.com/waisiwei17/sony-a7c-open-plugin/tree/v1.0/experimental/open_gate_fw200) 由 jerry / @jbera123 贡献，保留上述 MIT 许可与版权。感谢 ivica00/bionz-x-research、AlphaPrism-dev/prism-mods 和实测图提供者。七张实测图仅用于说明本版测试结果。
- 讨论群入口请参阅[原项目](https://github.com/waisiwei17/sony-a7c-open-plugin)。


- 屏幕校色 2.2.3 和菜单触控 3.5.4 移植自 [waisiwei17 的 v0.5.1](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.5.1)，原作者及贡献者保留原有权利。感谢提供双插件升级测试及 `docs/images/v051-fw203-upgrade-report.png` 实测汇总的机主。

- 本 FW 2.03 适配版的发布与维护：[@yyffqq261020-yu](https://github.com/yyffqq261020-yu)，仓库 [sony-a7c-fw203-adapter](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter)。转载、制作教程或再分发本移植版时，请在保留原作者署名的同时注明本移植仓库与维护者；这不改变原项目插件的作者与许可证。
- 本移植版的主项目、v0.5.0 功能和预编译插件来自 [waisiwei17/sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin)，原始许可证与 `NOTICE` 保留在仓库和成品包中。
- FW 2.03 移植研究参考 [tinthien7918/sony-a7c-lut-and-menu](https://github.com/tinthien7918/sony-a7c-lut-and-menu)。Sony USB Service Mode 连接实现另参考 [dino2048/zv-e10-toolkit](https://github.com/dino2048/zv-e10-toolkit)；其它上游贡献者仍按本文件前文列示。
- `docs/images/upstream-lookpicker-01-08-sony.jpg` 原文件为主项目 tag `v0.5.0` 的 `docs/assets/color_compare_01_08_sony.jpg`，用于展示原项目 Look Picker 的索尼创意外观对比，未作为本移植版 FW 2.03 实机验收图。版权及非商业条件遵循主项目。
- `docs/images/v050-fw203-screen-cal-real-test.jpg` 为本移植版单机短测的实机照片，感谢测试者提供；图片只证明屏幕校色面板可见。
- `docs/images/v040-second-camera-*.jpg` 为另一位群友提供的三张 v0.4.0 / FW 2.03 实机照片；图片仅展示 Mods、Aspect Crop 与 Look Picker 界面，未附安装日志或机内版本照片。
- 独立可选 `SoftSkinMenu.mod` 的原始 FW 2.00 实现及公开源码来自 [@reproducepark 的主项目 PR #5](https://github.com/waisiwei17/sony-a7c-open-plugin/pull/5)，由 [waisiwei17 主项目](https://github.com/waisiwei17/sony-a7c-open-plugin) 作为社区可选实验包发布。本仓库 `research/softskin_fw203_candidate.py` 只将该模块移植到 FW 2.03 的已核对地址，发布维护者为 `yyffqq261020-yu`；FW 2.03 研究参考 `tinthien7918`。该记载仅适用于历史版本。v1.0 六插件包不含该选装模块。严格遵循原项目 LICENSE/NOTICE 和非商业、署名要求。
- [上游 v1.1.0](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v1.1.0) 的七个默认插件与两个独立选装由 yyffqq261020-yu 适配至 FW 2.03。对焦包围沿用上文 MIT 许可，感谢 @yj455211 和 zxc8023xiao-cell 的贡献。
- 感谢机主提供 v1.1.0 两张实机照片和一段无声滤镜操作视频。请尊重原拍摄者的权利。

- [上游 v1.2.0](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v1.2.0) 由 waisiwei17 与贡献者维护。感谢 @reproducepark 提供 Gallery Touch，感谢 waisiwei17 修复曝光补偿非零时的回放识别。原作基于 FW 2.00，本项目由 yyffqq261020-yu 适配至 FW 2.03。回放触控使用 AlphaPrism-dev/prism-loader 的 SMOD v2 打包工具（9db8837）。
- 感谢 jerry（@jbera123）的取景器修正与 OpenGate，感谢机主反馈 [外置滤镜问题](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/5) 和回放手势测试。
