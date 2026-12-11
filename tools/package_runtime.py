#!/usr/bin/env python3
"""Package a verified local runtime with credits and no Sony firmware."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from install_fw203 import verify_local

README = """# Sony A7C Open Plugin v0.4.0 — FW 2.03 移植适配版

**紧急维护：ShutterSound 点击菜单可能导致死机，当前整包暂停新安装。不要进入快门音效菜单。**

本包移植自 waisiwei17 主仓库 sony-a7c-open-plugin v0.4.0，目标是
一代 ILCE-7C 原厂 FW 2.03（39119_08.2026013101）。采用精确二进制
补丁适配，未从闭源组件源码重新编译；本包不是 Sony 固件更新文件。

感谢 waisiwei17 及主项目贡献者提供原插件与 v0.4.0 发布包：
https://github.com/waisiwei17/sony-a7c-open-plugin
感谢 tinthien7918 及参考项目贡献者提供 2.03 移植实现与参考：
https://github.com/tinthien7918/sony-a7c-lut-and-menu
感谢 dino2048 及 zv-e10-toolkit 贡献者提供 Jiritsu 连接依据：
https://github.com/dino2048/zv-e10-toolkit

原插件及相应代码、组件的署名和权利归原作者与贡献者所有；请保留
LICENSE、NOTICE、THIRD_PARTY_NOTICES.md，遵守非商业等原有条款。

## 教程与本版差异

原 v0.4.0 手动教程（针对 FW 2.00，供了解功能、SD 布局和原版流程）：
https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.4.0/docs/MANUAL_INSTALL.md
原版升级与使用说明：
https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.4.0/docs/UPGRADE_AND_FAQ.md

本次 2.03 的本地校验、SD 九件及候选连接/安装步骤见随包
docs/INSTALLER.md、docs/TRANSPORT.md；配套源码和安装器在：
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter
请将本包解压到配套仓库的 output/v0.4.0-fw203-final/，先运行
python install_fw203.py --mode verify-local
相机首次安装使用本版 install_fw203.py 的显式步骤；原版安装器的
FW 2.00 检查与连接方法不能直接替代本版 2.03 安装流程。

本包包含六件引导和 SD 九件运行文件、原版 LUT/音效辅助工具以及
校验报告；不含 Sony 固件、电脑驱动或配套 Python USB 依赖。
2026-12-11 实测的已发布 ZIP SHA-256 为
7ffa99a954ca8d25c180455e068f9fcb0f5ab8f84a377732d4ddacf1178d988d。
该实测记录仅对应已发布对象；重新生成包仍需核对运行组件哈希。
已确认安装、冷启动、Mods，以及触控、照片输出和回退反馈；
音效先前通过结论已撤回：首次点击无响应，再点死机，取电池恢复。
安装前必须阅读在线 KNOWN_ISSUES.md；目前仅允许离线核验。
EVF/LCD、滤镜实时预览/导入逐项结果及长期稳定性待补充。详情：
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/docs/HARDWARE_TEST.md
Codex 安装指令：
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/docs/AI_INSTALL.md
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=ROOT / "output/v0.4.0-fw203-final")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/A7C-v0.4.0-FW2.03-Runtime-Experimental.zip")
    args = parser.parse_args()
    verify_local(args.package, ROOT / "profiles/v0.4.0-fw203.json")
    profile = json.loads((ROOT / "profiles/v0.4.0-fw203.json").read_text(encoding="utf-8-sig"))
    paths = {item["path"] for item in profile["files"]}
    paths.update("sd_card_files/a7c_boot/" + name for name in ("core.bin", "mlv2.req", "mlv2_guard", "zvc_fl4.ko"))
    paths.update(("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md", "MANIFEST.sha256", "UPSTREAM_MANIFEST.sha256",
                  "a7c_pack_lut_bundle.py", "a7c_sound_studio.html", "LUT_IMPORT_GUIDE.md"))
    contents = {relative: (args.package / relative).read_bytes() for relative in sorted(paths)}
    report = json.loads((args.package / "ADAPTATION_REPORT.json").read_text(encoding="utf-8-sig"))
    report["source"] = "original-v0.4.0-release (local input path omitted)"
    contents["ADAPTATION_REPORT.json"] = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    contents["README_FW203.md"] = README.encode()
    contents["READ_ME_FIRST.txt"] = README.encode()
    for relative in ("docs/INSTALLER.md", "docs/TRANSPORT.md"):
        contents[relative] = (ROOT / relative).read_bytes()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for relative, data in sorted(contents.items()):
            info = zipfile.ZipInfo(relative, date_time=(2026, 12, 11, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
    print(f"{hashlib.sha256(args.output.read_bytes()).hexdigest()}  {args.output.name}")


if __name__ == "__main__":
    main()
