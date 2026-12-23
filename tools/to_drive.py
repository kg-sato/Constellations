"""Moves old review videos and pictures out of the Roblox folder into Google Drive, to free this PC.

The owner, 2026-12-22: "once in while, can you remove the videos / unused things from our roblox folder and upload it into
the google drive instead?" Run it at the end of a big session, when the list is worth it:
    python tools/to_drive.py          what would move
    python tools/to_drive.py copy     copies it to Google Drive (Drive for desktop uploads it by itself)
    python tools/to_drive.py clean    deletes the local copy of every file that is in the cloud with the same content
    python tools/to_drive.py back X   brings back everything whose path starts with X (a path as in the list)
Moves: videos nobody touched for 3 days, in the games' qa folders and the vault's reference videos, and pictures nobody touched
for 7 in qa (the vault's notes show theirs). Never a file that git keeps, never the review board (qa/canvas), never data or logs
(json, txt, md, log): tools read those. The list of what went where: tools/to_drive.csv (path, bytes, md5, Drive file id, date).
"""
import csv, hashlib, os, shutil, subprocess, sys, time

ROOT = r'C:\Users\kgsat\Documents\Roblox'
DRIVE = r'H:\My Drive\Roblox archive'  # kg.sato.main, the owner's main account
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'to_drive.csv')
VIDEO, PICTURE = {'.mp4', '.mov', '.mkv', '.webm', '.avi', '.gif'}, {'.png', '.jpg', '.jpeg', '.webp', '.bmp'}
PLACES = {r'Games\Constellation\qa': {**{e: 3 for e in VIDEO}, **{e: 7 for e in PICTURE}}, r'Roblox Dev\Research\Reference Videos': {e: 3 for e in VIDEO}}
KEEP = [r'Games\Constellation\qa\canvas']


def tracked(place):
    out = subprocess.run(['git', '-C', os.path.join(ROOT, place), 'ls-files', '-z'], capture_output=True, check=True).stdout
    return {os.path.normcase(os.path.join(ROOT, place, p)) for p in out.decode('utf-8').split('\0') if p}


def old_files():
    now = time.time()
    for place, days_of in PLACES.items():
        kept = tracked(place)
        for folder, _, names in os.walk(os.path.join(ROOT, place)):
            if any(folder.startswith(os.path.join(ROOT, k)) for k in KEEP):
                continue
            for name in names:
                path = os.path.join(folder, name)
                days = days_of.get(os.path.splitext(name)[1].lower())
                if days and os.path.normcase(path) not in kept and now - os.path.getmtime(path) > days * 86400:
                    yield os.path.relpath(path, ROOT)


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def cloud(path, what):
    """What Google's side says of a file on the Drive disk: its 'id' or its 'md5'; '' while it waits for its upload."""
    try:
        with open(f'{path}:user.drive.{what}', encoding='utf-8') as f:
            got = f.read().strip()
    except OSError:
        return ''
    return '' if got.startswith('local') else got


def log():
    if not os.path.exists(LOG):
        return {}
    with open(LOG, newline='', encoding='utf-8') as f:
        return {r['path']: r for r in csv.DictReader(f)}


def save(rows):
    with open(LOG + '.new', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, ['path', 'bytes', 'md5', 'id', 'date'])
        w.writeheader()
        w.writerows(rows[k] for k in sorted(rows))
    os.replace(LOG + '.new', LOG)


def show():
    size = {}
    for p in old_files():
        k = os.sep.join(p.split(os.sep)[:4]) if p.count(os.sep) > 3 else os.path.dirname(p)
        n, b = size.get(k, (0, 0))
        size[k] = n + 1, b + os.path.getsize(os.path.join(ROOT, p))
    for k, (n, b) in sorted(size.items(), key=lambda x: -x[1][1]):
        print(f'{b / 2**20:8.0f} MB {n:5}  {k}')
    print(f'{sum(b for _, b in size.values()) / 2**30:8.2f} GB {sum(n for n, _ in size.values()):5}  in all')


def copy():
    if not os.path.isdir(os.path.dirname(DRIVE)):
        sys.exit('Google Drive for desktop is not running: H:\\ is missing')
    rows, n = log(), 0
    for p in list(old_files()):
        src, dst = os.path.join(ROOT, p), os.path.join(DRIVE, p)
        if not (os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src)):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
        rows[p] = dict(path=p, bytes=os.path.getsize(src), md5=md5(src), id='', date=time.strftime('%Y-%m-%d'))
        n += 1
        if n % 50 == 0:
            save(rows)
            print(n, p, flush=True)
    save(rows)
    print('copied', n, 'files; Drive uploads them now, then run: python tools/to_drive.py clean')


def clean():
    rows, gone, freed, wait, bad = log(), 0, 0, 0, []
    for p, r in rows.items():
        src, dst = os.path.join(ROOT, p), os.path.join(DRIVE, p)
        if not os.path.exists(src):
            continue
        r['id'], there = cloud(dst, 'id'), cloud(dst, 'md5')
        if not r['id'] or not there:
            wait += 1
        elif not md5(src) == r['md5'] == there:
            bad.append(p)
        else:
            freed += os.path.getsize(src)
            os.remove(src)
            gone += 1
    save(rows)
    print(f'deleted here {gone} files, {freed / 2**30:.2f} GB; still uploading {wait}; content differs, kept {len(bad)}', *bad[:10], sep='\n  ')


def back(start):
    for p in log():
        src, dst = os.path.join(ROOT, p), os.path.join(DRIVE, p)
        if p.replace('\\', '/').startswith(start.replace('\\', '/')) and not os.path.exists(src):
            os.makedirs(os.path.dirname(src), exist_ok=True)
            shutil.copyfile(dst, src)
            print('back', p)


if __name__ == '__main__':
    do = sys.argv[1] if len(sys.argv) > 1 else 'show'
    {'show': show, 'copy': copy, 'clean': clean, 'back': lambda: back(sys.argv[2])}[do]()
