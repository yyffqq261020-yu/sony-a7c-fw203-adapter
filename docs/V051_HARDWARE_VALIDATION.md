# v0.5.1 · FW 2.03 双插件升级实测

**实测通过。** 机主反馈一代 Sony α7C（ILCE-7C，Ver. 2.03）从本仓库 v0.5.0 更新两件 SD 插件，11 项检查全部通过。以下按操作场景归纳。

| 环节 | 机主反馈 |
| --- | --- |
| 屏幕校色 2.2.3 | 可进入，sRGB、RGB、亮度调节及原屏 A/B 正常 |
| 菜单触控 3.5.4 | 翻页、滑动、选项同步、Fn 最右列和确认弹窗正常 |
| 显示切换 | 背屏与 EVF 切换正常 |
| 其他模块 | 构图、滤镜、快门音效的入口正常 |
| 拍摄与重启 | 照片保存、回放和两次冷启动正常 |

![机主提供的 v0.5.1 升级测试汇总](images/v051-fw203-upgrade-report.png)

本次验证范围为 **v0.5.0 → v0.5.1 的 SD 卡升级**。首次安装沿用[已有从零安装反馈的 v0.5.0 完整包](V050_FRESH_INSTALL_FEEDBACK.md)。屏幕校色的设计用途是调节显示观感，本次未进行色准仪测量、输出文件色彩对照、柔肤效果对照或长期稳定性测试。

## 对应文件

发布包内的两个插件与交给测试者的候选文件逐字节相同。公开包更新了说明和校验清单，下载时请按[公开包 SHA-256](../artifacts/SHA256SUMS.txt) 校验。

| 文件 | FW 2.03 目标 SHA-256 |
| --- | --- |
| `ScreenCal.mod` | `10b4d215dedf90362465209c235ea340232414af098925ae5339d4c0e4b2c3a1` |
| `MenuTouchFull.mod` | `11167ce6e5e803d2ac975b159c03057b2811b81f6cf6fb908a38dfefd4740e3e` |

[原作者 waisiwei17 的 v0.5.1](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.5.1) · [FW 2.03 升级与回退](V051_UPGRADE.md) · [贡献者与许可](../THIRD_PARTY_NOTICES.md)
