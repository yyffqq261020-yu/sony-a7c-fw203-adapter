# v0.4.0 四插件到原厂 2.03 的离线移植记录

> 范围补充：本文和 `smod-v040-fw203.json` 仅覆盖 RLC1/hook 迁移。后续检查发现非 RLC1 的 libInfraFsys 文件指纹与桥接 RVA，现已由 `fsys-v040-fw203.json` 补齐（还包括 core 的同步器）。最终产物必须同时包含两阶段；本文表中的 SHA 是 FSYS 阶段之前的中间 SHA。参见 `fsys-fw203-port-report.md` 的最终身份。

本轮已对照本地解包的原厂 2.00、2.03 库，把 v0.4.0 四个插件的固件相关地址迁移规则做成 `profiles/smod-v040-fw203.json`。此文件可以由主工具严格应用；未连接相机，未声称真机验收完成。

## 原厂 2.03 身份

提取目录：`firmware203/unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib`，不是 updater 的 initrd 副本。

| 库 | 大小 | SHA-256 |
|---|---:|---|
| libObj.so | 21285392 | a05b335ef505cc830d1f7fbead792eca4e77dbdb4e642d2225bd9983201ddfa8 |
| viewUnified2.so | 13605332 | 236532d4434ceaf5b575aca284fbdca99c8bb4cf2eea638c3f2064feb3182d77 |
| CautionConfig.so | 16532928 | 4b236bb5f0cf858930a880a039377b13183a62eb9af4b3845914108910b7d841 |
| libInfraFsys.so | 428492 | 90c6a1bf97c292634b00acb5b4c612e5120ed5996a281b683cec89010ace437b |
| libtestcmd.so | 10128 | c0f7997596557184403ca5abe639a4df1feba6905fd6a5ea4f2feb7b8f1594ca |

原厂 2.00 对应库身份见 `smod-mapping-paired.json` 的 `source_libraries`。两版文件分别绑定，不能把固件号或同名文件视为同一内容。

## 已解决的静态适配范围

- 全部 178 条 RLC1 引用，合计 80 个唯一 `(library, RVA)` 值。
- 60 个唯一值可用精确动态符号名字/类型以及有界内部偏移对应；其余 20 项按私有函数原生指令、RTTI、PLT 和组合 anchor 使用点补证。
- 四个 header hook 地址，以及四个 code FNV-1a。
- 共 186 个四字节编辑，没有增删文件字节。四文件实际改动 502 字节。

| 插件 | 编辑项 | 实际改变字节 | 目标 SHA-256 |
|---|---:|---:|---|
| AspectCrop.mod | 56 | 156 | 3910c320a3c2c0b3c057b2197a4ee629704b6abcd58f4d3294657840fb07bed7 |
| LookPicker.mod | 45 | 132 | 19b8a08792072e717c7913ecd824d0bfb58c9a5399280d853fe0946415e75db6 |
| MenuTouchFull.mod | 46 | 104 | 02dafd3f9c05d4cf32ea72f1261e6a5fc542fbbbcf1b9611cfca1642f23bff19 |
| ShutterSound.mod | 39 | 110 | 84b184deadbc0a9d59fe5496e44ef4ff7a84fe241346e4a29bf0b5ba9ea6c103 |

所有中文文案、滤镜校色数据、UI 排版、插件状态内存大小、生命周期入口、操作逻辑和 RLC1 布局均保留 v0.4.0 原件内容。这里只改地址字和对应 FNV，没有替换成 donor 自己改过 UI/功能的版本。

## 关键难点的补证

### 组合 anchor

编译器会把多个函数或变量合并成一个基值加 Thumb 立即数。直接按“旧值是某个符号内部地址”配对会把 anchor 误当函数。

