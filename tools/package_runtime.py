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
from release_catalog import RELEASES

README = """# Sony A7C Open Plugin v0.4.0 — FW 2.03 移植适配版

**本包包含 SS-001 的 14 处音效地址修正。** 构建及哈希记录只证明文件与已审阅 profile 相符；当前实机范围请看仓库的版本验证记录。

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

本次 2.03 的历史版本地校验、SD 九件及连接/安装步骤见随包
docs/AI_INSTALL.md、docs/TRANSPORT.md；配套源码和安装器在：
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter
请将本包解压到配套仓库的 output/v0.4.0-fw203-final/，先运行
python install_fw203.py --mode verify-local --package output/v0.4.0-fw203-final --profile profiles/v0.4.0-fw203.json
相机首次安装使用本版 install_fw203.py 的显式步骤；原版安装器的
FW 2.00 检查与连接方法不能直接替代本版 2.03 安装流程。

本包包含六件引导和 SD 九件运行文件、原版 LUT/音效辅助工具以及
校验报告；不含 Sony 固件、电脑驱动或配套 Python USB 依赖。
旧 Runtime-Experimental 包的快门音效曾出现第二次点击后死机，不要用于新安装。
本包 ShutterSound.mod SHA-256 为
5d1c7eac295e466ef1579fff37f746b9f7e02496a1c033cd2805c94df11d270b。
当前实机范围与照片：
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/docs/SS001_HARDWARE_VALIDATION.md
EVF/LCD、滤镜导入与长期稳定性仍需更多实机记录。
Codex 安装指令：
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter/blob/main/docs/AI_INSTALL.md
"""
README_V050 = """# Sony A7C Open Plugin v0.5.0 — FW 2.03 适配包

**本包包含 SC-001 修正版。** 构建及哈希记录只证明本包字节与已审阅 profile 相符；最新实机范围请查看本仓库的版本验证记录。旧首测故障模块 SHA `01778826...3a0b` 不得再用。

本包是 [waisiwei17 主项目 v0.5.0](https://github.com/waisiwei17/sony-a7c-open-plugin/releases/tag/v0.5.0)
的二进制移植，目标为一代 ILCE-7C 原厂 FW 2.03（39119_08.2026013101）。
原有 11 件运行组件与上游 v0.4.0 发布包逐字节相同；新增 ScreenCal.mod
经 2.00/2.03 原厂库逐处映射，并修复首次打开时的构造函数地址计算错误。
修正版 ScreenCal.mod SHA-256 为 a0ba0775114c5fb183d748015bf546b7361d10b8ea8a3b1d4766e44e003534e6。
本包不是 Sony 固件更新或闭源组件源码重编译。

感谢 waisiwei17 及原项目贡献者制作主项目；感谢 tinthien7918 及其项目贡献者
提供 FW 2.03 移植方案与参考；感谢 dino2048/zv-e10-toolkit 的连接依据。
本 FW 2.03 移植版由 yyffqq261020-yu 发布与维护：
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter
转载、制作教程或再分发时，请同时注明原插件项目、FW 2.03 参考项目和本移植仓库。
严格非商业用途。严禁任何收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。
保留 LICENSE、NOTICE、THIRD_PARTY_NOTICES.md，遵守原项目非商业条款。
Sony、α7C、ILCE-7C 为 Sony Corporation 的商标或注册商标；本项目与索尼公司无关。
请严格核对机身屏幕 Ver. 2.03，异常时立即停止。

原版教程面向 FW 2.00，仅用于功能说明：
https://github.com/waisiwei17/sony-a7c-open-plugin/blob/v0.5.0/docs/MANUAL_INSTALL.md

FW 2.03 移植证据、根因与实机测试范围：docs/V050_ADAPTATION.md、docs/V050_HARDWARE_VALIDATION.md、docs/V050_FRESH_INSTALL_FEEDBACK.md。
已有 v0.4.0 SS-001 底座的快速升级步骤：docs/V050_UPGRADE_FROM_V040.md。
本仓库：https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter
完整包请解压至 output/v0.5.0-fw203-sc001-validated/，然后执行：
python install_fw203.py --mode verify-local --package output/v0.5.0-fw203-sc001-validated --profile profiles/v0.5.0-fw203.json

原版 FW 2.00 安装器不能用于本移植包。对已安装本仓库 v0.4.0 FW 2.03
底座的机身，先核对模块哈希并按 docs/V050_HARDWARE_VALIDATION.md 的范围逐项复测。
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=tuple(RELEASES), required=True)
    parser.add_argument("--screen-only", action="store_true", help="v0.5.0 existing-install upgrade candidate with ScreenCal only")
    parser.add_argument("--package", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.screen_only and args.version != "v0.5.0":
        parser.error("--screen-only requires --version v0.5.0")
    spec = RELEASES[args.version]
    if args.package is None:
        args.package = ROOT / spec.output_dir
    if args.output is None:
        name = spec.upgrade_archive if args.screen_only else spec.runtime_archive
        args.output = ROOT / "artifacts" / name
    profile_path = ROOT / "profiles" / spec.profile_name
    verify_local(args.package, profile_path)
    profile = json.loads(profile_path.read_text(encoding="utf-8-sig"))
    paths = ({"sd_card_files/mods/ScreenCal.mod"} if args.screen_only else {item["path"] for item in profile["files"]})
    if not args.screen_only:
        paths.update("sd_card_files/a7c_boot/" + name for name in ("core.bin", "mlv2.req", "mlv2_guard", "zvc_fl4.ko"))
        paths.update(("MANIFEST.sha256", "UPSTREAM_MANIFEST.sha256", "a7c_pack_lut_bundle.py",
                      "a7c_sound_studio.html", "LUT_IMPORT_GUIDE.md"))
    paths.update(("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md"))
    contents = {relative: (args.package / relative).read_bytes() for relative in sorted(paths)}
    report = json.loads((args.package / "ADAPTATION_REPORT.json").read_text(encoding="utf-8-sig"))
    report["source"] = "original-" + args.version + "-release (local input path omitted)"
    contents["ADAPTATION_REPORT.json"] = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    readme = README if args.version == "v0.4.0" else README_V050
    if args.screen_only:
        readme = """# v0.5.0 / FW2.03 ScreenCal 单模块候选

