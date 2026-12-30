#!/usr/bin/env python3
"""
dashcam.py — 行車紀錄器檢舉素材工具（給 .claude/skills/dashcam-report 用，也可以單獨執行）

    python dashcam.py scan  <影片資料夾>                       列出所有影片、拍攝時間、剩幾天可檢舉
    python dashcam.py find  <資料夾> 14:32 [--date 2026-12-30]  哪一支影片拍到這個時刻、在第幾秒
    python dashcam.py sheet <資料夾> [影片] [--from 0 --to 60 --every 1]   縮圖總表（給 Claude 看片）
    python dashcam.py look  <資料夾> <影片> --at 41.5 [--box .4,.5,.2,.2] [--n 9 --step .1]  看單格／放大車牌
    python dashcam.py build <資料夾>                           依 cases.json 剪片、截圖、寫檢舉內容、產生總覽.html

原則：影片只切段，不加字、不裁畫面、不變速。預設直接複製原始影像流（不重新壓縮）；
只有超過該縣市上傳上限時才重新壓縮，解析度不變。原始檔從不更動。所有處理都在本機。

相依：Python 3.9+、pip install pillow imageio-ffmpeg（已有 ffmpeg 就只要 pillow）；GPS 需另裝 exiftool（可省略）。
"""
import argparse, hashlib, html, json, os, re, shutil, subprocess, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = json.loads((HERE / 'rules.json').read_text(encoding='utf-8'))
TW = timezone(timedelta(hours=8))
VIDEO_EXT = {'.mp4', '.mov', '.avi', '.ts', '.mkv', '.m4v', '.m2ts'}
OUT_NAME = '檢舉輸出'
GAP = 2.0          # 兩支循環錄影之間可接受的時間差（檔名只精確到秒）


def die(msg):
    sys.exit('錯誤：' + msg)


def ffmpeg_bin():
    exe = shutil.which('ffmpeg')
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        die('找不到 ffmpeg，請執行：pip install pillow imageio-ffmpeg')