- AspectCrop 的 Panel anchor：RVA `0x435000→0x163278`，保留调用点的 `+0xf31` / `+0xefb`，两版分别精确对应 `GEN_Panel::setColorDirect` / `setEdgeColorDirect`。
- AspectCrop 的 Widget anchor：`0x619000→0x6135b4`，保留 `+0x19d/+0x1f1/+0x1d5`，精确对应 `setLocalPos/setLocalScale/setFilterColor`。
- MenuTouch 的变量 anchor：`0x1488000→0x148c370`，保留 `+0xfdc/+0xea0`，精确对应两版 dynsym 的 `pViewManager/g_pEvtMgr`。三个使用点都检查，立即数无需重编码。
- MenuTouch 的 menu anchor：`0x7fa000→0x8008e0`，保留 `+0x2d/+0x971`，对照 binding/refresh-tabs 原生代码。

### AspectCrop 独有 helper 和 hook

- 旧 `libObj+0x61b525→新+0x615ad9`：旧 24 字节前缀在新库中只有一个匹配，进一步比较 132 字节代码体，寄存器/内存/算术指令一致，仅外部直接调用目的地址改变。
- `InputService::pushFilterEvent` hook 从 `libObj+0x3f149c→+0x11e404`；两版被覆盖的前 12 字节完全相同。
- trampoline 还重放了一条原生 PC-relative load。旧库 literal RVA `0x3f150c`、新库 `0x11e474`、插件 code+`0x5814` 都是 `0x0107035e`，因此无需偷偷改一处不在 RLC1 中的资源常量。

### vtable / operator new / 私有方法

- 未导出的两个 vtable address point，分别沿 RTTI 解出 `15ViewSettingMenu`、`15PAS_MenuListTab`，在两版原厂库的目标均核对成功。
- `_Znwj` 的 Thumb→ARM veneer，分别解码其 GOT 计算，并核对 `.rel.plt` 的 `R_ARM_JUMP_SLOT` 符号名确为 `_Znwj`。
- MenuTouch popup/binding/refresh 等私有目标同时使用 donor C 常量和原厂两版指令前缀检查；检查记录逐项保存于 `smod-port-proofs.json`。
- MenuTouch 源码 2.00→donor 的差异，在地址定义之外新增了 donor A7C2 overlay 避让；未发现因此必须迁移的原生对象字段。v0.4.0 没有引入该额外逻辑。
- 扫描四插件的相邻 MOVW/MOVT，未找到构造固件库地址的额外组合；这是有边界的静态扫描，并非所有可能地址构造的完整证明。

## 验证

运行成功：

```powershell
.venv/Scripts/python.exe evidence/analyze_smod_mapping.py --source-libs firmware200/unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib --target-libs firmware203/unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked/lib --out evidence/smod-mapping-paired.json
.venv/Scripts/python.exe evidence/build_smod_profile.py
.venv/Scripts/python.exe evidence/validate_smod_profile.py
```

独立验证器只在内存中应用 profile，逐项检查源 SHA、精确前置字节、无重叠编辑、结果 SHA、SMOD header/生命周期/BSS/模板不变、code FNV、RLC1 FNV、RLC1 offset 与库边界、目标原厂 hook 原始指令。四文件全部通过，原件 SHA 没有改变。结果保存在 `smod-profile-validation.json`。

## 验证边界

本记录完成的是固件相关静态位置迁移，未在相机运行。裁切输出、EXIF、RAW 保留、EVF/LCD 联动、音量/快门音、照片模式/回放模式、冷启动与 LUT 管线都还需真机验收。引导 core、guard、kernel 和 2.03 安装 transport 由主适配工具的独立规则处理，不能只拷这四个插件就推断整套已可安装。

后续 release 的新 SHA 或新 hook 不应静默套用这份精确 profile；应再次配对并检查组合 anchor/被重放指令。

Required Notice: Source repository https://github.com/waisiwei17/sony-a7c-open-plugin is credited for the v0.4.0 originals and preceding research. Reference port: https://github.com/tinthien7918/sony-a7c-lut-and-menu . Keep both projects' original notices and component licenses with derivative distributions.