**本 ZIP 只含新增的 `sd_card_files/mods/ScreenCal.mod` 和说明/版权文件；不是完整新装包。** 此模块在一台既有 v0.4.0 底座的 FW2.03 机身完成短程复测；完整包首次安装另有用户反馈，范围见本仓库最新记录。

先核对修正模块 SHA-256：a0ba0775114c5fb183d748015bf546b7361d10b8ea8a3b1d4766e44e003534e6。
首测故障模块 SHA-256：017788269d421af0e91dad513616179bec7ecabe7169b85162362dda4c423a0b；绝不能复用。
备份、升级步骤、测试范围与回退见 docs/V050_UPGRADE_FROM_V040.md、docs/V050_ADAPTATION.md、docs/V050_HARDWARE_VALIDATION.md。不要直接复制原作者 FW2.00 的升级包。

本模块移植自 waisiwei17/sony-a7c-open-plugin v0.5.0：
https://github.com/waisiwei17/sony-a7c-open-plugin
致谢 tinthien7918 的 FW2.03 参考项目及 dino2048 的连接依据。保留随包 LICENSE、NOTICE 与 THIRD_PARTY_NOTICES.md。
本 FW2.03 移植版由 yyffqq261020-yu 发布与维护：
https://github.com/yyffqq261020-yu/sony-a7c-fw203-adapter
转载、制作教程或再分发时，请同时注明原插件项目、FW2.03 参考项目和本移植仓库。
严格非商业用途；严禁任何收费代装、淘宝/闲鱼/付费群倒卖、软硬件捆绑或去署名再分发。
Sony、α7C、ILCE-7C 为 Sony Corporation 的商标或注册商标；本项目与索尼公司无关。只用于一代 ILCE-7C 原厂 Ver. 2.03。
"""
        contents["SCREEN_ONLY_SHA256SUMS.txt"] = (hashlib.sha256(contents["sd_card_files/mods/ScreenCal.mod"]).hexdigest() + "  sd_card_files/mods/ScreenCal.mod\n").encode("ascii")
    contents["README_FW203.md"] = readme.encode()
    contents["READ_ME_FIRST.txt"] = readme.encode()
    documents = ("docs/AI_INSTALL.md", "docs/TRANSPORT.md") if args.version == "v0.4.0" else ("docs/V050_ADAPTATION.md", "docs/V050_HARDWARE_VALIDATION.md", "docs/V050_FRESH_INSTALL_FEEDBACK.md", "docs/V050_UPGRADE_FROM_V040.md", "docs/AI_INSTALL_V050.md")
    for relative in documents:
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
