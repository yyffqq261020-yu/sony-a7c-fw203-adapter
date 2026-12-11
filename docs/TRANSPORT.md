# FW 2.03 候选连接层

`fw203_transport.py` 基于 [dino2048/zv-e10-toolkit](https://github.com/dino2048/zv-e10-toolkit) 的 MIT Jiritsu 后端，为 A7C 一代的 `39119_08.2026013101` 加了独立版本锁。当前状态是离线测试通过，尚无本次 A7C 真机验证。

本文件说明库接口，不会自动连接相机。安装入口由上层工具统一提供。

依赖已固定在 `transport-toolkit` commit `7f1acbe6a8b5c7f074583d90663729ca30f4cdd4`。在仓库根目录显式执行 `python tools/prepare_inputs.py --download`，会按 SHA-256 校验并在本地准备 toolkit 和原版发布包中的 PMCA 源码；这些输入不入库。本工具的 USB 依赖见 `requirements-usb.txt`，安装入口会定位本地 vendor_usb。准备环境本身不连接相机。不要自动运行随 Sony 固件附带的更新器。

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
