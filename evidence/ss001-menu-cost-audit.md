# Mods 内页与插件进入：实际调用成本审计

对象是已发出 v0.4.0 移植组件，core SHA-256 `049109962d9924f5d03a47ec1dabaa1f97c4fcdf6ff5f4f710e6bba9114fd312`。本轮没有操作相机，未取得两版相同操作的录像、日志或时间戳。因此**尚无被证实的“2.03 比 2.00 慢”的根因，也没有据此可直接发布的性能补丁**。已确认的迁移遗漏属于正确性问题，应修复，但不能把离线地址回归称为实机性能回归。

可复跑 `research/ss001_address_menu_cost.py`。机器可读结果为 `ss001-menu-cost-audit.json`；`ss001-menu-cost-disassembly.json` 留存对应实际二进制区间。下面地址均为文件偏移，core 的代码起点为 file+0x14。历史 `legacy-source/src/mlv2/core.c` 仅用于恢复语义；关键循环、调用、参数和分支均交叉检查了本次 v0.4 二进制，未把 donor 较新源码当成当前组件。

## 用户所说的 Mods 内翻页、进入插件

| 路径 | 当前实际组件中的行为 | 可量化的静态工作量 |
|---|---|---|
| core `after_refresh`，file+0x3210 | 取上下文，检查 stop 标志，轮询 reload 请求；Mods 页尾跳 `refresh_rows`（file+0x326e→0xaae） | 无待办时两个 `open` 探测：stop、reload。此路径本身没有全量 rescan。文本刷新一次 |
| core `before_enter`，file+0x277c | 查找被点叶项；目录、插件子菜单由 `menu_switch_view`/重建树进入 | 叶项匹配最多 16 个；`menu_switch_view` file+0xd74→`build_tree`，file+0xdd0→`refresh_rows(clear_unused=1)` |
| 已启用 action 再进入 | file+0x29de 调一次生命周期入口；file+0x29e2 发一次 MENU 事件；之后刷新文字 | 一次模块入口调用、一次关闭菜单事件；入口是否耗时、是否触发错误尚无时间戳 |
| 未加载插件首次进入 | loader 读代码、校验 FNV、清 BSS、应用重定位、执行入口 | 另有一次 `/proc/self/maps` 扫描；各插件代码长度见下表。此成本不能混入每次普通翻页 |
| `refresh_rows`，file+0xaae | 标题一次；最多六行，每行左右两个标签 | clear=1 时 13 次 SetText；clear=0 且非空时 `1+2×本页可见行数`，默认四插件为 9 次 |

这些是**每次相应函数被调用**的计数。一次物理点触或按键究竟引发几次 Sony refresh/回调，静态调用图不能确定；故不能把它们加总后宣称一次用户操作必然发生多重绘制。

Sony 的 `GEN_Label::setTextDirect` 已按两版真实符号配对：它标记 dirty 并调用 TextSprite 的 setString/drawText/freezeDrawText。被审计的 50 B 函数体没有先比较旧字符串再返回。重复写入相同标签存在实际绘制成本的可能，但同一算法也存在于 FW2.00，尚不能证明是版本差异根因。

## MenuTouchFull 的真实刷新路径

`sync_refresh_full` **确实编译在 v0.4.0** 的 file+0x94。该函数前 0x24 B 在原 v0.4 与当前移植中逐字节相同，从已迁移 anchor（file+0xb8=`0x15de68e0`）派生三个 native 调用：

| native 调用 | 派生值 | 每次 full refresh 的调用数 |
|---|---|---|
| binding | anchor+0x2d=`0x15de690d` | 1 |
| tabs | anchor+0x971=`0x15de7251` | 1 |
| rows | anchor+0x719=`0x15de6ff9` | 1 |

直接调用该 helper 的指令位于 file+0xd40、0xe9e、0xf84；其语义涵盖水平划动、页面点选等路径。不能因为没有独立的 tabs literal 就认定 tabs 未编译或未迁移。两个刷新地址的单独 literal file+0x1138/0x113c 也已正确迁移。

实际点选**另一行**时，file+0x1008/0x1010 在进入事件前各调用 binding、rows 一次；点当前选中行跳过这两个预刷新。之后 file+0x1014 调当前 setting view 查找，选择异步 ENTER 事件或 native enter。原版已有此流程。若 native rows 又调用 core.after_refresh，则 core 的文字写入可能参与这次刷新；需要运行轨迹才能确定调用次数和覆盖关系，不能据两个模块都含“refresh”就删掉其一。

