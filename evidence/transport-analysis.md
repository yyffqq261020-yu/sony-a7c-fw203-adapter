# A7C FW 2.03 首次安装通道调查与候选实现

2026-12-11。仅离线阅读、反汇编与 mock；没有连接相机、启动 USB、安装驱动或运行 Sony 更新器。

## 结论

已有公开的 Jiritsu 后端可作为 2.03 候选通道，不能继续依赖旧 FileControl (`0xFF01`) / Terminal (`0x601:0x1f`)。参考仓库的 dependency injection 本身不提供这层实现。已交付项目根目录 `fw203_transport.py`，在唯一服务 callback 中复用 Jiritsu 后端，以 A7C 专用实例版本锁接入；不修改原 toolkit，也不篡改其 ZV-E10 版本表。

候选通道仍没有本次 A7C 真机验证。它提供可审阅、可离线测试的实现，不等于首次安装已经成功。

## 公开来源

- [dino2048/zv-e10-toolkit](https://github.com/dino2048/zv-e10-toolkit)，本地 `transport-toolkit/`，commit `7f1acbe6a8b5c7f074583d90663729ca30f4cdd4`，MIT。
- 其 `linux/host/zve10_jiritsu.py:14` 当前只有 ZV-E10 的 `30110_05...` / `30110_06...` 版本；不能把命令行 `--firmware 2.03` 当成适配 A7C 的证明。
- `zve10_jiritsu.py:54` 两次读精确版本后才 MOUNT/上传；`:111` root-ready 必须完整匹配四个零 UID；`:155` 命令限 8192 ASCII 字符、结果限 64 KiB；`:419` 正常 close 删除三个 loader 文件，保留 RAM 子进程直至物理断电。
- `zve10_common.py:83` `connect(callback)` 调用 Sony-PMCA-RE 的 `senserShellCommand(complete=callback)`。PMCA 的有 callback 分支不启动旧 service shell。回调内先 `camera.readHasp()`，再启动 Jiritsu。
- `zve10_read_file_jiritsu.py:47` 为 Jiritsu GET_FILE；普通文件可直接读取，proc/sys 必须通过 shell cat。原代码支持加密返回解码。
- [huannanfeng/a7c-203-look-kit](https://github.com/huannanfeng/a7c-203-look-kit) 声称在 A7C 2.03 使用该 shell；它没有提交独立通道封装。它的驱动/PC Remote 说明与当前 toolkit 的 Mass Storage / libusb-win32 说明不一致，不能照搬为本次已验证配置。
- `chanhf/sony-a7c-menu-touch-2.03` 的 PC 工具仍依赖未附带的 `cam.py` 与外部 terminal client；不是独立可用的 transport。

## 实际 2.03 固件证据

用户原厂更新包解出的 `.../nflasha15_unpacked/lib/libJiritsu.so`：174,860 B，SHA-256 `471e424ad31bbcdbe4f4c6803c861711def7ba8e25b5b099bfbdb0453136b5cb`。

`.dynsym` 实际存在：`adj_cmd_get_file=0x5469`、`adj_cmd_set_file_path=0x52a9`、`adj_cmd_set_file2=0x5b01`、`cmd_mount=0x64d1`、`CImJiritsu::jit_thread=0x74c1`。库内同时包含 `/tmp/jiritsu/libJit.so`、`run` 动态加载错误及 Jiritsu SET_FILE2/GET_FILE 命令字符串。选定函数 Capstone 静态反汇编已保存 `jiritsu203-disassembly.json`。

这些证据说明对应协议与动态加载实现存在；未观测本机 USB 运行、返回状态、root shell 或首次安装。

## loader 依据

Toolkit 自写 `helpers/jiritsu-shell/launch.S` 只使用 ARM Linux `fork/close/open/dup2/execve/exit` 系统调用、PC-relative 字符串，无 Sony 函数地址和导入。440 B `launch.so` SHA-256 为 `c22deba2d43a6643c628a0dd5e7f524fa7b50dcc766fcee0eb37d667895c4b24`。

它执行 `/bin/sh /tmp/jiritsu/run.sh`。`/tmp/jiritsu` 位于相机持久分区，整个连接过程不应被描述为“相机零写入”或“纯 RAM”。正常清理后需关机、拔 USB、取电池结束剩余 RAM 子进程。已有 loader 文件会停止，绝不覆盖未知工作区。

## 接口与测试

`run_with_camera(callback, toolkit_path, expected_version=..., session_dir=..., pmca_path=...)` 是唯一连接入口；导入模块不接触 USB。版本只接受 `39119_08.2026013101`。`FW203Transport` 提供 `run_sh/sh`、`read_file`、`write_ram_file/write_file`、`close`。

写接口限定 A7C 的 `/tmp_bt/` staging 路径；按 64 KiB 分块传输，完整回读 `.part` 后才原子替换目标，再回读。相机持久引导安装由上层审计过的 installer 负责。读取、上传与执行始终复用同一 callback，不开启竞争 USB 会话。

8 项离线测试通过：精确双版本读、错误机型在 MOUNT 前停止、非 root 拒绝、已有 loader 保留、分块与回读、坏回读保留目标、路径范围、禁用任意版本覆盖。Mock 对旧 FileControl、旧 Terminal 的调用会立即失败。它们不替代真机测试。

## 依赖边界

`fw203_transport.py` 校验六个 toolkit 文件和 loader 的 SHA-256；源文件有变化会停止，避免后续更新悄然改变通道。运行时需 toolkit `linux/requirements.txt` 中的依赖、Sony-PMCA-RE；其 setup 脚本固定 PMCA commit `a82f5baaa8e9c3d9f28f94699e860fb2e48cc8e0`。本次没有安装这些 USB 依赖或任何驱动。

`pmca_path` 可指向显式提供的 PMCA package 目录。不得将 ZV-E10 的已实测状态、环境尺寸或存储容量当成 A7C 的已实测结论。
