#!/usr/bin/env python3
"""去掉百科里的 emoji（站长 2026-12-13：「不要有 emoji 表情」）。

用法：python3 tools/strip_emoji.py            # 改写全部 *.html（幂等，跑几次都一样）
      python3 tools/strip_emoji.py --check    # 只检查，有 emoji 就列出来并返回 1

规则：
  - 正文里的 ★（星级）/ ✦（星尘）/ 👑（珍品）/ ❤（颗心）换成材质包像素小图（<i class="g g-star"> 等）；
    写在 <title>、meta、alt、title 这类属性里的换成文字（星 / 星尘 / 珍品 / 颗心）。
  - 名字前面的装饰 emoji（「🌸 樱花瓣拖尾」）直接去掉。
  - 单独出现、代表游戏里某个按钮的 emoji（「点 🎁」「下一页 ▶」）换成文字。
  - id 里的 emoji 去掉，同时改所有页面里指向它的 #锚点。
"""
import glob
import os
import re
import sys

import regex  # pip install regex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EMOJI = r'[\p{Extended_Pictographic}\u2600-\u27BF\u2B00-\u2BFF\U0001F000-\U0001FAFF\U0001F1E6-\U0001F1FF]'
JOIN = r'[\uFE0F\uFE0E\u20E3\u200D]'
SEQ = regex.compile(EMOJI + r'(?:' + JOIN + r'|' + EMOJI + r'|[\U0001F3FB-\U0001F3FF])*' + JOIN + r'?')
ANY = regex.compile(EMOJI + '|' + r'[\uFE0F\u20E3]')
KEEP = set('©®™')

# 正文里换成像素小图
GLYPH_HTML = {
    '★': '<i class="g g-star" title="星"></i>',
    '⭐': '<i class="g g-star" title="星"></i>',
    '✦': '<i class="g g-dust" title="星尘"></i>',
    '👑': '<i class="g g-crown" title="珍品"></i>',
    '❤': '<i class="g g-heart" title="颗心"></i>',
    '♥': '<i class="g g-heart" title="颗心"></i>',
}
# 属性 / 标题里换成文字
GLYPH_TEXT = {'★': '星', '⭐': '星', '✦': '星尘', '👑': '珍品', '❤': '心', '♥': '心'}

# 单独出现（后面不是名字）时，换成文字
STANDALONE = {
    '✔': '√', '✅': '√', '☑': '√', '✓': '√', '❌': '×', '✖': '×', '✗': '×', '❎': '×',
    '🎁': '「礼物」', '📍': '「定位」', '🔒': '「锁」', '▶': '', '◀': '', '✏': '「改名」', '🔁': '「挪」',
    '🗑': '「删除」', '♯': '#', '➜': '→', '➡': '→', '⬅': '←', '⬆': '上', '⬇': '下', '↩': '↩',
    '📌': '', '⚠': '「!」',
}


def _next_is_name(s, end):
    rest = s[end:end + 3].lstrip(' \u3000')
    return bool(rest) and bool(regex.match(r'[\p{Han}\p{L}\d「『（(《]', rest[0]))


def clean_text(s, html=True):
    """一段纯文字（不含标签）。html=True 时 ★ 等换成小图。"""
    out = []
    i = 0
    for m in SEQ.finditer(s):
        seq = m.group()
        out.append(s[i:m.start()])
        i = m.end()
        base = seq[0]
        core = seq.replace('\uFE0F', '')
        if core and all(c in GLYPH_HTML for c in core):
            rep = ''.join((GLYPH_HTML if html else GLYPH_TEXT)[c] for c in core)
            out.append(rep)
            continue
        if base in KEEP:
            out.append(seq)
            continue
        if _next_is_name(s, m.end()):
            # 装饰前缀：去掉，连同后面一个空格
            if i < len(s) and s[i] == ' ':
                i += 1
            continue
        out.append(STANDALONE.get(base, ''))
    out.append(s[i:])
    r = ''.join(out)
    r = r.replace('\u200D', '').replace('\uFE0F', '')
    r = re.sub(r'(?<=\S) {2,}(?=\S)', ' ', r)
    r = re.sub(r'(?<=[（(「【]) +', '', r)
    r = re.sub(r' +(?=[）)」】，。、：；])', '', r)
    return r


def clean_id(v):
    v = SEQ.sub('', v)
    v = v.replace('★', '').replace('✦', '')
    v = re.sub(r'-{2,}', '-', v).strip('-')
    return v or 'sec'


TAG = re.compile(r'(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', re.S)
ATTR = re.compile(r'(\s[\w:-]+)="([^"]*)"')


def clean_tag(t, idmap):
    if t.startswith('<!--'):
        return clean_text(t, html=False)
    if t.startswith(('<script', '<style')):
        return t  # 交给人工 / 另行处理（站内没有内联脚本里的 emoji）

    def fix(m):
        name, val = m.group(1), m.group(2)
        n = name.strip().lower()
        if n == 'id':
            nv = clean_id(val)
            if nv != val:
                idmap[val] = nv
            return f'{name}="{nv}"'
        if n == 'href' and '#' in val:
            path, _, frag = val.partition('#')
            return f'{name}="{path}#{clean_id(frag)}"' if ANY.search(frag) or '★' in frag else m.group(0)
        if n in ('src', 'class', 'style', 'data-qq', 'rel', 'type', 'lang', 'charset', 'name', 'property'):
            return m.group(0)
        return f'{name}="{clean_text(val, html=False)}"'
    return ATTR.sub(fix, t)


def process(html):
    idmap = {}
    parts = TAG.split(html)
    out = []
    in_title = False
    for p in parts:
        if not p:
            continue
        if p.startswith('<'):
            low = p[:7].lower()
            if low.startswith('<title'):
                in_title = True
            elif low.startswith('</title'):
                in_title = False
            out.append(clean_tag(p, idmap))
        else:
            out.append(clean_text(p, html=not in_title))
    return ''.join(out), idmap


def count(s):
    return [c for c in ANY.findall(s) if c not in KEEP]


def main():
    check = '--check' in sys.argv
    os.chdir(ROOT)
    files = sorted(glob.glob('*.html'))
    if check:
        bad = 0
        for f in files + glob.glob('assets/**/*.*', recursive=True) + glob.glob('tools/*.py') + ['README.md'] + glob.glob('docs/*.md'):
            if not f.endswith(('.html', '.js', '.css', '.md', '.py', '.json', '.xml')) or f.endswith('strip_emoji.py'):
                continue
            s = open(f, encoding='utf-8').read()
            c = count(s)
            if c:
                bad += len(c)
                print(f, len(c), ''.join(sorted(set(c)))[:80])
        print('emoji 合计', bad)
        sys.exit(1 if bad else 0)
    allmap = {}
    texts = {}
    for f in files:
        s = open(f, encoding='utf-8').read()
        ns, idmap = process(s)
        texts[f] = ns
        allmap[f] = idmap
    for f, s in texts.items():
        open(f, 'w', encoding='utf-8').write(s)
    print('改写', len(files), '页；改名锚点', sum(len(v) for v in allmap.values()))


if __name__ == '__main__':
    main()
