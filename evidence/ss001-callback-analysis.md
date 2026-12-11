# SS-001：ShutterSound 内部回调与重复进入核对

2026-12-11。仅静态读取真实二进制/原厂 ELF，并在 Unicorn 2.1.4 独立内存执行有界的模块内部指令。未连接相机、未执行 USB、未改已有 profile/adapter/产物、未解除暂停。

## 已确认存在十四处非 RLC 移植遗漏

原版 ShutterSound SHA256：`80c356b1768e7ac004567eda609c6c894ac6f89983bdcedfd7159101bd02be6d`。

当前有问题的 2.03 成品组件 SHA256：`c45174b9f1d79602f6c7d8d40cb785919ee00033259ff53e5c166dd5db2b49a8`。

该模块 code_offset=68（`0x44`），code_size=`0x349c`，BSS=`0x18000`；`flags=0x14`（RLC + ACTION），`on=0x2b71`，`off=0`，无 SMOD hook records。

| code 偏移 | 文件偏移 | 当前值 | 2.03 目标值 | 实际用途与依据 |
|---|---|---|---|---|
| `0x25c` | `0x2a0` | `0xff9e358f`（`-0x61ca71`） | `0xff9e8fdb`（`-0x617025`） | 从 WidgetSystem::sys_getInstance anchor 恢复 libObj 基址；两版完整 mangled dynsym 配对 |
| `0x40c` | `0x450` | `0x013d04c0` | `0x013d42bc` | EventManager::push 的真实 R_ARM_JUMP_SLOT；2.00 `.rel.plt[1347]` 对应 2.03 `[1354]` |
| `0x410` | `0x454` | `0x001076b4` | `0x00107e0c` | `.plt` 起点；实际 ELF section |
| `0x414` | `0x458` | `0x0010f50c` | `0x0010fd0c` | `.plt` 终点；实际 ELF section |
| `0x418` | `0x45c` | `0x0089a0bd` | `0x008a1895` | 已解析 EventManager::push Thumb 实现地址；完整 mangled dynsym 配对 |
| `0x18cc` | `0x1910` | `MOVW r4,#0x9118`（`49f21814`） | `MOVW r4,#0x8fe8`（`48f6e874`） | im.elf 的 osal_wai_sem_tmo ARM PLT fallback；实际 ARM 指令与 JUMP_SLOT 反查 |
| `0x11c8` | `0x120c` | `0x013d0264` | `0x013d405c` | 音频 maps 检查的 GOT 起点，即 MWF::ObjPin::Send 槽 |
| `0x11cc` | `0x1210` | `0x013d0e08` | `0x013d4c10` | 音频 maps 检查的 GOT 终点，即 semaphore 槽的 exclusive end |
| `0x1e1c` | `0x1e60` | `0x013d0268` | `0x013d4060` | 音频 hook 安装 Send 槽的 exclusive end |
| `0x1e20` | `0x1e64` | `0x013d0e08` | `0x013d4c10` | 音频 hook 安装 semaphore 槽的 exclusive end |
| `0x1e24` | `0x1e68` | `0x013d08d4` | `0x013d46d4` | 音频 resolver 的 dlsym GOT 槽 |
| `0x1e28` | `0x1e6c` | `0x013d08d8` | `0x013d46d8` | dlsym GOT 槽的 exclusive end |
| `0x1e38` | `0x1e7c` | `0x013d0264` | `0x013d405c` | 音频 hook 的 MWF::ObjPin::Send GOT 槽 |
| `0x1e3c` | `0x1e80` | `0x013d0e04` | `0x013d4c0c` | 音频 hook 的 osal_wai_sem_tmo GOT 槽 |

上述区间终点采用目标槽地址加 4，不是要改 hook 到下一个导入函数。三个导入槽按完整符号名和 R_ARM_JUMP_SLOT 精确配对，独立核对见 `ss001-address-audit.md/.json`。

关键问题是 `code+0x250` 的纯算术 helper：

