# 引导 view 接口与 V1_ANCHOR 独立复核

对本地原厂 2.00/2.03 ELF 做只读核验，没有执行相机代码。机器可读证据见 `boot-view-validation.json`。

## SetText

- 旧 view RVA `0x181c84`、新 `0x1821ec` 是混合 Thumb/ARM **PLT veneer**，不是函数实体。两者均以 `bx pc; nop` 进入 ARM，再计算 GOT 并跳转。
- GOT：旧 `0xb83560`、新 `0xb84860`；两版 `.rel.plt` 均为 `R_ARM_JUMP_SLOT` (22)，符号都是 `_ZN9GEN_Label13setTextDirectEPKc`。
- 实体在 libObj：旧 Thumb RVA `0x3e8637`、新 `0x11556f`，均 50 字节。函数的寄存器、算术、内存字段指令相同；只改变三处外部 BLX 目标。
- 三处 BLX 进一步沿各自 PLT/重定位核对，调用序列仍是 `TextSprite::setString(char const*)`、`drawText()`、`freezeDrawText()`。
- `this` 在 r0、UTF-8 字符串指针在 r1，和 core 的 `(void*,const char*)` 调用一致。比较的原生字段 `+0x16c/+0x2d5/+0x378` 在两版相同。

## SetMode

- 旧 view RVA `0x188b7c`、新 `0x18910c` 同样是 Thumb→ARM PLT。
- GOT：旧 `0xb8561c`、新 `0xb86928`；均解析为 `_ZN2ux6wgtsys6Widget7setModeENS1_10WidgetModeE`。
- libObj 实体旧 Thumb RVA `0x619669`、新 `0x613c1d`，12 字节完全相同：从 `this` 取 vtable，再取 `vtable+0x18`，通过 BLX 调用，r1 模式参数保持传递。
- 因此 shim 的 `(Widget*, int)` 接口和 Thumb bit 保持有效；`menu+0x97c` 是调用侧布局，以上 PLT/函数证据本身不能替代其真机对象检查。

## V1_ANCHOR

| 项 | 原厂 2.00 | 原厂 2.03 |
|---|---|---|
| 正式 `.bss` / RW PT_LOAD 的内存终点 | 0xd9e550 | 0xd9f98c |
| 选定 anchor RVA | 0xd9e550 | 0xd9ff00 |
| 按 4 KiB 取整的映射终点 | 0xd9f000 | 0xda0000 |
| anchor 距正式终点 | 0 | +0x574 |
| anchor 距取整页尾 | 0xab0 | 0x100 |

两版选定 8 字节范围都没有 dynsym owner，也没有重定位目标与其重叠。新 anchor 是**正式段逻辑终点之后的页尾 padding cave**；不能称其为已声明的 `.bss` 对象。`core.c` 在这里写两个 32-bit 值（magic、状态块指针），需要 8 字节。

在标准 4 KiB Linux ELF 加载语义下该位置落在 RW 尾页以内，空间足够；本轮未观测相机 `/proc/PID/maps`、实际读写权限、初始值、其他 mod 占用或热启动状态。这些真机未知必须保留，不能只以离线 39 项工具测试替代硬件确认。

## 文件身份

- 2.00 view SHA-256：`1e524d4e97e6f0a1fc45e45dbbabec2f5d1a84d59d27e2d22e76f5fad73e2abe`
- 2.03 view：`236532d4434ceaf5b575aca284fbdca99c8bb4cf2eea638c3f2064feb3182d77`
- 2.00/2.03 libObj 身份和完整指令列表保存在配套 JSON。

复核时注意 ARM modified-immediate 的 rotate 编码：旧 SetMode 的第二条 ARM `ADD` 可被 Capstone显示为 `#252,#20`，其数值是 ROR(0xfc,20)=0xfc000；不能误作 252。此次 GOT 计算直接从机器字解码 rotate 后再核对重定位。
