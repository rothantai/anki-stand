"""從課綱 PDF 的純文字 (pdftotext -layout) 取出附錄五的表一與表二。
用法: python -I extract_official.py <課綱.txt> <輸出資料夾>"""
import re, sys, pathlib
t = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').replace('\f', '\n')
out = pathlib.Path(sys.argv[2])
a = t.rindex('表一、基本'); b = t.index('表二、其他', a); c = t.index('表三、參考字彙表', b)
def words(s):
    s = s[s.index('\n'):]
    s = re.sub(r'(?m)^\s*\d+\s*$', '', s)
    s = re.sub(r'(?m)^\s*[A-Z]- ?', ', ', s)
    s = re.sub(r'\s+', ' ', s)
    return [w.strip() for w in re.split(r',(?![^(]*\))', s) if w.strip()]
for name, seg in (('official-1200.txt', t[a:b]), ('official-800.txt', t[b:c])):
    w = words(seg)
    (out/name).write_text('\n'.join(w)+'\n', encoding='utf-8')
    print(name, len(w), len(set(w)))
