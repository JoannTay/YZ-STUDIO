"""把做好的诚信图加进官网 /chengxin.html。

用法：
    py -3 _tools/add-chengxin.py "C:\\Users\\Asus\\Documents\\Yz Studio\\诚信图\\成品\\2026-12-16"
    py -3 _tools/add-chengxin.py <文件夹或图片> --dry      （只看会怎么分类，不改文件）
    py -3 _tools/add-chengxin.py <文件夹> --cat heping      （整批指定分类）

- 分类看文件名：成品图本来就叫「2_王者代充680+180点卷.png」，有「王者」就进王者荣耀，依此类推。
  看不出来的会列出来，不会乱放；用 --cat 指定后再跑一次。
- 新图放在该分类最前面（最新）。
- 已经加过的图（内容一样）会自动跳过。
- 跑完记得在本地看一眼 chengxin.html，再推上线。
"""
import argparse, datetime, re, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'chengxin-data.js'
IMG = ROOT / 'image' / 'chengxin'

# 顺序重要：转系统 / 人脸 要排在游戏名前面（「王者转系统」算转系统，不算王者代充）
RULES = [
    ('zhuan',   ['转系统', '转移系统', '转区', '转移']),
    ('face',    ['人脸']),
    ('apple',   ['苹果卡', '苹果', 'apple', 'itunes']),
    ('daifu',   ['代付人民币', '支付宝', '人民币', 'zfb', '淘宝', '代付各种']),
    ('wangzhe', ['王者', '荣耀']),
    ('heping',  ['和平', '精英', '绿洲']),
    ('huoying', ['火影', '忍者']),
    ('wuwei',   ['无畏', '契约', '瓦罗兰']),
    ('other',   ['金铲铲', '燕云', '世界之外', '网易', 'qq飞车', '飞车', '蛋仔', '三角洲', '暗区', '元梦', '原神', '腾讯代付']),
]
CATS = [c for c, _ in RULES]


def guess(name):
    n = name.lower()
    for cat, words in RULES:
        if any(w.lower() in n for w in words):
            return cat
    return None


def dhash(im):
    g = im.convert('L').resize((17, 16))
    p = list(g.get_flattened_data() if hasattr(g, 'get_flattened_data') else g.getdata())
    return sum(1 << i for i in range(256) if p[(i // 16) * 17 + i % 16] > p[(i // 16) * 17 + i % 16 + 1])


def load():
    txt = DATA.read_text(encoding='utf-8')
    rows = re.findall(r'\["([^"]+)","([^"]+)"\]', txt[txt.index('window.YZ_PROOFS'):])
    return txt, rows


def save(txt, rows):
    head = txt[:txt.index('window.YZ_PROOFS')]
    body = ',\n'.join(f'  ["{i}","{c}"]' for i, c in rows)
    DATA.write_text(f'{head}window.YZ_PROOFS = [\n{body}\n];\n', encoding='utf-8', newline='\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', nargs='+')
    ap.add_argument('--cat', choices=CATS)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    files = []
    for s in a.src:
        p = Path(s)
        if p.is_dir():
            files += sorted(f for f in p.iterdir() if f.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp'))
        elif p.is_file():
            files.append(p)
    if not files:
        sys.exit('没有找到图片')

    txt, rows = load()
    seen = {}
    for i, _ in rows:
        t = IMG / 't' / f'{i}.webp'
        if t.exists():
            seen[dhash(Image.open(t).crop((0, 0, 400, 520)))] = i

    new, unknown, dup = [], [], []
    for f in files:
        cat = a.cat or guess(f.stem)
        if not cat:
            unknown.append(f.name); continue
        im = Image.open(f).convert('RGB')
        small = im.resize((400, round(400 * im.height / im.width)), Image.LANCZOS)
        h = dhash(small.crop((0, 0, 400, 520)))
        hit = next((v for k, v in seen.items() if bin(k ^ h).count('1') <= 10), None)
        if hit:
            dup.append(f'{f.name}（跟 {hit} 一样）'); continue
        d = re.sub(r'[^0-9]', '', f.parent.name)
        d = d if len(d) == 8 else datetime.date.today().strftime('%Y%m%d')
        taken = {r[0] for r in rows} | {x[0] for x in new}
        k = 1
        while f'n{d}-{k}' in taken:
            k += 1
        iid = f'n{d}-{k}'
        new.append((iid, cat, f, im, small))
        seen[h] = iid

    for iid, cat, f, *_ in new:
        print(f'  + {f.name}  →  {cat}  ({iid})')
    for d in dup:
        print(f'  = 跳过重复：{d}')
    for u in unknown:
        print(f'  ? 看不出分类：{u}   → 用 --cat 指定，例如 --cat other')
    if a.dry or not new:
        print('（没有改任何文件）' if a.dry else '没有新图要加')
        return

    (IMG / 't').mkdir(parents=True, exist_ok=True)
    (IMG / 'f').mkdir(parents=True, exist_ok=True)
    for iid, cat, f, im, small in new:
        small.save(IMG / 't' / f'{iid}.webp', 'WEBP', quality=72, method=6)
        im.resize((900, round(900 * im.height / im.width)), Image.LANCZOS).save(IMG / 'f' / f'{iid}.webp', 'WEBP', quality=74, method=6)
    # 新图排在同分类最前面：直接放清单最上面，页面按分类分组时自然在最前
    rows = [(iid, cat) for iid, cat, *_ in new] + rows
    save(txt, rows)
    print(f'加好了 {len(new)} 张。先在本地看 chengxin.html，没问题再推上线。')


if __name__ == '__main__':
    main()
