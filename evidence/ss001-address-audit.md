# SS-001 独立地址与接口审计

对象：当前已发出的 `ShutterSound.mod`，SHA-256 `c45174b9f1d79602f6c7d8d40cb785919ee00033259ff53e5c166dd5db2b49a8`，13732 B，SMOD code 从 file+0x44 开始。只读原件及两版原厂 ELF，没有操作相机，没有修改共享 profile/产物，也没有解除 SS-001 暂停。

已确认十四处未迁移地址：最初六处及后续发现的八处音频 GOT/范围边界。这是确定的静态缺陷；是否完整解释“首次点击无响应、二次点击死机”和菜单迟滞，仍需同一触发路径的受控真机证据。不能把候选修复或离线探针写成已解决实机根因。

## 第一批六处精确候选修复（另八处见下一节）

以下均相对**未再次修改的当前已发布组件**；整合者须重算 SMOD FNV，绑定新的组件 SHA，并保留部署暂停。

| code offset | file offset | 现有 bytes | 新 bytes | 实物 ELF 对应 |
|---|---|---|---|---|
| 0x25c | 0x2a0 | 8f359eff | db8f9eff | libObj 基址恢复的负 RVA，-0x61ca71→-0x617025 |
| 0x40c | 0x450 | c0043d01 | bc423d01 | EventManager::push JUMP_SLOT：0x13d04c0→0x13d42bc |
| 0x410 | 0x454 | b4761000 | 0c7e1000 | libObj `.plt` 起点：0x1076b4→0x107e0c |
| 0x414 | 0x458 | 0cf51000 | 0cfd1000 | libObj `.plt` 终点：0x10f50c→0x10fd0c |
| 0x418 | 0x45c | bda08900 | 95188a00 | EventManager::push 定义 Thumb RVA：0x89a0bd→0x8a1895 |
| 0x18cc | 0x1910 | 49f21814 | 48f6e874 | `MOVW r4,#0x9118→#0x8fe8`，im.elf 的 osal_wai_sem_tmo ARM PLT |

前五项由另一独立工作者的纯内存探针进一步验证；本审计从两版原厂 ELF 独立配对其符号、section 和 relocation。第六项由本审计独立发现，已交给候选探针协调者补入，不能只修前五项。

## 后续八处音频 GOT/范围边界

这些值位于模块自带的 GOT 定位与音频 hook 初始化逻辑，不能用“MWF 动态解析的符号名相同”排除。另一独立工作者发现这些候选，本审计使用两版真实 `libObj.so` 的 `.rel.plt`、当前组件字节逐项独立复核；可复跑 `research/ss001_address_audit.py`。

| code offset | file offset | 现有 bytes | 新 bytes | 实物 ELF 对应 |
|---|---|---|---|---|
| 0x11c8 | 0x120c | 64023d01 | 5c403d01 | ObjPin::Send 槽：0x13d0264→0x13d405c |
| 0x11cc | 0x1210 | 080e3d01 | 104c3d01 | sem 槽独占终点：0x13d0e08→0x13d4c10 |
| 0x1e1c | 0x1e60 | 68023d01 | 60403d01 | Send 槽独占终点：0x13d0268→0x13d4060 |
| 0x1e20 | 0x1e64 | 080e3d01 | 104c3d01 | sem 槽独占终点：0x13d0e08→0x13d4c10 |
| 0x1e24 | 0x1e68 | d4083d01 | d4463d01 | dlsym 槽：0x13d08d4→0x13d46d4 |
| 0x1e28 | 0x1e6c | d8083d01 | d8463d01 | dlsym 槽独占终点：0x13d08d8→0x13d46d8 |
| 0x1e38 | 0x1e7c | 64023d01 | 5c403d01 | ObjPin::Send 槽：0x13d0264→0x13d405c |
| 0x1e3c | 0x1e80 | 040e3d01 | 0c4c3d01 | osal_wai_sem_tmo 槽：0x13d0e04→0x13d4c0c |

code+0xfbc 的 maps 检查器使用 `0x11c8/0x11cc` 确认可写映射覆盖该区间。code+0x1be8 音频初始化实际构造 Send、dlsym、sem 槽地址，读取并保存原函数，再安装 hook；这些值不是未使用的字符串附近数据。`+4` 是该槽的 exclusive end，不应按下一符号名称迁移。另同一路径的 libdl `dlsym` Thumb RVA `0xc49` 在两版真实 ELF 中一致，无须更改。

## 基址与 GOT 的复合错误

code+0x258 的 RLC1 anchor 已从 `0x0631ca71` 改成 `0x06317025`，但紧邻非 RLC1 的 `0xff9e358f`（旧负 RVA）仍保留。故原版参考布局中：

```text
2.00: 0x0631ca71 - 0x61ca71 = 0x05d00000
当前: 0x06317025 - 0x61ca71 = 0x05cfa5b4
正确: 0x06317025 - 0x617025 = 0x05d00000
```

错误为 `-0x5a4c`，会污染使用此 helper 取得的库基址。当前错误基址再加旧 GOT RVA，名义有效 RVA 是 `0x13caa74`，不是新的 EventManager 槽位。

只修基址也不够：旧 `0x13d04c0` 在 2.03 已是 `.rel.dyn` 的 `R_ARM_ABS32`，符号为 `_ZN17OBJAVBBCBASECLASS16SequenceBase_Fsm15ReceiveResponseEPN3MWF6ObjMsgE`；真正 EventManager 的 `R_ARM_JUMP_SLOT` 是 `0x13d42bc`。两个错误必须分别修，不能把其中一个当统一 delta。