```text
LDR r3, [literal 0x258]    ; RLC 指定的 getInstance 地址
LDR r0, [literal 0x25c]    ; 负的该函数 RVA，没有列在 RLC 中
ADD r0, r3
BX lr
```

原版 `0x0631ca71 + 0xff9e358f = 0x05d00000` 正确。移植版只把 RLC 的函数地址改为 `0x06317025`，仍减旧 RVA，结果为 **`0x05cfa5b4`，比真实 reference base 少 `0x5a4c`**。运行时 RLC 添加 bias 不能纠正这个差值。

`code+0x398` 通过该 helper 得到基址，检查 ELF magic，读取 `base+0x13d04c0`，再把本模块 wrapper 指针写入槽中。这个 old GOT RVA 也未移植。原厂 2.03 的 `0x13d04c0` 已是另一项 `.rel.dyn` ABS32（ReceiveResponse），因此**只修负 RVA 会从“检测失败”变成错误覆盖其它槽**，不能作为修复包。

## 生命周期、回调和状态流

这些地址均为 code 相对偏移，字段名是按读写用途的分析命名，不代表恢复了原始源码定义：

- 生命周期 `0x2b70`：`on(1)` 检查 BSS `+0x14 == 0x53533231`、`+0x18 != 0`、`+0x104 != 0`。任一条件不足进入 `0x2c06` 初始化；全部满足进入 `0x2bc4` 重用路径。
- 初始化使用内部 memzero `0xd94` 清零 `0x14ea8` 字节，写 magic/默认选项，然后在 `0x2c32` 调用 SD 扫描 `0x1fd8`。`0x2c36` 的配置/音频流程、后续 Sony Widget API 不属于本探针的完整执行范围。
- EventManager hook installer 为 `0x398`，设置的 wrapper 是本模块 **`0x1455`**（不是 `0x42d`）。BSS `+0x94` 保存槽地址，`+0xa0` 保存原始/解析后的函数，`+0xcc` 为 hook 已安装标志。第二次调用 installer 在 `+0xcc != 0` 时直接返回 0，不重复写槽。
- `0x1454` wrapper 将 r1 当 Event 指针、r2 当 flag 保存，并在透传时恢复 `(r0 manager, r1 event, r2 flag)`；其读取 Event `+4` 的 ID，并按可见/输入状态消费按键或跳回保存的原始函数。完整事件体、真实并发状态与音频触发未执行。
- UI 回调注册位于 `0x2dbe..0x2e48`：读取新 Widget 的 vptr，校验 `vtable+0x80` 是 RLC 指定的 Widget::onAnimate；从 vptr−8 起复制 `0xa0` 字节到 BSS `+0x118`，把地址点 `+0x80` 的回调替换为模块内 `0x28f9`，并把 Widget vptr 指向复制后的 BSS `+0x120`。该保护是否在真实机身成功、动画回调后续调用是否兼容，仍须其他证据。
- 首次完整初始化后，`0x2e38` 调用 `0x398`。非零返回进入 `0x2c46` 清理 Widgets/音频并清 magic，最终返回 −1；成功则设置 BSS `+0x18=1`，再显示 UI。重用分支 `0x2bf0` 也会调用 `0x398`，失败直接返回 −1。
- Core 的 ACTION/off=0 调度首次经 enable_loaded 调 `on(1)`，重复点击直接再次 `on(1)`。其不以 lifecycle 的返回值自动标记模块 disabled。因此“第一次失败后第二次继续进入”确实存在，但这不是已经重现了实机第二次死机。

`code+0x2cb6..0x2cba` 另有从 Layer::setClear 减 `0x1c4c` 推导 Widget::setLayer 的算术。核对两版原始值后，原版与移植版分别精确得到各自 setLayer 地址，此处没有发现同类遗漏。

## 有负回归意义的实指令仿真

