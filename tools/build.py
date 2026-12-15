"""把 src/words/*.txt 與 src/template.html 合成 index.html，並檢查字表。
用法: python -I tools/build.py [--check]

字表每行: 英文[=其他形式]|詞性|中文（多個意思用；分開）|例句|例句翻譯
例句裡要挖空的字會自動找；需要指定時用 [中括號] 標出。"""
import re, sys, json, pathlib
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
R = pathlib.Path(__file__).resolve().parent.parent


def head(w):
    sp = {'a/an': 'an', 'R.O.C./ROC': 'ROC', 'U.S.A./USA': 'USA'}
    return sp.get(w) or re.sub(r'\s*\(.*\)', '', w)


official = [head(w) for w in (R/'src/official-1200.txt').read_text(encoding='utf-8').splitlines() if w]
POS = {'n', 'v', 'adj', 'adv', 'prep', 'conj', 'pron', 'num', 'interj', 'aux', 'phr', 'det'}
rows, seen, err = [], {}, []
for g in range(1, 13):
    f = R/f'src/words/{g:02d}.txt'
    if not f.exists():
        err.append(f'缺檔 {f.name}')
        continue
    for n, l in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
        p = l.split('|')
        at = f'{f.name}:{n} {p[0]}'
        if len(p) != 5 or not all(p):
            err.append(f'{at} 欄位數 {len(p)}')
            continue
        w, pos, zh, en, tr = p
        w, _, alt = w.partition('=')
        if w in seen:
            err.append(f'{at} 與 {seen[w]} 重複')
        seen[w] = at
        if w not in official:
            err.append(f'{at} 不在官方 1200 字')
        if pos not in POS:
            err.append(f'{at} 詞性 {pos}')
        if len(en.replace('[', '').replace(']', '').split()) > 10:
            err.append(f'{at} 例句超過 10 字')
        if tr == 'x' or '...' in en:
            err.append(f'{at} 例句未完成')
        if not re.search(r'[一-鿿]', zh) or not re.search(r'[一-鿿]', tr):
            err.append(f'{at} 沒有中文')
        if '[' not in en:
            pat = r"(?<![A-Za-z'-])" + re.escape(w) + r"(?![A-Za-z'-])"
            m = list(re.finditer(pat, en)) or list(re.finditer(pat, en, re.I))
            if not m:
                err.append(f'{at} 例句沒有這個字: {en}')
                continue
            m = m[0]
            en = en[:m.start()] + '[' + m[0] + ']' + en[m.end():]
        rows.append([w, alt, pos, zh, en, tr, g])
miss = [w for w in official if w not in seen]
print('字數', len(rows), '/ 官方', len(official), dict(Counter(r[6] for r in rows)))
for e in err:
    print('錯誤', e)
if miss:
    print('缺字', len(miss), ', '.join(miss))
if '--check' in sys.argv:
    sys.exit(bool(err or miss))
if err or miss:
    sys.exit('字表有問題，未產生 index.html')
js = '[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows) + '\n]'
t = (R/'src/template.html').read_text(encoding='utf-8')
assert t.count('/*WORDS*/[]') == 1
pics = [R/'assets/00_主角_單字守望者.webp'] + [next(iter((R/'assets').glob(f'enemy-{g:02d}-*.webp')), R/f'assets/enemy-{g:02d}') for g in range(1, 13)]
for f in pics:
    if not f.is_file():
        sys.exit(f'缺圖 {f.name}')
(R/'index.html').write_text(t.replace('/*WORDS*/[]', js), encoding='utf-8', newline='\n')
print('已產生 index.html')
