#!/usr/bin/env python3
"""Re-embed the two inlined pixel fonts of orbit-blades.html from its current text.

'Pix Latin' = Jersey 10 (printable ASCII and ×), 'Pix TC' = Fusion Pixel 12px
Proportional TC (only the Chinese characters and punctuation the page uses). Both are
SIL OFL 1.1, taken from the Fontsource npm packages and cached in ~/.cache/orbit-font/.

    pip install fonttools brotli
    python3 tools/orbit-font.py           # run after any text edit
    python3 tools/orbit-font.py --check   # only report characters missing from the subset
"""
import base64, io, re, sys, tarfile, urllib.request
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

PAGE = Path(__file__).resolve().parent.parent / 'orbit-blades.html'
CACHE = Path.home() / '.cache' / 'orbit-font'
FACES = {
    'Pix Latin': ('jersey-10', 'jersey-10-latin-400-normal.woff2'),
    'Pix TC': ('fusion-pixel-12px-proportional-tc', None),
}
VERSION = '6.0.0'


def files(pkg):
    out = CACHE / f'{pkg}-{VERSION}'
    if not out.exists():
        raw = urllib.request.urlopen(f'https://registry.npmjs.org/@fontsource/{pkg}/-/{pkg}-{VERSION}.tgz').read()
        out.mkdir(parents=True)
        with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
            for m in tar.getmembers():
                if m.isfile() and m.name.endswith('.woff2'):
                    (out / Path(m.name).name).write_bytes(tar.extractfile(m).read())
    return sorted(out.glob('*.woff2'))


def face_re(name):
    return re.compile(r"(@font-face\{font-family:'" + name + r"';src:url\(data:font/woff2;base64,)([A-Za-z0-9+/=]*)(\))")


def main():
    src = PAGE.read_text('utf-8')
    text = re.sub(r'base64,[A-Za-z0-9+/=]*', '', src)
    text = re.sub(r'/\*.*?\*/|(?<=\s)//[^\n]*', '', text, flags=re.S)
    want = {'Pix Latin': {chr(c) for c in range(32, 127)} | {'×'}, 'Pix TC': {c for c in text if ord(c) > 0x2000}}
    for name, (pkg, only) in FACES.items():
        if '--check' in sys.argv:
            data = face_re(name).search(src).group(2)
            have = set(map(chr, TTFont(io.BytesIO(base64.b64decode(data))).getBestCmap())) if data else set()
            print(name, 'missing:', ''.join(sorted(want[name] - have)) or 'none')
            continue
        best = None
        for f in files(pkg):
            if only and f.name != only:
                continue
            font = TTFont(f)
            n = len(want[name] & set(map(chr, font.getBestCmap())))
            if best is None or n > best[0]:
                best = (n, font)
        font = best[1]
        lost = want[name] - set(map(chr, font.getBestCmap()))
        opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['kern']; opt.hinting = False
        s = subset.Subsetter(opt); s.populate(unicodes=[ord(c) for c in want[name]]); s.subset(font)
        buf = io.BytesIO(); font.flavor = 'woff2'; font.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        src = face_re(name).sub(lambda m: m.group(1) + b64 + m.group(3), src)
        print(name, len(want[name]), 'chars,', len(b64) // 1024, 'KB; not in the font:', ''.join(sorted(lost)) or 'none')
    if '--check' not in sys.argv:
        PAGE.write_text(src, 'utf-8')


main()
