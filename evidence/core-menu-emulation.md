# core MENU 事件片段独立复核

2026-12-11。静态复核 `research/build_boot_profile.py` 和 `profiles/boot-v040-fw203.json`，并用 Unicorn 2.1.4 在主机独立内存中执行所选 Thumb 片段。未连接 USB，未调用相机，未执行 Sony 函数体或硬件操作。

## 复核结论

`core.bin` 文件偏移 `0xa34..0xa3b` 原来的两条无 S 标志减法，根据 g_pEvtMgr 引用常量推导旧 operator new 地址。仅更新 g_pEvtMgr 至 `0x071a5210` 会使旧算式得到错误入口 `0x05e24841`。替换为相同 8 字节的 `MOVW r3,#0x0c41; MOVT r3,#0x05e2` 后，r3 正确为 `0x05e20c41`，接下来的原始 `ADD r3,r5` 给它加一次库 bias。

独立核对原厂 2.03 `libObj.so`：

- `.dynsym` 的 `g_pEvtMgr` 为 `+0x0148d210`，`EventC1Emhh` 为 `+0x008a02e9`，`EventManager::push` 为 `+0x008a1895`。
- `_Znwj` 是 undefined import，不能把 `.dynsym` 的零值当作函数地址。`+0x00108c40` 是 `BX PC` Thumb veneer，随后 ARM PLT 的 `ADD ip,pc,#0x1200000; ADD ip,ip,#0xca000; LDR pc,[ip,#0x5bc]!` 寻址 GOT `0x013d3208`，与 `.rel.plt` 第 285 项 `_Znwj` 的 `r_offset` 精确一致。
- core 的 libObj reference base `0x05d18000` 加 Thumb veneer `0x00108c41` 得到 `0x05e20c41`。该值与 mods 采用不同 reference base 的常量不应混用。

## 控制仿真

测试：`tests/test_core_relocation.py`。使用真实 upstream core，通过 `adapter.apply_bytes` 应用已固定 hash 的 boot profile。移除 MLCR 20 字节 header 后，将 code 映射到独立内存 `0x00100000`；执行文件偏移 `0xa2c` 至 `0xa62`，在片段外 epilogue 前停止。三个外部 API 仅为 `BX LR` stub，记录传入寄存器。

验证的 bias 为 `0`、`+0x10000`、`-0x18000`（最后一个覆盖 core 与 mods 使用不同 reference base 的情形）：

- new 入口为 `0x05e20c41+bias`，r0 为分配大小 16。
- ctor 入口为 `0x065b82e9+bias`，r0/r1/r2/r3 精确为 event 指针、MENU `0x150100f2`、type 4、flag 1。
- push 入口为 `0x065b9895+bias`，r0/r1/r2 精确为 manager 指针、event 指针、1。
- 正常路径返回 1，manager 为空时不调用任何 API 并返回 0，new 失败时不调用 ctor/push 并返回 0。
- 独立执行这 8 字节覆盖全部 16 个 NZCV 组合，保持 condition flags 和除 r3/PC 之外的寄存器（含 SP/LR）。
- 负回归：恢复旧的 anchor 减法、保留新 g_pEvtMgr，三种 bias 都跳向未映射错误入口，证明不能省略这次指令修正。

五项 Unicorn 测试通过；完整套件结果见 `unit-tests-with-core.log`。第一次 flags 测试曾因测试先设置 SP/LR、后切 CPSR mode 导致 banked SP/LR 变化而失败；调整为先选择模拟器 CPU mode，再初始化 banked registers 后通过。该失败源自测试初始化，与待测重写无关。

## 验证边界

观察结果仅覆盖上述片段、地址算术与声明的 stub ABI。stub 不执行内存分配器、Sony 事件构造器或队列，因此这不证明真实 ABI 完整兼容、相机运行稳定或硬件功能成功。不能将此离线仿真标记为真机验收。
