"""只读核对 FW 2.03 纯版原卡。运行时不连接相机，不导入卡上代码。
原作 https://github.com/waisiwei17/sony-a7c-open-plugin
yyffqq261020-yu · v1.2.0 · 仅限非商业用途。
"""
import hashlib
from pathlib import Path
import stat
import sys

V120 = {
    "mods/AspectCrop.mod": "da331a6b992e4bd79d918da79fdf7f352480226dcf33e4ee57aef4440f300600",
    "mods/FocusBracket.mod": "85f6c80f1e1d8fe9621f14b40b21d47784cc31f9eb99692bc0a99ecb43082ae6",
    "mods/GalleryTouch.mod": "cb228ead22ce93faccdd42805191f0782fdaaaa4f1b98cc408869315c956d346",
    "mods/HistLevel.mod": "714811110e74b3cdf76fbc3dfaf71a5bea8354d6f7d3a3ad1d8aca738bbd6c04",
    "mods/LookPicker.mod": "62e1179e43a23fc2617cd9810e961620e01426c051ca21e3c261d4665c90dfe1",
    "mods/MenuTouchFull.mod": "11167ce6e5e803d2ac975b159c03057b2811b81f6cf6fb908a38dfefd4740e3e",
    "mods/RearLcd60fps.mod": "810f5ef6e73bbaf5802ceab7e6df82a9752f819ae131cddf71f6f9bfaad3a5b0",
    "mods/RecTally.mod": "7c5b56a1bab4ce3ad997d52650cb98ba50001ad232b59832209d61a264c745a1",
    "mods/ScreenCal.mod": "dc89167911d8f2a6d6b7a51605b1757edb37c43f230d35f3354f5520b9f254d2",
    "mods/ShutterSound.mod": "c5692a69c5b06b14e53cbad9adce6ffc6afc8ee65e544fc97697e9265e323dda"
}
V120_EN = {
    "mods/AspectCrop.mod": "a8312540869e1a8dc64a1cec5612356b6039d08892a18c7efc949f8dff32607b",
    "mods/FocusBracket.mod": "114fa771ba3a2715c8833400ddfc6af43b19867314d90207863649795571fb66",
    "mods/GalleryTouch.mod": "cb228ead22ce93faccdd42805191f0782fdaaaa4f1b98cc408869315c956d346",
    "mods/HistLevel.mod": "58dfa60299ca262d26f8df40261cf6454e36c0e0df21c5b80edde77c57bb12f1",
    "mods/LookPicker.mod": "68bbe7a1171695838921a0b4e42fc92035f71d8821891490f3bd5093b4417f74",
    "mods/MenuTouchFull.mod": "11167ce6e5e803d2ac975b159c03057b2811b81f6cf6fb908a38dfefd4740e3e",
    "mods/RearLcd60fps.mod": "d50f36fdc4f59143a5b970163c57c69b1d30c10d266f930f3bf67c5ce8ff4cf8",
    "mods/RecTally.mod": "55f97f5898009a6109a7f952ae551032598073f684ee7a07a6b8ac0a3084b36a",
    "mods/ScreenCal.mod": "4af309820712cd03ba5f949209ed8108a288b8a5145638a99fc357d417840bc4",
    "mods/ShutterSound.mod": "d084d1111fe04e2b7c9187d8517e5ae9faa710cadf690c50296f7a96ff1b6c77"
}
PREVIOUS = {
    'ZVC/a7c_extra_11.bin': '87cba169eec82cf29cb2d0b55c0dfddcb1409768767785aa3459a8f5ddf58dc3',
    'mods/AspectCrop.mod': 'a27706a75811ae1f0931baea62d85646eb5e26fdd7366c6fbee2796206c56557',
    'mods/LookPicker.mod': 'c87013d778b9cc0ef4ef211f7f5118681a1163cfaf73f539d5a7abcb05e57ca6',
    'mods/MenuTouchFull.mod': '11167ce6e5e803d2ac975b159c03057b2811b81f6cf6fb908a38dfefd4740e3e',
    'mods/RearLcd60fps.mod': '810f5ef6e73bbaf5802ceab7e6df82a9752f819ae131cddf71f6f9bfaad3a5b0',
    'mods/ScreenCal.mod': '2f6407e00c40a749630e17305f8e2acd02cd54a0015f87c583b4d274605ec86b',
    'mods/ShutterSound.mod': '0e464394358fb0b70873c398cfde5ab884be3dae04cb756f428d71c4aef3e78f',
}
UPDATE = {
    'mods/AspectCrop.mod': 'e45a0e2c0a02b0c2e28c0c9abe0824edf0c82ab25dd6c4943e3cf7d485c27599',
    'mods/FocusBracket.mod': '85f6c80f1e1d8fe9621f14b40b21d47784cc31f9eb99692bc0a99ecb43082ae6',
    'mods/LookPicker.mod': 'c693db2868a2fc45854553e70065e702d2677f8d1fd85fe10d5074e16293f1a5',
    'mods/ScreenCal.mod': 'dc89167911d8f2a6d6b7a51605b1757edb37c43f230d35f3354f5520b9f254d2',
    'mods/ShutterSound.mod': '5da57910462f6be50d5996679635b7524997b9bfb55ffeaf62b1dd11b3125149',
}
OPTIONAL = {
    'mods/OpenGate32.mod': '0699c64353e79cf67f9be107f3f6d8a78aded756b3435cd2abf613b619606c9e',
    'mods/SoftSkinMenu.mod': '03a9983b75fee15fa342414f2a43e5e77ce7eaf27ec7b19f9dc632c22e56f181',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check(path, directory=False):
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    require(kind(info.st_mode) and not (getattr(info, 'st_file_attributes', 0) & 0x400),
            '文件类型异常或含链接 ' + path.name)
    if not directory:
        require(info.st_size <= 2_000_000, '文件大小异常 ' + path.name)


def read(root, name):
    path = root
    for part in name.split('/'):
        check(path, True)
        path /= part
    check(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(card):
    check(card, True)
    require(not any(p.name.upper().startswith('A7C_') for p in card.iterdir()),
            '卡根目录有停用标记、旧底座或未完成任务，请先核实')
    check(card / 'mods', True)
    names = set()
    for file in (card / 'mods').iterdir():
        require(not file.name.lower().startswith('.fw203-'), '发现未完成的暂存文件')
        if file.name.lower().endswith('.mod'):
            names.add('mods/' + file.name)
    expected = dict(PREVIOUS)
    upgraded = 'mods/FocusBracket.mod' in names
    if upgraded:
        expected.update(UPDATE)
    newest = any('mods/'+n in names for n in ('GalleryTouch.mod','RecTally.mod','HistLevel.mod'))
    english = False
    if newest:
        marker = 'mods/LookPicker.mod'
        english = read(card, marker) == V120_EN[marker]
        expected.update(V120_EN if english else V120)
    selected = sorted(names.intersection(OPTIONAL))
    expected.update({key: OPTIONAL[key] for key in selected})
    require(names == {key for key in expected if key.endswith('.mod')},
            '默认插件缺失、文件名不符或存在未知插件，请检查 mods')
    for name, digest in expected.items():
        require(read(card, name) == digest, '校验不符 ' + name)
    version = 'v1.2.0 十项' if newest else 'v1.1.0 七项' if upgraded else 'v1.0 六项'
    if english:
        return 'FW 2.03 v1.2.0 EN core files and preset LUT verified. Optional files: ' + (', '.join(selected) or 'none') + '. File check only. No camera or functional test.'
    note = '、'.join(Path(n).stem for n in selected) or '无'
    return ('卡上文件符合 FW 2.03 ' + version + '及预设 LUT。选装为 ' + note +
            '。请比对升级前后的选装名单。仅核对文件，无法确认机身、固件或功能。')


if __name__ == '__main__':
    try:
        require(len(sys.argv) == 2, '用法 python -I -B verify_card_v120.py 原卡根目录')
        root = Path(sys.argv[1])
        require(root.is_absolute() and root == Path(root.anchor), '请指定读卡器盘符根目录')
        if sys.platform == 'win32':
            import ctypes
            require(ctypes.windll.kernel32.GetDriveTypeW(str(root)) == 2, '不是可移动盘，停止')
        print(verify(root))
    except FileNotFoundError as exc:
        sys.exit('停止核验。缺少文件或目录 ' + Path(exc.filename).name + '，请核对盘符、解压目录和所选组合。')
    except (OSError, ValueError) as exc:
        sys.exit('停止核验。' + str(exc))