探针：`research/ss001_callback_probe.py`。测试：`tests/test_ss001_callbacks.py`。结果：`ss001-callback-tests.log`，12 项通过；详细输入/结果 `ss001-callback-probe.json`。该探针可重生成候选 profile、调用记录与指令计数；交接后 profile 已冻结，不应在主协调者打包期间重新生成。

探针 **没有 stub 任何外部 API**。它加载真实模块 code，按 RLC 做运行时 bias；读取原厂 ELF 的真实首页、`.dynsym`、`.plt` 与 `.rel.plt` 元数据；运行内部基址 helper、event-hook installer、UI 尚未 attached 时的 event-hook 清理、停在 SD 扫描之前的真实 lifecycle selector/memzero，以及下节所述真实 im.elf ARM PLT。在外部函数第一条指令之前停止。

GOT 的初始解析函数指针和错误槽 sentinel 是明确声明的控制输入；没有把它们假称为现场内存 dump。错误基址页也不是实机 mapping：分别测试“可读但非 ELF”和“未映射”两种条件。

| 输入 | helper 基址 | 首次/再次 installer | 正确槽 | 原始函数保存 |
|---|---|---|---|---|
| 原版 2.00 | 正确 | 0 / 0 | 写入 wrapper，重复不改 | 正确 |
| 当前移植 2.03 | 少 `0x5a4c` | −1 / −1（错误页可读且非 ELF） | 完全未改 | 未保存 |
| 只修负 RVA | 正确 | 0 / 0 | 完全未改，**改了旧错误槽** | 错误槽 sentinel |
| 十四处研究候选 | 正确 | 0 / 0 | 写入正确槽，重复不改 | 正确 |

以上重复测试 bias=0 与 +`0x10000`；helper 还测试 −`0x10000`。若错误基址页未映射，当前移植版在 installer 读 header 时触发模拟器异常，候选不会。因此错误值的后果依赖现场映射，不能把一种沙箱分支当作实机错误日志。

另外测试了 GOT 原值处于 `.plt` 区间的未解析情形：候选使用目标范围识别它，并正确保存目标 EventManager::push fallback；清理仅在槽仍为本 wrapper 时恢复。Lifecycle prefix 的真实指令区分了首次初始化、不完整 attached 状态下重试初始化、完整初始化后的复用，全部停在 `0x1fd8` 之前，未跳过并假装跑完后续功能。

## 信号量 fallback：已确认错误调用 dlopen

`code+0x18c0` 的等待 wrapper 先保存四个参数；若 BSS `+0x9c` 的原函数指针为零，采用 `code+0x18cc` 硬编码的 `0x9118`，最后 `MOV ip,r4; BX ip`。如果原函数指针已经保存，则用缓存指针，硬编码值不会被采用。

原版 im.elf 2.00 的 `0x9118` 是完整三条 ARM PLT：最终读取 `0x151f4`，`.rel.plt[37]` 为 osal_wai_sem_tmo。2.03 的同名入口已到 `0x8fe8`，最终读取 `0x15180`，`.rel.plt[4]`。**2.03 旧地址 `0x9118` 已落在另一个 PLT 中间**，此时 ip 由 wrapper 设为 `0x9118`：

```text
0x9118 ADD ip,ip,#0xc000      => ip=0x15118
0x911c LDR pc,[ip,#0xc4]!    => 读取 GOT0x151dc
```

2.03 `.rel.plt[27]` 的 `0x151dc` 是 **dlopen**。真实 ARM 字节的 Unicorn 负回归确认当前成品在该分支把原四参数送到 dlopen；十四处候选跳向正确 osal_wai_sem_tmo，参数保持。两者都在目标函数执行前停止，未运行动态加载器、信号量实现或相机系统调用。

这已证明条件分支的错误调用目标。实际机身第二次点击时 BSS `+0x9c` 是否为空、是否有重入清零与在途等待 callback 的交错，尚无现场线程/内存记录，不能把“可能导致错误调用”写成“已证明完整死机因果”。

