# v1.1.0 中文版 · 更新与验证记录

基于 [waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin) 的 [v1.1.0](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v1.1.0)。仅适用于 **Sony α7C 一代 ILCE-7C，机身 Ver. 2.03**，请勿混用 FW 2.00 的文件。

[升级与安装](V110_INSTALL.md) · [选装须知](V110_OPTIONAL.md) · [实拍和视频](V110_PHOTOS.md) · [校验表](../artifacts/SHA256SUMS.txt)

## 功能变化

- **对焦包围 v2.5**　可设定起点和终点、从当前焦点向远处拍摄，或使用步进模式。
- **创意滤镜 v2.4.0、屏幕校色 v2.3.1**　支持顶部和背部拨轮调节。滤镜支持连续拖动，校色关闭时刷新显示。
- **构图裁切 v1.2、快门音效 v2.3**　可滑动选择画幅，拖动选择音效时减少重复试听。
- 以上五项支持翻转屏左侧布局。触控菜单、背屏 60 fps、机身底座、预置滤镜与两个正式选装沿用 v1.0。

## 实机验证

一台使用 FW 2.03 的机身完成原卡增量升级。机主反馈菜单出现对焦包围，自动拍摄 9 张，焦点有变化，后续正常使用。照片显示对焦包围与两项选装同页，翻转屏显示「当前→远」和闭环 9 张设置。短视频展示滤镜选择与参数调整。

本次没有逐张分析 9 张原片，也没有覆盖所有镜头、步进模式、转接环、全部拨轮组合或长时间连续拍摄。首次安装、从 v0.x 升级、卸载及重装本轮使用本地模拟。

## 本地核对

- 实测增量 ZIP 与发布 ZIP 逐字节一致。完整包只更新手册和声明，所有程序、脚本和 14 项运行文件均与候选包相同。
- 90 个共同用例与上游行为一致，另有 15 个 FW 2.03 用例，含安装、重装、卸载、中止与固件不符检查。Windows 菜单运行了离线检查、临时目录制卡及 8 组模拟操作。
- 模拟原卡无选装、只加柔肤、只加 OpenGate、两项同装。四组均完成增量升级、回退和全量覆盖，备份可逐字节恢复。选装切换 12 种组合通过。两种校验工具均拒绝 24 组混版、缺件或异常样例。
- 五项翻屏判断做了 240 组对照。对焦包围的 48 次模拟涵盖闭环、步进、取消、无距离反馈与异常处理。四种组合做了 72 次启动模拟，含预期的 24 次持续繁忙中止。模拟只覆盖设定输入。

## FW 2.00 与 FW 2.03 文件对照

上游固定为 [v1.1.0 发布提交](https://github.com/waisiwei17/sony-a7c-open-plugin/commit/71bf9b8d2fe86e5a5a6479487593506517a5a1ea)。[上游中文清单](upstream/v1.1.0-zh/MANIFEST.sha256)供溯源。[逐件对照表](../profiles/v1.1.0-fw203.json)列出四个包的路径、大小和 SHA-256。使用时请按本仓库校验值和包内清单核对。

| 下载包 | 内容 |
| --- | --- |
| 五件增量 | 更新滤镜、校色、裁切和音效，新增对焦包围。仅含这 5 个 `.mod` |
| 七件全量 | 按上游中文全量包布局，仅含 `mods/` 下的 7 件。没有底座、预置 LUT 或选装 |
| 完整安装 | 机身 6 件共 73,392 字节。卡端 7 个插件和预置 LUT 共 198,556 字节。内附部署脚本与说明 |
| 独立选装 | 柔肤和录像文件与 v1.0 正式选装完全一致。更新说明、核验工具和对应清单，兼容七项默认插件 |

本版只发布中文适配。七件默认插件共 387 条重定位记录，其中五件增量占 298 条。新增引用涵盖屏幕方向、显示模式、对焦距离、对焦模式和两个消息接口。两个选装的 FW 2.03 对照及 OpenGate 限制沿用 [v1.0 技术记录](V100_RELEASE.md)。

[Issue #4](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/issues/4) 的跨格式与多段原片比例、暖关机恢复及滤镜专项仍保留待验。现有短片只能确认滤镜界面操作，不能替代 Auto HDR、DRO、全套六轴和反复切换卡上滤镜的复测。

<details>
<summary>四个 ZIP 的 SHA-256</summary>

```text
ee972f3052b4ec7aafc4c277ee90697074878e15ec9a593a662e60231d64b119  a7c-open-plugin-v1.1.0-update-only-zh-FW2.03.zip
4351f3724abcef4fa14764010bec0db2625938be7ce400d090c7b3dcbfb12a99  a7c-open-plugin-v1.1.0-sd-boot-FW2.03.zip
b850b0aef562239346e7d680b2fccee4e14f7e8aaa22c26f89638e0492d7e3c3  a7c-open-plugin-v1.1.0-all-mods-zh-FW2.03.zip
848d1237888cc4f204060a5115889c34df7a6991a0e62f94a19326023c7654cd  a7c-open-plugin-v1.1.0-optional-mods-FW2.03.zip
```

</details>

原作 [waisiwei17 / sony-a7c-open-plugin](https://github.com/waisiwei17/sony-a7c-open-plugin) · FW 2.03 研究参考 [tinthien7918](https://github.com/tinthien7918/sony-a7c-lut-and-menu) · 适配与维护 [yyffqq261020-yu](https://github.com/yyffqq261020-yu)。感谢 @yj455211、[zxc8023xiao-cell](https://github.com/zxc8023xiao-cell/a7c-look-focus-dualexp)、所有贡献者和实机测试者。严格非商业用途，禁止收费代装、倒卖、捆绑及去署名再分发。请保留[许可](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/v1.1.0/LICENSE)、[声明](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/v1.1.0/NOTICE)和[完整致谢](https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/v1.1.0/THIRD_PARTY_NOTICES.md)。
