# FW 2.03 连接层

> 旧版资料，仅适用于本页标明的版本。要安装或升级到 v1.0，请看 [v1.0 安装指南](V100_INSTALL.md)。

> 2026-12-11 暂停安装的提示针对旧版快门音效故障包。[SS-001 修正版](SS001_HARDWARE_VALIDATION.md)已通过专项复测。安装 v0.5.1 请按 [v0.5.1 首次安装](V051_INSTALL.md)执行。

`fw203_transport.py` 基于 [dino2048/zv-e10-toolkit](https://github.com/dino2048/zv-e10-toolkit) 的 MIT Jiritsu 后端，为 A7C 一代的 `39119_08.2026013101` 加了独立版本锁。已有精确匹配机型的实机连接、安装回读与冷启动案例，见 [实机记录](HARDWARE_TEST.md)。开发离线测试与测试者观察分别记录。

本文件说明库接口，不会自动连接相机。安装入口由上层工具统一提供。

依赖已固定在 `transport-toolkit` commit `7f1acbe6a8b5c7f074583d90663729ca30f4cdd4`。在仓库根目录显式执行 `python tools/prepare_inputs.py --version v0.5.1 --download`，会按 SHA-256 校验并在本地准备 toolkit 和原版发布包中的 PMCA 源码；这些输入不入库。本工具的 USB 依赖见 `requirements-usb.txt`，安装入口会定位本地 vendor_usb。准备环境本身不连接相机。不要自动运行随 Sony 固件附带的更新器。

接口例子（只有显式调用此函数时才建立 USB 会话）：

```python
from fw203_transport import run_with_camera

def inspect(transport):
    version = transport.read_file('/version.txt')
    rc, mounts = transport.run_sh('busybox cat /proc/mounts')
    return {'version': version.decode(), 'rc': rc, 'mounts': mounts}

# toolkit_path 可以是仓库根目录或它的 linux/ 目录。
# session_dir 必须是新建或为空的本地目录。
result = run_with_camera(
    inspect,
    toolkit_path='transport-toolkit',
    session_dir='sessions/a7c-001',
)
```

`run_sh/sh` 返回 `(exit_code, output)`。`write_file/write_ram_file` 只接受 A7C 插件 RAM 暂存路径，最大 256 KiB；不会直接写引导分区。调用者须检查返回值，安装由上层处理。

首次连接即使只读业务，也会临时上传自写 loader 和脚本到 `/tmp/jiritsu`；该目录在 A7C 上属于持久存储。正常结束会删除这三个文件，状态保存在 `session_dir/a7c-transport-status.json`。关闭服务后需要物理断电结束 RAM 子进程。遇到原有 loader、未知固件、非 root、读回失败或超时会停止，不重试注入。

离线验证：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_fw203_transport.py -v
```

详细来源、实际固件符号和未知项见 [连接层证据](../evidence/transport-analysis.md)。

## Windows 两种 USB 身份的实测经验

成功案例使用正常模式 `054C:0D29`、服务模式 `054C:0336`，两者均为 libusb-win32 1.4.0.0。第一次体检在模式切换后超时，测试者报告原因是服务模式没有驱动；补齐后通过。驱动版本是该案例环境，不应盲目套用到其他硬件或接口。

AI 可以只读核对设备和硬件 ID；Zadig 选设备与替换驱动由用户手动完成。不要按相似名称自动选取，更不能影响蓝牙或其他 USB 设备。服务模式超时后保留日志，先排查驱动、线材/接口与连接稳定性；恢复前核对已有事务进度，再依据授权使用新 session，禁止自动反复注入或重放持久写入。
