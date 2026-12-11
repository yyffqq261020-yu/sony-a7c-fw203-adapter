# libInfraFsys 四组件补充适配

仅改 SMOD 的 RLC1 会漏掉独立的本机文件系统解析器：LookPicker、ShutterSound、AspectCrop 和 core 的 SD 同步器都校验 `libInfraFsys.so` 的文件长度与首页指纹，再从运行时库基址构造调用入口。这些相对函数偏移由 Thumb ADD/ADDW 指令构造，未列在 RLC1 中。

已生成独立片段 `profiles/fsys-v040-fw203.json`，在 SMOD/boot 阶段之后应用，覆盖四组件的 44 个精确编辑。未修改原 SMOD profile、boot profile 或 master profile。原文件未改，未连接相机。

## 原厂库证据

| 项 | 2.00 | 2.03 |
|---|---|---|
| 文件长度 | 427984 | 428492 |
| 首 4096 字节 FNV-1a | 0x01e02c42 | 0x6ad1d18a |
| 完整 SHA-256 | cd5da9bd1698ff052b0fc721fa8740485a7db7852826aa7f6af14062ba880d9a | 90c6a1bf97c292634b00acb5b4c612e5120ed5996a281b683cec89010ace437b |

| `.dynsym` 名称 | 2.00 RVA（不含 Thumb bit） | 2.03 RVA |
|---|---|---|
| Fsys_GetMountDrives | 0x188a0 | 0x18a0c |
| Fsys_Close | 0x18e54 | 0x18fc0 |
| Fsys_Read | 0x18f1c | 0x19088 |
| Fsys_Write | 0x19138 | 0x192a4 |
| Fsys_FindFirst | 0x19d1c | 0x19e88 |
| Fsys_FindNext | 0x19f08 | 0x1a074 |
| Fsys_Remove | 0x1a070 | 0x1a1dc |
| Fsys_Mkdir | 0x1a774 | 0x1a8e0 |
| Fsys_Open | 0x1e410 | 0x1e57c |

九个函数分别核对两版的精确符号名、类型/入口、函数大小及前 8 字节。原解析器用来拒绝错误入口的 8 字节签名在两版完全相同，原签名检查保留。

LookPicker、ShutterSound、core 各使用六项；AspectCrop 额外使用 Write/Remove/Mkdir，共九项。只改 Open/Read 仍会留下裁切保存和目录管理故障。

## 指令层处理

- 普通组合地址保留高 anchor，将低 ADD 改为同宽 ADDW。例：GetMountDrives `base+0x18800+0xa0` 改成 `base+0x18800+0x20c`；Close/Read 分别使用 `+0x1c0/+0x288`。
- Open 原来的组合是 4 字节 ADD + 2 字节 ADDS。新低值无法直接放进原 8-bit ADDS；改用已核对且保存在 callee-saved 寄存器中的 Read 指针：`Read+0x5400+0xf4=base+0x1e57c`。
- AspectCrop 的 Remove 使用 `FindNext+0x100+0x68`；其 Open 使用 `Remove+0x4300+0xa0`。两个组合仍各占原来的 6 字节。
- 没有插入指令或改变后续跳转/生命周期/重定位布局。所有最终 API 指针仍在原 store 指令中写入原字段，并设置原来的 Thumb bit。

## LookPicker 的哈希比较域

LookPicker 经编译优化，在 FNV 循环最后一次乘法之前比较寄存器，不直接保存 `0x01e02c42`。源 file+`0x1e2c` 的比较常量是 `0x50b453f6`。

```text
old_pre = old_fnv4096 * inverse(16777619) mod 2^32 = 0x50b453f6
new_pre = new_fnv4096 * inverse(16777619) mod 2^32 = 0xaaca868e
```

其余三组件保存直接指纹，分别更新为 `0x6ad1d18a`。未更改 FNV seed 或 prime。

## 输入与最终身份

FSYS 片段输入是先应用指定 SMOD/boot profile 后的中间 SHA，输出如下：

| 组件 | 精确编辑数 | 最终 SHA-256 |
|---|---:|---|
| LookPicker.mod | 10 | 50b5210f9f3d10c61a5c071681f0bf4c2013eb8969ac75672804d1a1d886efa3 |
| ShutterSound.mod | 10 | c45174b9f1d79602f6c7d8d40cb785919ee00033259ff53e5c166dd5db2b49a8 |
| AspectCrop.mod | 14 | 86f51ed690548096df700a1e296ac82b3cac870056ccff7fc4700c87f04d11ba |
| core.bin | 10 | 049109962d9924f5d03a47ec1dabaa1f97c4fcdf6ff5f4f710e6bba9114fd312 |

core 中间输入固定为 `bdb0e40228634eb7b9ebd6f391aaf8d97174f7652af4eff3fba12538509a4e32`。以后 boot/core 编辑改变，应重新生成或明确重基线，不应静默接受不同输入。

## 验证与范围

`evidence/build_fsys_profile.py` 的原生库断言全部通过。受限符号解释器读取实际指令字节，分别沿旧/新解析器“所有签名通过”路径追踪，核对 27 次签名调用的实际原厂函数 bytes，以及 27 个最终 Thumb API 指针写入原字段。它验证的是此条地址构造路径，并非相机上的真实 ARM 执行。

随后使用实际 `adapter.apply_bytes` 串联原片段与 FSYS 片段，检查输入/输出 SHA、MLCR/SMOD code FNV、SMOD RLC1 FNV、布局和源文件未变。四组件通过，结果见 `fsys-profile-validation.json`；原生符号及指令路径证据在 `fsys-port-proofs.json`。

合并 master 时必须按阶段算最终字节，再相对最初文件取差异。不可直接拼接两份 profile 的 FNV edit，因为它们会修改同一个 checksum 字段。

尚未验证：真实机身文件系统 API 的线程/时序行为、SD 枚举/同步、滤镜导入、音效文件读取、JPEG 裁切写入/目录/删除路径。包括这些在内的相机功能仍需真机验收。此补充不能把 RLC1 的离线成功升级为硬件验收成功。