## 新增八处音频 GOT：真实读取负回归

初期只改六处仍不够。`code+0xfbc` 从 /proc/maps 找到 libObj/libdl，`code+0x1c2c..0x1c9a` 以库基址加固定 RVA 来选取 Send、semaphore 和 dlsym 槽，前述八个旧值均不在 RLC 中。libdl 的 dlsym 本体仍为 `+0xc49`，已实际核对两版 dynsym，该 ADDW 常量无需迁移。

新增探针执行真实 `0x1c2c` 至首个 dlsym 调用前的 Thumb 指令，`UC_HOOK_MEM_READ` 记录实际读取地址。输入为原厂 PT_LOAD 对应的有效映射范围和已解析 dlsym 指针，错误旧槽使用明确标注的 sentinel；未执行 /proc 扫描、dlsym 或后续音频 API：

- 原版 2.00 读取 `base+0x13d08d4`，选中 Send `+0x13d0264`、wait `+0x13d0e04`，到达首个 dlsym 调用前。
- 当前坏版及六处中间版在 2.03 仍读取 `base+0x13d08d4`，选中的 Send/wait 仍是旧槽，在受控错误值下走 dlsym 槽拒绝路径。若现场错误槽恰为另一种可接受指针，后果取决于实际值，不能据此断言现场总是拒绝。
- 十四处候选在 2.03 实际读取 `base+0x13d46d4`，选 Send `+0x13d405c`、wait `+0x13d4c0c`，到达正确 dlsym 调用前。bias=0 和 +`0x10000` 均通过。

这证明确定的槽寻址错误已经改正，不把对动态查找 API 的停止边界包装成完整音频功能通过。

## 延迟影响：只覆盖上述局部路径

可复现计数：`ss001-callback-latency.json`。它是指令条数，不是相机耗时或 CPU cycles：

- 原版成功 event installer：GOT 已解析 45 条，未解析走 fallback 47 条；重复调用 8 条。十四处候选完全相同。计数均包含返回边界的停止 hook。
- 当前错误基址 installer：在可读非 ELF 的受控输入下首/重复均 18 条就返回 −1；本函数没有等待、轮询或重试。因此“第一次无响应”在此局部表现为快速失败，未观察到该函数自身超时。
- 原版与候选等待 wrapper：缓存分支均 22 条，fallback 加完整 ARM PLT 均 24 条后交给真实等待函数。错误版本则 23 条交给 dlopen。第六处修复改变调用正确性，没有增加重试或额外等待；真正 semaphore wait 仍受调用者和系统状态控制，没有测得其实际耗时。
- 等待 wrapper 的 pending-audio flag 非零时会先调用 `0x16ec` 音频处理，本探针没有执行该完整链。首次失败后是否重复 SD 扫描、资源构建/清理带来感知延迟，也未测量真机时间。

**这些十四处补丁不覆盖普通 Mods 翻页/切换延迟。** 没有对通用菜单扫描、排版、SD I/O 或触控队列执行性能优化，不能用本报告宣称全机菜单变快。

## 有界穷举与排除项

`research/ss001_callback_constants.py` 输出 `ss001-callback-constant-scan.json` 和 `ss001-callback-constant-classification.json`：

- 选定 lifecycle、注册 callback 和已追到的内部入口可达 **4203 个 Thumb 指令起点、315 个 PC-relative 32 位 literal**，其中 38 个受 RLC 覆盖。
- 其余 literal 中 **61 个高位值（>=0x10000）全部逐用途分类**：13 个是本次十四处候选内的固件相对 literal；另外的 magic、FNV 常量、float、事件/字体 ID、掩码、长度、物理音频边界或本地位移有明确使用点。
- 对整个 code 的 **3367 个四字节对齐 word** 扫描旧 libObj reference/旧 GOT/旧 PLT、im.elf PT_LOAD、libMWF GOT/PLT 范围（含边界）：58 个命中中，38 个为 RLC 地址、11 个为十四处内的 GOT/PLT literal、9 个只是实际 Thumb 指令编码的数值巧合，没有剩余未分类命中。其余两处修复 literal 是负 RVA/导出函数 RVA，已在 PC-literal 分类覆盖；第十四处是 MOVW。
- 可达代码有 **15 条 MOVW、没有 MOVT**，逐条已分类。仅 `0x18cc` 构造 im.elf 入口；其它为 syscall number、文件/API flags、UI scalar ID/计数、本地 BSS array offset 或音频消息字段。未发现该解码 CFG 内 BX PC 或直接 BLX 到模块内部 ARM 区域。