原厂 view 私有函数按两版 `.ARM.exidx` 的边界对照：binding 322 B、rows 600 B、tabs 680 B，两版各自长度相同；tabs 前 96 B 相同。函数长度与静态指令数量只能作为代理量，不能推导毫秒耗时或线程调度情况。

## 进入 Mods 根节点的扫描成本（与内页路径分开）

`core_before_set_root` file+0x2d88 包含 reload 检查、rescan、重建树。实际 rescan 经 `parse_mod`（file+0x1384，reloc 调用 file+0x15b6）→`reloc_apply`（0x1218）→`maps_bases`（0xf00）。后者每模块打开 `/proc/self/maps`，用 512 B 缓冲读至 EOF，没有“所有库已找到就结束”的快路。

| 默认组件 | 代码字节数（首次 load 读取） | 库数 | RLC words | 扫描时读取的固定元数据 |
|---|---:|---:|---:|---:|
| AspectCrop | 23936 | 2 | 54 | 400 B |
| LookPicker | 62720 | 1 | 43 | 324 B |
| MenuTouchFull | 4676 | 3 | 43 | 428 B |
| ShutterSound | 13468 | 1 | 38 | 264 B |
| 合计 | 104800 | 7 | 178 | 1416 B |

每轮正常扫描四模块至少 24 次模块文件 read（4 个头、4 条 hook、每模块 4 次 RLC read），不含目录枚举和 maps read；代码本体在 parse 时通过 seek 跳过。四模块使 maps 被独立打开、读完、关闭四次。若每次 maps 内容稳定为 L 字节且 read 返回满块，maps 总读取 `4L` 字节、read 次数约 `4×(ceil(L/512)+1 EOF)`。实际 L、短读、SD/RAM 文件系统延迟均未测。

当前 core 另含首次 SD/Fsys 同步路径（file+0x1956），由 before_set_root 中的标志控制；它不是 after_refresh 的每页调用。默认四个 `.mod` 总文件大小为 106216 B。实际同步初始化、重试次数以及是否出现在用户感知的慢操作中，仍需记录状态标志和调用时间。Fsys API 的九个偏移、文件长度与 hash 已由独立 FSYS profile 修正，不存在据此直接要求减少超时的证据。

## 确定缺陷与排除范围

1. ShutterSound 已确认 14 处残留旧地址/范围边界，见 `ss001-address-audit.md`。它们可导致错误 GOT/事件/信号量控制流。尚未证明是否解释普通 Mods 翻页延迟，尤其未知用户观察时这些 hook 是否启用。
2. core 的 V1_ANCHOR 派生 mprotect 参数残留旧 page：file+0xf4 的 ADD #0x550 应变为 #0x1f00。实际指令、三组 bias、真实页对齐 helper 的纯内存探针已证实；见 `ss001-core-anchor-validation.json` 及 `research/ss001_address_core_anchor_profile.json`。它只在初始化路径，**不能称为内页迟滞根因**。
3. 主代理以旧 FW2.00 `.rel.plt` 槽表扫描当前四插件的 4 B 对齐 word：AspectCrop/LookPicker/MenuTouchFull 没有旧 GOT 精确命中，ShutterSound 的有效命中已纳入 14 项。此结果只排除这种 literal 表现，不排除 MOVW/MOVT、地址算术、结构字段或 hook 语义缺陷。
4. 本次未找到除上述项目以外、可证明安全的“删调用/缩短等待”二进制补丁。真实 `osal_wai_sem_tmo` 在两版的 268 B 函数体完全相同；没有证据支持改 timeout 作为解决方案。

## 下一轮量化与可回归优化边界

先修已证实迁移错误，候选保持 SS-001 部署暂停。下一次受控实机比较应使用内存环形缓冲记录单调时钟和计数，离开操作后一次性导出，避免每帧同步写日志改变时序：分别记录 before_set_root、before_enter、after_refresh、模块 life 入口/返回；maps 扫描次数/字节；FSYS 同步次数；SetText 次数；Event push 与 sem hook 次数/等待时间。对同一份四模块清单，分别用按键、触控做 Mods 打开、翻页、进入插件，报告中位数和长尾。

若测量证明根节点扫描占主导，可在一次 rescan 事务内共享一份 maps 快照（默认四次降为一次），按模块集合/映射变化失效；若证明重复标签写入占主导，可在模型更新与显示刷新之间加入 dirty 标志，只合并内容相同、目标 widget 相同的更新。这些是有明确成本目标的架构候选，需保留 reload、新增/移除模块、目录/子菜单、状态变化及 native 回调语义；当前闭源 v0.4 core 不能据历史源码直接重编后声称等价。暂不发布未经验证的跳过刷新补丁。
