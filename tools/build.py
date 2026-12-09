"""發布用：把 借書小幫手/ 打包成 dist/library-helper.zip，並更新 README 裡的版本號。
用法：python tools/build.py（在 repo 根目錄或任何地方都可）"""
import json, pathlib, re, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT = ROOT / '借書小幫手'
ver = json.loads((EXT / 'manifest.json').read_text(encoding='utf-8'))['version']

out = ROOT / 'dist' / 'library-helper.zip'
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(EXT.rglob('*')):
        if f.is_file():
            # 固定時間戳，內容沒變時 zip 也不會變
            info = zipfile.ZipInfo(str(pathlib.Path('借書小幫手') / f.relative_to(EXT)).replace('\\', '/'), (2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, f.read_bytes())

readme = ROOT / 'README.md'
s = readme.read_text(encoding='utf-8')
s = re.sub(r'下載最新版（v[\d.]+）', f'下載最新版（v{ver}）', s)
readme.write_text(s, encoding='utf-8')
print(f'v{ver} -> {out} ({out.stat().st_size // 1024} KB)')