重点排除：

| code 偏移 | 值/用途 | 排除地址迁移的实际依据 |
|---|---|---|
| `0x778/0x780` | `-0x207c/-0x1b58` | cleanup 倒序销毁 11 个 `0x2f4` 和 10 个 `0x2bc` 对象的循环终点 |
| `0x16cc` | `-0x11f3` | 加 PC `0x1620` 得模块内 callback `0x42d` |
| `0x1e94` | `-0x1985` | 加 PC `0x1db2` 得模块内 callback `0x42d` |
| `0x1ea0` | `-0x51d` | 加 PC `0x1dde` 得模块内 wait wrapper `0x18c1` |
| `0x2ecc` | `-0x4f5` | 加 PC `0x2dee` 得模块内 UI callback `0x28f9` |
| `0x1ac4` | `0x689cc` | 已正确迁移的 libInfraFsys 文件长 428492 |
| `0x1244/0x277c` | `0x10602` | /dev/mem 映射后比较音频元数据字段，不用于跳转或库寻址；物理数据格式仍须独立验收 |
| `0x2500` | `0x101002` | `open('/dev/mem', O_RDWR|O_SYNC)` 的 flags |
| 文件 `0x9b8` | `0x013cf108` | code `0x974` 的 `ADD.W r1,r8,#0x3c` 指令编码，不能当 GOT literal 改 |
| 文件 `0x2978` | `0x0010e9c4` | code `0x2934` 的 `STRD r0,r0,[r4,#0x40]` 指令编码 |
| 文件 `0x34e8/0x34ec` | libObj reference low/high | 已结束 code 后 RLC metadata；load-bias reference range，非额外硬编码 API |

仍有 **10 个间接尾跳/表跳转** 在 CFG 报告显式保留（含外部透传、TBB/TBH 和栈返回）；并非全都表示缺陷，但不能声称已展开全部运行时路径。38 个 RLC 所指的库映射、物理音频内存格式、动态 MWF 查找、实际线程交错/性能也不因有限静态扫描而获得完整证明。现已把指定有限扫描范围的地址命中分类到无剩余项；不是宣称整个模块没有其它 BUG。

## 候选与尚未解决的问题

`research/ss001_candidate_profile.json` 已冻结为上述十四处、基于当前有问题组件的精确 SHA 和旧字节；本子任务仅在内存生成候选，**没有覆盖任何 `.mod`**。唯一当前候选 SHA **`5d1c7eac295e466ef1579fff37f746b9f7e02496a1c033cd2805c94df11d270b`**，并明确 `research_only=true`、`deployment_blocked=true`。较早五处阶段 SHA `eedca229c8990d055f8479a48b6dbd8f3b3eef7539cf0302ef4206d7b8908a60`、六处阶段 SHA `38d28263c62baf68dd9fe3e78c03c04470d52834a89dbb6b6a07a4c643c0d306` 仅为历史中间值，不能代替当前十四处候选。

osal_wai_sem_tmo fallback 已纳入第六处修正。音频/动态调用链仍应继续核对；未完整模拟首次/第二次点击、Widget 构造/渲染、声音、线程同步，也没有复现或证明整机死机的完整因果链。用户已授权主协调者制作候选供朋友专项验收；离线证据本身不解除 **SS-001 安装暂停**。
