# FW 2.03 v1.2.0 · SD 卡中文显示名与 GalleryTouch 子菜单

这是面向 **ILCE-7C FW 2.03 + 本仓库 v1.2.0 中文版** 的可选文本汉化工具，只处理
SD 卡上的 `.mod` 文件；不连接相机，不修改底座、固件、USB 驱动或已有发布包。

## 改了什么、为什么

v1.2.0 中文包的功能界面基本已是中文，但以下显示文字仍来自英文构建：

- **Mods 列表显示名**：`Aspect Crop`、`Gallery Touch`、`Look Picker`、`Menu Touch Full`
  改为 `构图裁切`、`回放触控`、`创意滤镜`、`菜单触控`。只改 SMOD 文件头的显示名，
  文件名、功能、钩子和校验不变。Mods 按显示名排序，改名后条目位置随之变化。
- **GalleryTouch 子菜单**：`Pinch speed`、`Double tap`、`Pinch start`、`Left edge`、
  `Index swipe` 及其选项值改为中文。以原版 v1.2.0 为基准，最终 `GalleryTouch.mod`
  只有文件头显示名、SMNU 文本槽和该表 FNV 校验与原来不同；选项默认值、顺序和代码不变。

**不在范围**：`Mod Status`、`ON/OFF`、`< Back` 属于机身底座 `core.bin` 的加载器文字，
不在 SD 卡模块内，本工具不改，也不处理参数跨重启持久化。

## 用法

默认输入是本仓库的原始文件
`artifacts/a7c-open-plugin-v1.2.0-all-mods-zh-FW2.03.zip`（SHA-256
`cfd989dfbefb02249613e6d40fe0c51debcfc2b85847d18709d77cb9923143b1`）。仅需 Python 3.10+，
不访问网络或 USB；输出目录必须尚不存在。

```powershell
python -I -B experimental\localization_zh_fw203\localize_sd.py --out output-zh
```

```bash
python3 -I -B experimental/localization_zh_fw203/localize_sd.py --out output-zh
```

输出 `output-zh/mods/` 下十个插件和 `SHA256SUMS.txt`。将 `mods` 中文件合并到已有插件卡
的同名目录并覆盖同名文件；保留照片、`ZVC`、音效和其他文件，不要覆盖整个文件夹。随后
安全弹出、按现有换卡流程断电冷启动。原始 v1.2.0 同名模块可用于回退。

本工具只生成 SD 文件，不代表完成了新的机身安装，也不会把中文文案自动带入未来版本。

## 离线检查

```bash
python -I -B -m unittest discover -s experimental/localization_zh_fw203 -v
```

测试核对输入/输出哈希、只读文件结构与校验、仅文本槽发生变化，以及无效输入/已有输出
会被拒绝。实机反馈：一台原版 ILCE-7C FW 2.03 上四个中文显示名及 GalleryTouch 五个
中文设置项/选项正常显示；`Mod Status` 等加载器文字保持英文。这是有限范围的机主反馈。
