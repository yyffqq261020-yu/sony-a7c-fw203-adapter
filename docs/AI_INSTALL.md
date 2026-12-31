# 一代 α7C FW 2.03 · v1.2.0 AI 安装指令

[安装与退回](V120_INSTALL.md) · [选装限制](V120_OPTIONAL.md) · [文件校验](../artifacts/SHA256SUMS.txt) · [waisiwei17 原作](https://github.com/waisiwei17/sony-a7c-open-plugin)

以下是中文版流程。英文或切换语言请先读 [English guide](../README_EN.md)。

复制下方整段给 AI。想加装或移出人像柔肤、OpenGate 时，使用[第二段](#选装或移出插件)。

## 首装或升级

```text
请按 https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/v1.2.0/docs/V120_INSTALL.md 带我安装、升级、查询或卸载。
先确认目标、电脑系统、一代 ILCE-7C、Ver. 2.03、原版本和选装。每次只教一步。
只用本项目 v1.2.0，按 https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/v1.2.0/artifacts/SHA256SUMS.txt 核对下载的同名 ZIP，在电脑上单独解压。
先备份整卡。改驱动、写卡、连接相机、体检、安装或卸载前分别等我确认，不替我输入 YES。
如有 OpenGate，关机前请我在全画幅拍照 P 档取景确认普通 OFF。若要停用、移出柔肤或卸载，先将原厂美肤效果设回关，退出重进核实。
来源不明、版本混用、启动保护、读写异常或上次中断时先停，不删除文件、不反复重装。

只选一种路径。
本项目 v1.1.0 七项正常，用 a7c-open-plugin-v1.2.0-update-only-zh-FW2.03.zip，新增三件、更新三件。
本项目纯 v1.0 六项正常，用 a7c-open-plugin-v1.2.0-all-mods-zh-FW2.03.zip，合并十个默认插件。
早期 v1.2.0 只修复回放，用 a7c-open-plugin-v1.2.0-GalleryTouch-v1.1.1-FW2.03.zip，先将 Mod Status 关掉，按指南核对旧文件。只替换 mods/GalleryTouch.mod，已是新版就跳过。
以上只更新卡，不接相机。确认关机并等指示灯熄灭，取电池至少 30 秒。用读卡器，核对盘符与备份后合并文件，保留原文件夹、选装、ZVC 和个人文件，回读校验后安全弹卡。

首装、已确认卸载后重装、指南列出的正常 v0.x 或明确需要更新底座，用 a7c-open-plugin-v1.2.0-sd-boot-FW2.03.zip。
按同目录 DEPLOY_FOR_AGENT.md 和 MANUAL_INSTALL.md 操作。Windows 用菜单，macOS 或 Linux 用手册第三节，告知后两者尚未实机验证。
先离线检查，再用读卡器制卡，最后按手册连接机身做体检，体检通过才安装。体检及查询会暂存连接文件。
每次独立 USB 会话确认关闭且读写停止后，正常关机、断开，灯灭后取电池至少 30 秒。卸载会清空机身项目目录，不恢复旧版。
冷启动后等 10～20 秒，检查 Mods 默认十项及已有选装。回放手势需要机身触摸操作和 Gallery Touch 的 Mod Status 同时开启。异常时保留脱敏提示，不强行断电。
```

## 选装或移出插件


[选装说明](V120_OPTIONAL.md)　·　[历史实拍（v1.1.0）](V110_PHOTOS.md)

```text
请按 https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/v1.2.0/docs/V120_OPTIONAL.md 帮我操作 v1.2.0 选装插件。
先问我要加装还是移出，选择人像柔肤、OpenGate 3:2 或两项。确认一代 ILCE-7C、Ver. 2.03、已装本仓库 v1.2.0 且十项正常，已备份重要资料。
下载或写卡前，先向我说明所选功能的限制。
柔肤只显示原厂菜单，仅用于静态 JPEG。强度保存在机身，停用、移出、用 A7C_OFF 跳过或卸载都不会自动清除。停用前先将原厂美肤效果设回关，退出重进核实，再关 Soft Skin Menu。
OpenGate 仅限 NTSC 全画幅 4K 24p。在全画幅拍照 P 档实时取景时开关，关机前确认普通 OFF。未关就关机，下次开机不要直接录像。
只用 a7c-open-plugin-v1.2.0-optional-mods-FW2.03.zip，按 v1.2.0 的 artifacts/SHA256SUMS.txt 核对 ZIP 后在电脑单独解压。不要混用旧包、检查版或同名文件。
取卡前，已装 OpenGate 时须由我确认普通 OFF。停用或移出柔肤前须由我确认已按上述顺序关好。状态不明先停。
正常关机且停止读写后才取卡。只用读卡器。让我确认原卡盘符，按当前组合运行只读 verify.py（base、skin、video、both）。不通过就停，不清卡。
列出需要变动的文件，等我确认再操作。仅复制缺少的指定 .mod 或将核验一致且指定移出的 .mod 移回电脑，保留另一项及所有其他文件。按目标组合再次核验。
不连接相机 USB、不重装、不改驱动、不格式化。指导安全弹出，关机且读写停止后取电池至少 30 秒，再装卡冷启动，核对十项加所选插件。
柔肤在 Mods 开启后按 MENU 退回取景，再按 MENU，检查相机设置 1 → 拍摄辅助 14/14 第 4 项。录像须看到 3:2 ON 再进视频档，停录写卡完成后回全画幅拍照 P 档关闭，确认普通 OFF。
机内状态由我确认。任何异常、OFF(130) 或写入回滚先停下并记录，勿重试、强制断电或继续录像。
```


<details>
<summary>五个文件的 SHA-256 备查</summary>

- `a7c-open-plugin-v1.2.0-sd-boot-FW2.03.zip`  `22c3951c2a62c628e16cdad4385c445a8d8a54c42aa0af07dfa0d347da55175a`
- `a7c-open-plugin-v1.2.0-update-only-zh-FW2.03.zip`  `5ea864e6818660bed4998e056e909137566de964574d2b3f5c6bc8f86c9043be`
- `a7c-open-plugin-v1.2.0-all-mods-zh-FW2.03.zip`  `cfd989dfbefb02249613e6d40fe0c51debcfc2b85847d18709d77cb9923143b1`
- `a7c-open-plugin-v1.2.0-GalleryTouch-v1.1.1-FW2.03.zip`  `d4a5f211da89d676c21c4fbd54af0577af86b24f82dfd713a58236c57a24bc1d`
- `a7c-open-plugin-v1.2.0-optional-mods-FW2.03.zip`  `a2508c94209aa310b146a61a2a609b13b3c4dd8f0ffeda119cf1eeb983f5b3c9`

</details>