def ff(*args, check=True):
    r = subprocess.run([ffmpeg_bin(), '-hide_banner', '-nostdin', '-y', *map(str, args)],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    err = r.stderr.decode('utf-8', 'replace')
    if check and r.returncode:
        raise RuntimeError('ffmpeg 失敗：' + '\n'.join(err.strip().splitlines()[-4:]))
    return r.stdout, err


def secs(v):
    """'75'、'1:15'、'0:01:15.5' 或數字 → 秒"""
    if isinstance(v, (int, float)):
        return float(v)
    t = 0.0
    for part in str(v).split(':'):
        t = t * 60 + float(part)
    return t


def mmss(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


# ------------------------------------------------------------------ 影片資訊
def probe(path):
    _, err = ff('-i', path, check=False)
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', err)
    v = re.search(r'Stream #.*?Video: (\w+).*?, (\d{3,5})x(\d{3,5})', err)
    if not d or not v:
        return None
    line = err[v.start():].splitlines()[0]
    fps = re.search(r'([\d.]+) fps', line)
    ct = re.search(r'creation_time\s*:\s*(\S+)', err)
    a = re.search(r'Stream #.*?Audio: (\w+)', err)
    return {'dur': int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), 'codec': v[1],
            'w': int(v[2]), 'h': int(v[3]), 'fps': float(fps[1]) if fps else None,
            'audio': a[1] if a else None, 'creation': ct[1] if ct else None}


NAME_PATS = [
    r'(?<!\d)(20\d\d)[-_.]?(\d\d)[-_.]?(\d\d)[-_. T]*(\d\d)[-_.:]?(\d\d)[-_.:]?(\d\d)(?!\d)',
    r'(?<!\d)(\d\d)(\d\d)(\d\d)[-_](\d\d)(\d\d)(\d\d)(?!\d)',
]


def start_time(path, info):
    """影片開始時刻與來源。檔名 > creation_time > 修改時間（視為錄完的時刻）"""
    for pat in NAME_PATS:
        m = re.search(pat, path.stem)
        if m:
            g = [int(x) for x in m.groups()]
            if g[0] < 100:
                g[0] += 2000
            try:
                return datetime(*g), '檔名'
            except ValueError:
                pass
    if info.get('creation'):
        try:
            t = datetime.strptime(info['creation'][:19], '%Y-%m-%dT%H:%M:%S')
            if t.year > 2015:
                return t, '影片標頭（可能差 8 小時）'
        except ValueError:
            pass
    return (datetime.fromtimestamp(path.stat().st_mtime) - timedelta(seconds=info['dur'])).replace(microsecond=0), '檔案修改時間（不可靠）'


def channel(path):
    m = re.search(r'\d_?([FRIAB])$', path.stem, re.I)
    return m[1].upper() if m else ''


def is_event(path, root):
    parts = path.relative_to(root).parts
    return any(re.search(r'event|emerg|emr|lock|^ro$|sos|urgent', p, re.I) for p in parts[:-1]) \
        or bool(re.match(r'(ev|emr|sos|lock)', path.name, re.I))


def deadline(d):
    """行為終了日當天算第 1 日，第 7 日為最後一天"""
    return d + timedelta(days=6)


def today():
    return datetime.now(TW).date()


def days_left(d):
    return (deadline(d) - today()).days


class Lib:
    """一個影片資料夾＋它的輸出資料夾"""

    def __init__(self, root, out=None):
        self.root = Path(root).expanduser().resolve()
        self.only = None
        if self.root.is_file():                     # 直接給一支影片：只處理它
            self.only, self.root = self.root, self.root.parent
        if not self.root.is_dir():
            die(f'找不到：{self.root}')
        self.out = Path(out).expanduser().resolve() if out else self.root / OUT_NAME
        self.work = self.out / '_工作檔'
        self.index = self.work / 'index.json'

    def scan(self, shift):
        self.work.mkdir(parents=True, exist_ok=True)
        rows, bad = [], []
        for p in [self.only] if self.only else sorted(self.root.rglob('*')):
            if p.suffix.lower() not in VIDEO_EXT or not p.is_file() or p.name.startswith('.'):
                continue
            if self.out in p.parents or OUT_NAME in p.parts:
                continue
            info = probe(p)
            if not info:
                bad.append(str(p.relative_to(self.root)))
                continue
            t, src = start_time(p, info)
            t += timedelta(seconds=shift)
            rows.append({'file': p.relative_to(self.root).as_posix(), 'start': t.isoformat(), 'time_from': src,
                         'ch': channel(p), 'event': is_event(p, self.root), **info})
        rows.sort(key=lambda r: (r['start'], r['file']))
        self.index.write_text(json.dumps({'shift': shift, 'files': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
        return rows, bad

    def rows(self):
        if not self.index.exists():
            die('請先執行 scan')
        return json.loads(self.index.read_text(encoding='utf-8'))['files']

    def get(self, name):
        name = str(name).replace('\\', '/')
        rows = self.rows()
        hit = [r for r in rows if r['file'] == name] or [r for r in rows if r['file'].split('/')[-1] == name.split('/')[-1]]
        if len(hit) != 1:
            die(f'找不到影片「{name}」' if not hit else f'「{name}」有 {len(hit)} 支同名，請寫出子資料夾')
        return hit[0]

    def path(self, row):
        return self.root / row['file']

    def next_of(self, row):
        """接續 row 的下一支循環錄影（同資料夾、同鏡頭、時間相接）"""
        end = datetime.fromisoformat(row['start']) + timedelta(seconds=row['dur'])
        folder = row['file'].rpartition('/')[0]
        best = None
        for r in self.rows():
            if r['file'] == row['file'] or r['ch'] != row['ch'] or r['file'].rpartition('/')[0] != folder:
                continue
            gap = (datetime.fromisoformat(r['start']) - end).total_seconds()
            if abs(gap) <= GAP and (best is None or abs(gap) < best[0]):
                best = (abs(gap), r)
        return best[1] if best else None


# ------------------------------------------------------------------ 看片
def grab(path, t, dur, vf, size):
    """回傳 Pillow 影像清單"""
    from PIL import Image
    w, h = size
    raw, _ = ff('-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', path, '-t', f'{dur:.3f}', '-an', '-sn',
                '-vf', vf, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-')
    n = w * h * 3
    return [Image.frombytes('RGB', (w, h), raw[i:i + n]) for i in range(0, len(raw) - n + 1, n)]


def tile(images, labels, cols, dest):
    """縮圖總表：標籤寫在縮圖上方的空白列，不蓋住畫面"""
    from PIL import Image, ImageDraw, ImageFont
    w, h = images[0].size
    bar = 22
    rows = -(-len(images) // cols)
    sheet = Image.new('RGB', (cols * w, rows * (h + bar)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=16)
    for i, (im, lab) in enumerate(zip(images, labels)):
        x, y = (i % cols) * w, (i // cols) * (h + bar)
        d.text((x + 5, y + 2), lab, fill=(255, 220, 90), font=font)
        sheet.paste(im, (x, y + bar))
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, quality=88)
    return dest


def even(x):
    return max(2, int(round(x / 2)) * 2)


def tag(row):
    return re.sub(r'[^\w.-]', '_', row['file'].rsplit('.', 1)[0])


def cmd_scan(a):
    lib = Lib(a.folder, a.out)
    rows, bad = lib.scan(a.shift)
    if not rows:
        die('資料夾裡沒有讀得到的影片')
    print(f'{len(rows)} 支影片，共 {sum(r["dur"] for r in rows) / 60:.0f} 分鐘（今天 {today()}）')
    for r in rows:
        t = datetime.fromisoformat(r['start'])
        left = days_left(t.date())
        state = f'剩 {left} 天' if left > 0 else '今天最後一天' if left == 0 else '已逾期'
        print(f"{t:%m/%d %H:%M:%S}  {mmss(r['dur']):>7}  {state:<7} {'★事件 ' if r['event'] else ''}{r['file']}"
              f"  {r['w']}x{r['h']} {r['codec']}" + ('' if r['time_from'] == '檔名' else f"  時間來源：{r['time_from']}"))
    for b in bad:
        print('讀不到（可能損毀）：' + b)
    print('索引：' + str(lib.index))


def cmd_find(a):
    lib = Lib(a.folder, a.out)
    parts = [int(x) for x in a.time.split(':')] + [0]
    rows, hits = lib.rows(), 0
    for r in rows:
        s = datetime.fromisoformat(r['start'])
        e = s + timedelta(seconds=r['dur'])
        for day in {s.date(), e.date()}:
            if a.date and day != date.fromisoformat(a.date):
                continue
            t = datetime(day.year, day.month, day.day, *parts[:3])
            if s <= t < e:
                hits += 1
                print(f"{t:%m/%d %H:%M:%S} → {r['file']}  第 {(t - s).total_seconds():.0f} 秒（{mmss((t - s).total_seconds())}）")
    if not hits:
        print('沒有影片拍到這個時刻')


def cmd_sheet(a):
    lib = Lib(a.folder, a.out)
    if a.file:
        return sheets(lib, lib.get(a.file), a)
    # 沒指定影片：全部看。後鏡頭略過；逾期的略過（全部都逾期就照看）
    rows = [r for r in lib.rows() if r['ch'] not in ('R', 'B', 'I')] or lib.rows()
    live = [r for r in rows if days_left(datetime.fromisoformat(r['start']).date()) >= 0] or rows
    for r in sorted(live, key=lambda r: not r['event']):
        print(f"\n{r['file']}  {mmss(r['dur'])}")
        sheets(lib, r, a)
    if len(live) < len(rows):
        print(f'\n略過 {len(rows) - len(live)} 支已超過 7 日的影片')


def sheets(lib, r, a):
    t0, t1 = secs(a.start), min(secs(a.end), r['dur']) if a.end is not None else r['dur']
    if t1 <= t0:
        die('--to 要大於 --from，且在影片長度內')
    w = a.width
    h = even(w * r['h'] / r['w'])
    base = datetime.fromisoformat(r['start'])
    per = a.cols * a.rows
    while t0 < t1:                                  # 一張一張做，長影片才不會吃光記憶體
        ims = grab(lib.path(r), t0, min(per * a.every, t1 - t0), f"select='gte(t,selected_n*{a.every})',scale={w}:{h}", (w, h))[:per]
        if not ims:
            break
        ts = [t0 + i * a.every for i in range(len(ims))]
        labels = [f'{t:.1f}s   {base + timedelta(seconds=int(t)):%H:%M:%S}' for t in ts]
        print(tile(ims, labels, a.cols, lib.work / 'sheets' / f'{tag(r)}_{t0:06.1f}.jpg'), f'（{ts[0]:.1f}–{ts[-1]:.1f} 秒）')
        t0 += per * a.every


def cmd_look(a):
    lib = Lib(a.folder, a.out)
    r = lib.get(a.file)
    at = secs(a.at)
    x, y, w, h = [float(v) for v in a.box.split(',')] if a.box else (0, 0, 1, 1)
    if not (0 <= x < 1 and 0 <= y < 1 and 0 < w and 0 < h and x + w <= 1.001 and y + h <= 1.001):
        die('--box 是 x,y,寬,高，都用 0–1 的畫面比例')
    cw, ch = even(w * r['w']), even(h * r['h'])
    target = a.width or (1920 if a.n == 1 else 640)
    ow = even(target)
    oh = even(target * ch / cw)
    vf = f"crop={cw}:{ch}:{int(x * r['w'])}:{int(y * r['h'])},scale={ow}:{oh}:flags=lanczos"
    ims, labels = [], []
    for i in range(a.n):
        t = at + (i - (a.n - 1) / 2) * a.step
        if 0 <= t < r['dur']:
            got = grab(lib.path(r), t, 1, vf + ",select='eq(n,0)'", (ow, oh))
            if got:
                ims.append(got[0])
                labels.append(f'{t:.2f}s')
    if not ims:
        die('那個時間點沒有畫面')
    cols = min(3, len(ims))
    suffix = '_box' if a.box else ''
    print(tile(ims, labels, cols, lib.work / 'looks' / f'{tag(r)}_{at:07.2f}{suffix}.jpg'))


# ------------------------------------------------------------------ GPS（有 exiftool 才做）
def gps_at(path, t, dur):
    exe = shutil.which('exiftool')
    if not exe:
        return None
    r = subprocess.run([exe, '-ee', '-n', '-j', '-G3', '-api', 'largefilesupport=1', '-GPSLatitude', '-GPSLongitude',
                        '-SampleTime', str(path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        tags = json.loads(r.stdout.decode('utf-8', 'replace'))[0]
    except (ValueError, IndexError):
        return None
    docs = {}
    for k, v in tags.items():
        m = re.match(r'Doc(\d+)(?:-\d+)?:(GPSLatitude|GPSLongitude|SampleTime)$', k)
        if m and isinstance(v, (int, float)):
            docs.setdefault(int(m[1]), {})[m[2]] = v
    pts = [docs[k] for k in sorted(docs) if docs[k].get('GPSLatitude') and docs[k].get('GPSLongitude')]
    if not pts:
        return None
    if all('SampleTime' in p for p in pts):
        p = min(pts, key=lambda p: abs(p['SampleTime'] - t))
    else:
        p = pts[min(len(pts) - 1, int(t / dur * len(pts)))]
    return round(p['GPSLatitude'], 6), round(p['GPSLongitude'], 6)


# ------------------------------------------------------------------ 剪片
def segments(lib, row, t0, t1):
    """[(row, 起, 迄)]；跨到下一支循環錄影時自動接續"""
    segs = [(row, t0, min(t1, row['dur']))]
    rest = t1 - row['dur']
    while rest > 0.05:
        nxt = lib.next_of(segs[-1][0])
        if not nxt:
            raise ValueError(f"片段超出「{segs[-1][0]['file']}」結尾 {rest:.1f} 秒，而且找不到時間相接的下一支影片")
        segs.append((nxt, 0.0, min(rest, nxt['dur'])))
        rest -= nxt['dur']
    return segs


def cut(lib, segs, dest, audio, limit_mb, h264=False):
    """切段。回傳說明文字；超過 limit_mb（或指定 h264）才重新壓縮"""
    maps = ['-map', '0:v:0'] + (['-map', '0:a:0?'] if audio else [])
    acodec = [] if not audio else ['-c:a', 'copy' if segs[0][0]['audio'] in ('aac', 'mp3', None) else 'aac']
    tmp = lib.work / 'cut'
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    dur = sum(b - a for _, a, b in segs)
    if len(segs) == 1:
        r, a, b = segs[0]
        src = ['-ss', f'{a:.3f}', '-i', lib.path(r), '-t', f'{b - a:.3f}']
    else:
        lines = []
        for i, (r, a, b) in enumerate(segs):
            p = tmp / f'{i}.mkv'
            ff('-v', 'error', '-ss', f'{a:.3f}', '-i', lib.path(r), '-t', f'{b - a:.3f}', *maps, '-c:v', 'copy', *acodec, p)
            lines.append(f"file '{p.name}'")
        (tmp / 'list.txt').write_text('\n'.join(lines), encoding='utf-8')
        src = ['-f', 'concat', '-safe', '0', '-i', tmp / 'list.txt']
    limit = limit_mb * 1e6
    ff('-v', 'error', *src, *maps, '-c:v', 'copy', *acodec, '-movflags', '+faststart', dest)
    how = '原始影像流直接切段，未重新壓縮'
    over = dest.stat().st_size > limit
    if over or h264:
        kbps = min(limit * 8 / 1000 / dur * 0.95 - (128 if audio else 0), 25000)
        for _ in range(3):
            if kbps < 300:
                raise ValueError(f'片段 {dur:.0f} 秒太長，壓不進 {limit_mb:.0f} MB，請縮短')
            base = [*src, *maps, '-c:v', 'libx264', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-b:v', f'{kbps:.0f}k',
                    '-passlogfile', tmp / 'pass']
            ff('-v', 'error', *base, '-an', '-pass', '1', '-f', 'null', os.devnull)
            ff('-v', 'error', *base, *(['-c:a', 'aac', '-b:a', '128k'] if audio else []), '-pass', '2', '-movflags', '+faststart', dest)
            if dest.stat().st_size <= limit:
                break
            kbps *= limit / dest.stat().st_size * 0.95
        else:
            raise ValueError(f'壓不進 {limit_mb:.0f} MB，請縮短片段')
        how = f"{'為符合上傳上限' if over else '為了相容性轉成 H.264，'}重新壓縮（解析度不變，約 {kbps / 1000:.1f} Mbps）"
    if len(segs) > 1:
        how += '；由 ' + '、'.join(r['file'] for r, _, _ in segs) + ' 前後接續'
    shutil.rmtree(tmp, ignore_errors=True)
    # 整支解碼一次，確認檔案完整
    info = probe(dest)
    _, err = ff('-v', 'error', '-i', dest, '-f', 'null', '-', check=False)
    if not info or info['dur'] < dur - 1 or err.strip():
        raise ValueError('剪出來的影片檢查沒通過：' + (err.strip().splitlines() or ['長度不足'])[0])
    return how


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------ 案件
PLATE = re.compile(r'^(?=.*\d)[A-Z0-9]{2,4}-[A-Z0-9]{2,4}$')


def review(c, when, rule, segs_ok):
    """回傳 (擋下送件的問題, 提醒)"""
    stop, warn = [], []
    plate = c.get('plate') or ''
    if not PLATE.match(plate):
        stop.append('車牌不完整或格式不對' if plate else '沒有車牌')
    elif not c.get('plate_sure'):
        stop.append('車牌還沒確定（plate_sure）')
    if not c.get('place'):
        stop.append('沒有違規地點')
    if c.get('city') not in RULES['sites']:
        stop.append('沒有填縣市（國道請填「國道」）')
    if not c.get('fact'):
        stop.append('沒有違規事實')
    left = days_left(when.date())
    if left < 0:
        stop.append(f'已超過 7 日期限（最後一天是 {deadline(when.date())}）')
    elif left <= 1:
        warn.append('期限快到了，今天就送')
    if when.date() > today():
        stop.append('違規日期在未來，請檢查紀錄器時鐘')
    if not rule:
        stop.append('違規項目不在 rules.json，請先查第 7-1 條')
    elif rule['report'] == 'no':
        stop.append(f"「{rule['key']}」不開放民眾檢舉")
    elif rule['report'] == 'check':
        warn.append(f"「{rule['key']}」能不能檢舉要先查現行第 7-1 條")
    if segs_ok:
        a, t, b = secs(c['from']), secs(c['at']), secs(c['to'])
        if t - a < 4:
            warn.append('違規前不到 4 秒，警方常以過程不完整退件')
        if b - t < 3:
            warn.append('違規後不到 3 秒')
        if b - a > 60:
            warn.append(f'片段長 {b - a:.0f} 秒，建議 30 秒內')
    return stop, warn


def build_case(lib, c, seen):
    row = lib.get(c['file'])
    t0, at, t1 = secs(c['from']), secs(c['at']), secs(c['to'])
    if not 0 <= t0 <= at <= t1 or at >= row['dur']:
        raise ValueError(f"時間順序要是 from ≤ at ≤ to，且 at 在 {row['file']} 內")
    when = datetime.fromisoformat(row['start']) + timedelta(seconds=int(at))
    rule = next((r for r in RULES['rules'] if r['key'] == c.get('rule')), None)
    stop, warn = review(c, when, rule, True)
    if row['time_from'] != '檔名':
        warn.append(f"時間取自{row['time_from']}，請和畫面上的時間核對")
    if c.get('plate'):
        for w0, id0 in seen.get((c['plate'], c.get('rule')), []):
            if abs((when - w0).total_seconds()) <= 360:
                warn.append(f'和案件 {id0} 同車同項目、相隔 6 分鐘內，若沒過路口只會舉發一次')
        seen.setdefault((c['plate'], c.get('rule')), []).append((when, c['id']))

    site = RULES['sites'].get(c.get('city'), {})
    d = RULES['default_limit']
    total = site.get('total_mb', d['total_mb'])
    name = re.sub(r'[\\/:*?"<>|\s]+', '_', f"{c['id']}_{when:%m%d-%H%M}_{c.get('plate') or '車牌未定'}_{c.get('rule') or ''}").strip('_')
    segs = segments(lib, row, t0, t1)
    folder = lib.out / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'case.json').write_text('{}', encoding='utf-8')     # 先標記是工具產生的，中途失敗下次會清掉

    # 截圖：原始解析度整格，不裁不加字
    shots = []
    for i, t in enumerate(c.get('stills') or [at], 1):
        p = folder / f'截圖{i}.jpg'
        ff('-v', 'error', '-ss', f'{secs(t):.3f}', '-i', lib.path(row), '-frames:v', '1', '-q:v', '2', p)
        if not p.exists():
            raise ValueError(f'第 {t} 秒沒有畫面可以截圖')
        shots.append(p)
    used = sum(p.stat().st_size for p in shots) / 1e6
    limit = min(site.get('file_mb', site.get('total_mb', d['file_mb'])), total - used) * 0.98
    clip = folder / f'{name}.mp4'
    how = cut(lib, segs, clip, bool(c.get('keep_audio')), limit, bool(c.get('h264')))
    if '重新壓縮（' in how and float(re.search(r'約 ([\d.]+)', how)[1]) < 4 and row['h'] >= 1080:
        warn.append('壓縮後畫質偏低，縮短片段會更清楚')
    if row['codec'] == 'hevc' and '未重新壓縮' in how:
        warn.append('影片是 HEVC（H.265），部分網站或瀏覽器可能播不出來；可在案件加 "h264": true 轉檔')

    city, place = c.get('city') or '', c.get('place') or ''
    if city != '國道' and not place.startswith(city):
        place = city + place
    gps = gps_at(lib.path(row), at, row['dur'])
    fields = {
        '違規日期': f'{when:%Y-%m-%d}', '違規時間': f'{when:%H:%M:%S}',
        '違規地點': place, '車牌號碼': c.get('plate') or '',
        '車種顏色': c.get('vehicle') or '', '違規項目': c.get('rule') or '', '違規事實': c.get('fact') or '',
    }
    text = '\n'.join(f'{k}：{v}' for k, v in fields.items()) + '\n'
    text += f"\n—— 以下自己參考，不用貼 ——\n參考法條：{rule['art'] if rule else '未知'}（以官網表單選項為準）\n"
    text += f'最後送件日：{deadline(when.date())}\n影片處理：{how}' + ('' if c.get('keep_audio') else '；已移除聲音（保護車內對話）') + '\n'
    if gps:
        text += f'GPS：https://www.google.com/maps?q={gps[0]},{gps[1]}\n'
    text += ''.join(f'問題：{s}\n' for s in stop) + ''.join(f'提醒：{s}\n' for s in warn)
    (folder / '檢舉內容.txt').write_text(text, encoding='utf-8')
    res = {'id': c['id'], 'folder': name, 'fields': fields, 'city': c.get('city'), 'deadline': str(deadline(when.date())),
           'stop': stop, 'warn': warn, 'confirmed': bool(c.get('confirmed')), 'how': how, 'gps': gps, 'site': site,
           'clip': clip.name, 'clip_mb': round(clip.stat().st_size / 1e6, 1), 'shots': [p.name for p in shots],
           'sources': [{'file': r['file'], 'from': round(a, 2), 'to': round(b, 2), 'sha256': sha(lib.path(r))} for r, a, b in segs],
           'clip_sha256': sha(clip)}
    (folder / 'case.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    return res


def cmd_build(a):
    lib = Lib(a.folder, a.out)
    src = lib.out / 'cases.json'
    if not src.exists():
        die(f'找不到 {src}')
    try:
        cases = json.loads(src.read_text(encoding='utf-8'))['cases']
    except (ValueError, KeyError) as e:
        die(f'cases.json 格式不對：{e}')
    ids = [c.get('id') for c in cases]
    if not all(ids) or len(set(ids)) != len(ids):
        die('每個案件都要有不重複的 id')
    # 上一次產生的案件資料夾（裡面有 case.json 的）先清掉，避免改車牌後留下舊的
    for old in lib.out.glob('*/case.json'):
        shutil.rmtree(old.parent)
    done, failed, seen = [], [], {}
    for c in cases:
        try:
            r = build_case(lib, c, seen)
        except (ValueError, KeyError, RuntimeError, SystemExit) as e:
            msg = f'缺少欄位 {e}' if isinstance(e, KeyError) else str(e)
            failed.append((c['id'], msg))
            print(f"✗ {c['id']}：{msg}")
            continue
        done.append(r)
        state = '先不能送' if r['stop'] else '已核對，可送件' if r['confirmed'] else '等你核對'
        print(f"{'✗' if r['stop'] else '✓'} {r['folder']}  {r['clip_mb']} MB  {state}")
        for s in r['stop']:
            print('    問題：' + s)
        for s in r['warn']:
            print('    提醒：' + s)
    page = lib.out / '總覽.html'
    page.write_text(overview(done, failed), encoding='utf-8')
    print('總覽：' + str(page))
    if failed:
        sys.exit(1)


def overview(done, failed):
    from urllib.parse import quote
    e = lambda s: html.escape(str(s), quote=True)
    cards = ''
    for r in sorted(done, key=lambda r: (bool(r['stop']), r['deadline'])):
        d = quote(r['folder'])
        rows = ''.join(f'<div class="f"><dt>{e(k)}</dt><dd>{e(v) or "<em>未填</em>"}</dd>'
                       f'<button type="button" data-copy="{e(v)}" aria-label="複製{e(k)}">複製</button></div>' for k, v in r['fields'].items())
        notes = ''.join(f'<li class="stop">{e(s)}</li>' for s in r['stop']) + ''.join(f'<li>{e(s)}</li>' for s in r['warn'])
        state = ('stop', '有問題，先不要送') if r['stop'] else ('ok', '已核對，可送件') if r['confirmed'] else ('wait', '等你核對')
        links = ''
        if r['site'].get('url'):
            links += f'<a href="{e(r["site"]["url"])}" target="_blank" rel="noopener">開啟{e(r["city"])}檢舉網站</a>'
        if r['gps']:
            links += f'<a href="https://www.google.com/maps?q={r["gps"][0]},{r["gps"][1]}" target="_blank" rel="noopener">在地圖上看位置</a>'
        shots = ''.join(f'<a href="{d}/{quote(s)}" target="_blank"><img src="{d}/{quote(s)}" alt="{e(s)}" loading="lazy"></a>' for s in r['shots'])
        cards += f'''<article data-key="{e(r['clip_sha256'][:16])}"><header><h2>{e(r['id'])}　{e(r['fields']['車牌號碼'] or '車牌未定')}　{e(r['fields']['違規項目'])}</h2>
<p><span class="st {state[0]}">{state[1]}</span> 最後送件日 <b data-due="{r['deadline']}">{r['deadline']}</b></p></header>
<div class="cols"><div><video controls preload="metadata" src="{d}/{quote(r['clip'])}"></video><div class="shots">{shots}</div>
<p class="how">{e(r['how'])}，{r['clip_mb']} MB</p></div>
<div><dl>{rows}</dl>{f'<ul>{notes}</ul>' if notes else ''}<p class="links">{links}</p>
<label><input type="checkbox"> 已送出</label></div></div></article>'''
    bad = ''.join(f'<li class="stop">{e(i)}：{e(m)}</li>' for i, m in failed)
    return PAGE.replace('@@CARDS@@', cards).replace('@@BAD@@', f'<ul>{bad}</ul>' if bad else '').replace('@@N@@', str(len(done)))


PAGE = '''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>檢舉案件總覽</title><style>
:root{color-scheme:light dark;--bg:#f3f4f6;--card:#fff;--ink:#16191d;--mut:#555c66;--line:#d9dde3;--act:#0b57a4;--stop:#a81d1d;--ok:#17663a}
@media(prefers-color-scheme:dark){:root{--bg:#14171b;--card:#1d2127;--ink:#eceff3;--mut:#a9b1bc;--line:#363c45;--act:#8dbdf2;--stop:#ff9a94;--ok:#7fd3a1}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,"Noto Sans TC","Microsoft JhengHei","PingFang TC",sans-serif}
main{max-width:1160px;margin:0 auto;padding:24px 16px 64px}h1{font-size:26px;margin:0}h2{font-size:19px;margin:0}
article{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin-top:18px}article.sent{opacity:.6}
header p{margin:4px 0 12px;color:var(--mut)}.st{font-weight:700;margin-right:10px}.st.stop,li.stop{color:var(--stop)}.st.ok{color:var(--ok)}.st.wait{color:var(--act)}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}@media(max-width:800px){.cols{grid-template-columns:minmax(0,1fr)}}
video{width:100%;border-radius:6px;background:#000;display:block}.shots{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}.shots img{width:150px;border-radius:4px;display:block}
.how{font-size:14px;color:var(--mut)}dl{margin:0}.f{display:grid;grid-template-columns:5em minmax(0,1fr) auto;gap:10px;align-items:start;padding:7px 0;border-bottom:1px solid var(--line)}
dt{color:var(--mut)}dd{margin:0;overflow-wrap:anywhere}button{font:inherit;font-size:14px;min-height:32px;padding:2px 12px;border:1px solid var(--line);border-radius:6px;background:none;color:var(--act);cursor:pointer}
ul{padding-left:1.2em}a{color:var(--act)}.links a{margin-right:16px}label{display:inline-flex;gap:8px;align-items:center;min-height:44px;cursor:pointer}input{width:20px;height:20px}
:focus-visible{outline:2px solid var(--act);outline-offset:2px}
</style></head><body><main><h1>檢舉案件總覽</h1><p id="sum">共 @@N@@ 件</p>
<p>每一件都要自己看過影片，確認車牌、時間、地點和違規事實，再送出。車牌認錯會讓無關的人收到罰單。</p>@@BAD@@@@CARDS@@</main><script>
const K='dashcam-report-sent';let S={};try{S=JSON.parse(localStorage.getItem(K))||{}}catch(e){}
const arts=[...document.querySelectorAll('article')];
function sum(){document.getElementById('sum').textContent='共 '+arts.length+' 件，已送出 '+arts.filter(a=>S[a.dataset.key]).length+' 件'}
arts.forEach(a=>{const c=a.querySelector('input'),k=a.dataset.key;c.checked=!!S[k];a.classList.toggle('sent',c.checked);
c.onchange=()=>{if(c.checked)S[k]=1;else delete S[k];a.classList.toggle('sent',c.checked);try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}sum()}});sum();
const now=new Date(Date.now()+288e5).toISOString().slice(0,10);
document.querySelectorAll('[data-due]').forEach(b=>{const n=Math.round((Date.parse(b.dataset.due)-Date.parse(now))/864e5);
b.textContent+=n<0?'（已逾期）':n===0?'（就是今天）':'（剩 '+n+' 天）'});
document.querySelectorAll('[data-copy]').forEach(b=>b.onclick=async()=>{const t=b.dataset.copy;let ok=true;
try{await navigator.clipboard.writeText(t)}catch(e){const x=document.createElement('textarea');x.value=t;document.body.append(x);x.select();ok=document.execCommand('copy');x.remove()}
b.textContent=ok?'已複製':'複製失敗';setTimeout(()=>b.textContent='複製',1200)});
</script></body></html>'''


def main():
    for s in (sys.stdout, sys.stderr):       # Windows 主控台預設不是 UTF-8
        if hasattr(s, 'reconfigure'):
            s.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    def add(name, fn, *pos):
        p = sub.add_parser(name)
        p.add_argument('folder', help='影片資料夾，或單一影片')
        for x in pos:
            p.add_argument(x)
        p.add_argument('--out', help=f'輸出資料夾（預設：影片資料夾裡的「{OUT_NAME}」）')
        p.set_defaults(fn=fn)
        return p
    p = add('scan', cmd_scan)
    p.add_argument('--shift', type=float, default=0, help='檔名時間和畫面時間差幾秒（畫面 − 檔名）')
    p = add('find', cmd_find, 'time')
    p.add_argument('--date', help='YYYY-MM-DD')
    p = add('sheet', cmd_sheet)
    p.add_argument('file', nargs='?', help='不給就全部前鏡頭影片')
    p.add_argument('--from', dest='start', default=0)
    p.add_argument('--to', dest='end')
    p.add_argument('--every', type=float, default=1.0, help='每幾秒一格（預設 1）')
    p.add_argument('--cols', type=int, default=4)
    p.add_argument('--rows', type=int, default=4)
    p.add_argument('--width', type=int, default=480, help='每格寬度')
    p = add('look', cmd_look, 'file')
    p.add_argument('--at', required=True)
    p.add_argument('--box', help='x,y,寬,高（0–1 的畫面比例）')
    p.add_argument('--n', type=int, default=1, help='連續看幾格')
    p.add_argument('--step', type=float, default=0.1, help='每格相隔秒數')
    p.add_argument('--width', type=int)
    add('build', cmd_build)
    a = ap.parse_args()
    try:
        a.fn(a)
    except (RuntimeError, ValueError) as e:
        die(str(e))


if __name__ == '__main__':
    main()