## 信号量 fallback 的确定错误

file+0x1904 的 wrapper 保存调用参数。file+0x1910 设置缺省原调用地址 `r4=0x9118`；随后从自身 state+0x9c 读保存的原函数。非零时 `MOVNE r4,r2` 覆盖缺省值；零时缺省值一直流至 file+0x193c 的 `BX ip`。期间若 state+0x7c 指示待处理任务，还会先调用 file+0x1730 的队列处理器。

原厂 2.00 `im.elf`：ARM PLT `0x9118` 经 GOT `0x151f4` 导入 `osal_wai_sem_tmo`。原厂 2.03：同符号完整 ARM PLT 在 `0x8fe8`，经 GOT `0x15180`。2.03 的旧 `0x9118` 已落在另一 PLT 项中间，从 `ADD ip,ip,#0xc000` 开始，不具备从 PC 初始化 ip 的入口。

因此零指针 fallback 分支确有错误控制流。实际 SS-001 触发时 state+0x9c 是否为空、此分支是否被执行，目前未观察。另一工作者的字节探针可补强这一分支，但也不能取代真实硬件时序。

## 动态音频接口的核对与边界

- `libosal_uipc.so::osal_wai_sem_tmo` 两版都在 Thumb RVA `0x2e69`、268 B，**完整函数体逐字节相同**。变化的是 im.elf 的导入 PLT，不是这个函数的超时算法。本审计没有修改或缩短 timeout。
- `libdl-2.11.2.so::dlopen` 两版都是 Thumb RVA `0xbb1`、60 B。
- 插件内十个 MWF 名称在 libObj 中都是 `SHN_UNDEF`；实际定义在其依赖 `libMWF.so`。应通过正确的动态符号/重定位链取得，不可把 libObj 的 `st_value=0` 当函数。
- 已配对全部十个 MWF 名称与两版定义入口。对 ObjMsg 构造、析构、Category/MessageId、AddParam、Param<uint32> 构造/析构等七个正常路径比较，寄存器/字段操作相同，变化的直接调用仍指向相同 PLT。没有从这部分看到实参 ABI 或对象头字段改变的证据。
- 这不是对整个 C++ ABI、服务消息协议、线程/互斥时序或 RTOS 音效表的全局证明；ObjSystemSound 的实际运行状态和消息应答没有被本审计观测。

## Widget 回调槽位不是此次已证实的遗漏

另一工作者观察到原模块在构造 ticker Widget 后检查 `vptr+0x80` 是否为 `WidgetBase::onAnimate`，再复制 vtable 并改其回调。原厂 ELF 核对如下：

| 项 | 2.00 | 2.03 |
|---|---|---|
| Widget ctor | 0x6192ec | 0x6138a0 |
| ctor 解析出的 GOT cell（RELATIVE） | 0x13d5cc4 | 0x13d9ae4 |
| vtable / address point | 0x13adcf8 / 0x13add00 | 0x13b19f0 / 0x13b19f8 |
| vptr+0x80 relocation 位置 | 0x13add80 | 0x13b1a78 |
| ABS32 符号 | WidgetBase::onAnimate | 同名 |
| 符号 Thumb RVA | 0x632333 | 0x62c8eb |

文件中该槽位 bytes 为 0，是运行时 ABS32 重定位的 addend，不代表没有函数。现有 RLC1 已迁移到新 onAnimate 指针。此处的静态保护关系仍匹配，不能以“未见 vtable 原始非零指针”为由误改。

## 菜单延迟：确认项与未知项

用户已明确延迟主要出现在进入 Mods，以及 Mods 内翻页或进入插件。当前十四个地址缺陷必须修复，但现有静态证据不能证明它们就是全部迟滞根因。

- 信号量 wrapper 会在链回原 wait 前检查/处理自己的排队音效任务；若有任务，可同步执行消息构造、参数处理和 IssueCommandAsync。无任务时也有 wrapper、内存屏障和状态读取成本。这是实际代码中的可能耗时机制，但调用次数、任务是否出现、耗时和当前延迟的关系尚未实测。
- 该机制原 2.00 模块已经存在，不能仅凭“存在 hook”解释移植版相对 2.00 更慢。
- native `osal_wai_sem_tmo` 本体相同，未发现通过缩短其 timeout 能修复地址错误的依据。
- MenuTouch 的实际编译路径有 binding→refresh_tabs→refresh_rows 三次 native 调用；这些调用也已存在于原 2.00 模块，派生地址复核见单独的菜单性能记录。不能在未证明多余调用的情况下删除刷新来制造表面速度。

量化应分别记录：第一次进入 Mods、Mods 内翻页、进入插件、是否曾点击 ShutterSound、冷启动后首次与后续、每次 root setup/rescan/refresh 的计数与起止时间、`/proc/self/maps` 读次数/字节数和本机 Fsys 调用时长。实际调用计数、根节点扫描与内页路径的区别见 `ss001-menu-cost-audit.md`。当前没有真机测量；先保留现有暂停，候选仅供离线回归。

## 可复核文件

- `research/ss001_address_audit.py`：只读的原厂 ELF/模块核对脚本。
- `evidence/ss001-address-audit.json`：组件/库 SHA、完整所选符号/重定位、第一批五个旧 literal、错误基址算式、信号量 fallback、后续八个 GOT/边界、七个 MWF 正常接口路径比较。
- 本文不写共享 profile 或 candidate；补丁协调者应把十四处和新的 FNV/SHA 一并纳入独立候选，并保持 `deployment_blocked`。
