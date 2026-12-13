#!/usr/bin/env python3
"""把配方 / 兑换的纯文字表格换成 MC 百科式的物品格（一次性转换脚本，转换后的页面就是源文件）。

  python3 tools/mcui.py --dry       # 只列出找不到图标的名字
  python3 tools/mcui.py             # 改写页面

做三件事：
  1. <div class="craft"> 旧合成格  →  茶屋 GUI 面板 + 3×3 物品格 + 箭头 + 产物格（带数量、悬停提示）
  2. 表格里「原料 / 配方 / 食材 / 材料」这一列  →  一排物品格 + 原文小字（链接保留）
  3. 指定的兑换表  →  村民交易式（花费格 → 交易箭头 → 换到的东西）
图标：茶屋物品用材质包 1.9.129 的贴图（images/items/），原版物品用 26.3 原版贴图（images/mc/item/），
原版方块按模型画成等轴小图（images/mc/block/，见 tools/mc_icons.py）。找不到图的写成文字格，不瞎配。
"""
import glob
import html as H
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mc_icons  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = json.load(open(os.path.join(ROOT, 'tools/item_names.json'), encoding='utf-8'))
SRC = os.environ.get('SHUMC_SRC', '/tmp/shumc-live')
PACK = os.environ.get('SHUMC_PACK', '/tmp/pack')
PACK_TEX = {os.path.splitext(os.path.basename(p))[0]: p for p in glob.glob(PACK + '/assets/shumc/textures/item/**/*.png', recursive=True)}
MISSING = {}
_code_lines = None


def code_lines():
    global _code_lines
    if _code_lines is None:
        _code_lines = []
        for jf in glob.glob(SRC + '/plugin-src/*/src/**/*.java', recursive=True):
            _code_lines += open(jf, encoding='utf-8', errors='ignore').read().splitlines()
    return _code_lines


def _pack_icon(tid):
    dst = f'images/items/{tid}.png'
    if not os.path.exists(os.path.join(ROOT, dst)):
        shutil.copy(PACK_TEX[tid], os.path.join(ROOT, dst))
    return dst


ALIASES = {
    '任意星级鱼': '任意鱼', '鱼': '任意鱼', '生鸡肉': '生鸡肉', '茶屋币': '茶屋币', '币': '茶屋币',
    '水': '水桶', '空桶': '桶', '金穗小麦': '小麦',
}


def resolve(name):
    """名字 → {icon, id, lore}；找不到返回 None。"""
    n = name.strip()
    n = ALIASES.get(n, n)
    e = NAMES.get(n)
    if e is None:
        # 源码里找这个名字所在的那一行，看有没有材质包里存在的贴图 id
        for line in code_lines():
            if f' {n}"' in line or f'"{n}"' in line:
                for tid in re.findall(r'"([a-z0-9_]{3,40})"', line):
                    if tid in PACK_TEX:
                        e = {"icon": "PACK:" + PACK_TEX[tid], "id": "shumc:" + tid, "src": "code-line"}
                        break
            if e:
                break
        NAMES[n] = e
    if not e:
        return None
    icon = e['icon']
    if icon.startswith('VANILLA:'):
        p = mc_icons.vanilla_icon(icon[8:])
        if not p:
            return None
        e = dict(e, icon=p)
    elif icon.startswith('PACK:'):
        tid = os.path.splitext(os.path.basename(icon))[0]
        e = dict(e, icon=_pack_icon(tid))
    elif not os.path.exists(os.path.join(ROOT, icon)):
        return None
    return e


def slot(name, count=None, lore='', big=False, note_missing=True, rarity=''):
    e = resolve(name) if name else None
    cls = 'slot big' if big else 'slot'
    if not name:
        return '<span class="slot empty"></span>'
    tip_lore = '\n'.join(x for x in [lore, (e or {}).get('lore', '')] if x)
    attrs = f' data-tip="{H.escape(name)}"'
    if tip_lore:
        attrs += f' data-lore="{H.escape(tip_lore)}"'
    if e and e.get('id'):
        attrs += f' data-id="{H.escape(e["id"])}"'
    if rarity:
        attrs += f' data-rarity="{rarity}"'
    if e and e.get('color'):
        attrs += f' data-color="{e["color"]}"'
    ct = ''
    if count not in (None, '', '1', 1):
        c = str(count)
        ct = f'<b class="ct{" long" if len(c) > 2 else ""}">{H.escape(c)}</b>'
    if e:
        return f'<span class="{cls}" tabindex="0"{attrs}><img src="{e["icon"]}" alt="{H.escape(name)}" loading="lazy">{ct}</span>'
    if note_missing:
        MISSING[name] = MISSING.get(name, 0) + 1
    short = re.sub(r'[（(].*', '', name)[:4]
    return f'<span class="{cls} txt" tabindex="0"{attrs}><span>{H.escape(short)}</span>{ct}</span>'


# ---------------------------------------------------------------- 1. 合成格
CRAFT = re.compile(r'<div class="craft">\s*<table class="craft-grid"[^>]*>(.*?)</table>\s*<span class="craft-arrow"[^>]*>.*?</span>\s*<div class="craft-out">(.*?)</div>\s*(<p class="craft-note">.*?</p>)?\s*</div>', re.S)


def cell_name(td):
    t = re.sub(r'<[^>]+>', '', td).strip()
    return H.unescape(t)


def conv_craft(m):
    rows = re.findall(r'<tr>(.*?)</tr>', m.group(1), re.S)
    cells = []
    for r in rows:
        for td in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S):
            cells.append(cell_name(td))
    out = m.group(2)
    oname = cell_name(re.search(r'<b>(.*?)</b>', out).group(1))
    ocnt = re.search(r'×\s*(\d+)', out)
    note = m.group(3) or ''
    shapeless = '无序' in note[:60]
    kind = '工作台 · 无序合成' if shapeless else '工作台 · 有序合成'
    if '2×2' in note and ('不用工作台' in note or '背包' in note):
        kind += ' · 背包 2×2 就行'
    grid = ''.join(slot(c) if c else '<span class="slot empty"></span>' for c in cells)
    return ('<div class="mc-recipe">'
            f'<div class="mc-gui"><div class="mc-gui-title">{kind}</div><div class="mc-craft">'
            f'<div class="mc-grid">{grid}</div><i class="mc-arrow" aria-hidden="true"></i>'
            f'{slot(oname, ocnt.group(1) if ocnt else None, big=True)}</div></div>'
            f'{note.replace("<p class=\"craft-note\">", "<p class=\"craft-note\">" + ("<span class=\"shapeless\">无序</span>" if shapeless else ""), 1)}'
            '</div>')


# ---------------------------------------------------------------- 2. 原料列
SEG = re.compile(r'\s*(?:\+|、|，)\s*')


def split_top(s):
    """按 + 、 分段，不拆括号里的。"""
    parts, depth, cur = [], 0, ''
    i = 0
    while i < len(s):
        c = s[i]
        if c in '（(':
            depth += 1
        elif c in '）)':
            depth = max(0, depth - 1)
        if depth == 0 and c in '+、':
            parts.append(cur)
            cur = ''
        else:
            cur += c
        i += 1
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


ING = re.compile(r'^(?P<name>[^×（(]+?)\s*(?:[（(](?P<n1>[^）)]*)[）)])?\s*(?:[×x]\s*(?P<c>\d+(?:[–-]\d+)?))?\s*(?:[（(](?P<n2>[^）)]*)[）)])?\s*$')


def conv_ing(inner):
    text = H.unescape(re.sub(r'<[^>]+>', '', inner)).strip()
    if not text or '<span class="slot' in inner or len(text) > 160:
        return None
    slots = []
    for seg in split_top(text):
        cm = re.match(r'^([\d,]+)\s*(币|茶屋币|徽章|枚星辉徽章)$', seg)
        if cm:
            unit = {'币': '茶屋币', '茶屋币': '茶屋币', '徽章': '星辉徽章', '枚星辉徽章': '星辉徽章'}[cm.group(2)]
            amt = cm.group(1)
            slots.append(slot(unit, amt if len(amt) <= 3 else None, f'{amt} {cm.group(2)}'))
            continue
        m = ING.match(seg)
        if not m:
            return None
        name = m.group('name').strip().rstrip('：:')
        if re.search(r'\d', name) and not re.match(r'^[^\d]+$', name):
            return None  # 「1 份」「第 3 页」之类，不是物品
        lore = '；'.join(x for x in [m.group('n1'), m.group('n2')] if x)
        if name in ('不用盛器',) or len(name) > 12:
            continue
        slots.append(slot(name, m.group('c'), lore))
    if not slots:
        return None
    return f'<div class="ing"><span class="slots">{"".join(slots)}</span><span class="ing-txt">{inner}</span></div>'


ING_HEADERS = re.compile(r'^(原料|原料（含盛器）|配方|食材|材料)$')


def conv_tables(s, page):
    n = 0

    def fix_table(tm):
        nonlocal n
        t = tm.group(0)
        ths = [H.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<th[^>]*>(.*?)</th>', t, re.S)]
        cols = [i for i, h in enumerate(ths) if i > 0 and ING_HEADERS.match(h)]
        if not cols:
            return t
        first = ths[0] if ths else ''
        if first in ('适用', '分类', '帮工'):
            return t

        def fix_row(rm):
            nonlocal n
            row = rm.group(0)
            tds = list(re.finditer(r'(<td[^>]*>)(.*?)(</td>)', row, re.S))
            if not tds:
                return row
            out, last = '', 0
            for i, td in enumerate(tds):
                rep = td.group(0)
                if i in cols:
                    inner = td.group(2)
                    inner2 = re.sub(r'^<span>(.*)</span>$', r'\1', inner.strip(), flags=re.S)
                    c = conv_ing(inner2)
                    if c:
                        rep = td.group(1) + c + td.group(3)
                        n += 1
                out += row[last:td.start()] + rep
                last = td.end()
            return out + row[last:]
        return re.sub(r'<tr>.*?</tr>', fix_row, t, flags=re.S)
    s = re.sub(r'<table\b(?!\s+class="craft-grid").*?</table>', fix_table, s, flags=re.S)
    return s, n


# ---------------------------------------------------------------- 3. 兑换表
def cost_slots(price):
    """「30,000 币 + 5 徽章」「2 徽章」「星渊凝露 ×2 + 1 徽章」→ 物品格。"""
    t = H.unescape(re.sub(r'<[^>]+>', '', price)).strip()
    out = []
    for seg in split_top(t):
        seg = seg.strip()
        m = re.match(r'^([\d,]+(?:\s*/\s*[\d,]+)*)\s*(币|茶屋币|徽章|枚星辉徽章|片|茶屋碎片)$', seg)
        if m:
            amt, unit = m.group(1).replace(' ', ''), m.group(2)
            name = {'币': '茶屋币', '茶屋币': '茶屋币', '徽章': '星辉徽章', '枚星辉徽章': '星辉徽章'}.get(unit, unit)
            short = amt if len(amt) <= 3 else (amt.replace(',000', 'k') if amt.endswith(',000') and '/' not in amt else '')
            out.append(slot(name, short or None, f'{amt} {unit}'))
            continue
        m = re.match(r'^(?:<i[^>]*></i>)?([\d,]+)$', seg)
        if m:
            out.append(slot('星尘', None, seg))
            continue
        m = ING.match(seg)
        if m:
            out.append(slot(m.group('name').strip(), m.group('c'), m.group('n1') or ''))
            continue
        return None
    return out


def result_slot(cell):
    t = H.unescape(re.sub(r'<[^>]+>', '', cell)).strip()
    first = re.split(r'\s*/\s*', t)[0]
    m = re.match(r'^(?P<name>[^×（(]+?)\s*(?:[（(](?P<n1>[^）)]*)[）)])?\s*(?:[×x]\s*(?P<c>\d+))?\s*(?:[（(](?P<n2>[^）)]*)[）)])?$', first)
    if not m:
        return slot(first[:12])
    name = m.group('name').strip()
    name = re.sub(r'^称号「(.+)」$', r'\1', name)
    name = re.sub(r'\s*\d+\s*天$', '', name)
    return slot(name, m.group('c'), '；'.join(x for x in [m.group('n1'), m.group('n2')] if x))


def trades_html(title, rows):
    """rows: [(cost_html_list, result_cell, name_html, price_text, notes_html, limits)]"""
    out = [f'<div class="mc-trades"><div class="t-head">{title}</div>']
    for cost, res, name, price, note, tags in rows:
        cost_html = ''.join(cost) if cost else ''
        out.append('<div class="trade"><div class="t-row">'
                   f'<span class="t-cost">{cost_html}</span><i class="t-arrow" aria-hidden="true"></i>{res}</div>'
                   f'<div class="t-info"><div class="t-name">{name}</div>'
                   f'<div class="t-price">{price}</div>'
                   + (''.join(tags)) + (f'<div class="t-note">{note}</div>' if note else '') + '</div></div>')
    out.append('</div>')
    return '\n'.join(out)


def conv_trade_table(s, header_re, title, mapping):
    """header_re 匹配表头；mapping(cells) → (cost_cell, result_cell, name, price, note, tags)。"""
    cnt = 0

    def fix(tm):
        nonlocal cnt
        t = tm.group(0)
        ths = [H.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<th[^>]*>(.*?)</th>', t, re.S)]
        if not re.match(header_re, ' | '.join(ths)):
            return t
        rows = []
        for r in re.findall(r'<tr>(.*?)</tr>', t, re.S):
            tds = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
            if not tds:
                continue
            cost_cell, res_cell, name, price, note, tags = mapping(tds)
            cost = cost_slots(cost_cell) if cost_cell else []
            if cost is None:
                cost = [slot(H.unescape(re.sub(r'<[^>]+>', '', cost_cell))[:10])]
            rows.append((cost, result_slot(res_cell), name, price, note, tags))
        cnt += 1
        return trades_html(title, rows)
    s = re.sub(r'<div class="table-wrap[^"]*"><table\b.*?</table></div>', fix, s, flags=re.S)
    return s, cnt


def strip_img(c):
    return re.sub(r'<img[^>]*>', '', c).strip()


def T(cls, text):
    return f'<span class="{cls}">{text}</span>'


HOME = json.load(open('/tmp/home_items.json', encoding='utf-8')) if os.path.exists('/tmp/home_items.json') else {}


def infobox(title, icon_name, rows):
    dl = ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in rows)
    return (f'<aside class="infobox float" aria-label="{title} 信息框"><div class="ib-title">{title}</div>'
            f'<div class="ib-img">{slot(icon_name, big=True)}</div><dl>{dl}</dl></aside>')


def add_infoboxes(s):
    """配方图鉴工作台那几样：MC 百科式信息框（数据取自 HomestyleDefs.Item / Homestyle.java，rel1129）。"""
    def home(n, extra=()):
        d = HOME[n]
        sellt = f'能（行情开着时，基准 {d["sell"]} 币 × 当天行情）' if d.get('sell') else '不收购'
        return [('物品 ID', f'<code>minecraft:paper</code><br>模型 <code>shumc:home_{d["id"]}</code>'),
                ('来源', d['frm']), ('用途', d['use']), ('出货', sellt), ('堆叠', '64')] + list(extra)
    boxes = {
        '稻草': infobox('稻草', '稻草', home('稻草')),
        '麻绳': infobox('麻绳', '麻绳', home('麻绳')),
        '帆布': infobox('帆布', '帆布', home('帆布')),
        '有机堆肥': infobox('有机堆肥', '有机堆肥', home('有机堆肥')),
        '面团': infobox('面团', '面团', home('面团')),
        '菜刀': infobox('五档菜刀', '铁菜刀', [
            ('物品 ID', '<code>minecraft:stone_sword</code> / iron / golden / diamond / netherite（按档次）<br>模型 <code>shumc:home_knife_*</code>'),
            ('来源', '工作台：材料（上）+ 木棍（下）'), ('用途', '砧板切菜、割草掉稻草、杀猪掉生火腿'),
            ('攻击', '3 / 4 / 3.5 / 5 / 6'), ('出货', '不收购'), ('堆叠', '1')]),
        '平底煎锅': infobox('平底煎锅', '平底煎锅', [
            ('物品 ID', '<code>minecraft:iron_sword</code><br>模型 <code>shumc:home_skillet</code>'),
            ('来源', '工作台：铁锭 ×4 + 木棍 ×1'), ('用途', '对着火上的锅煎东西；也是一把攻击 5 的慢锅'),
            ('出货', '不收购'), ('堆叠', '1')]),
    }
    for hid, box in boxes.items():
        s = re.sub(r'(<h3 id="' + hid + r'">.*?</h3>)\n?', lambda m: m.group(1) + '\n' + box + '\n', s, count=1, flags=re.S)
    return s


def run(dry=False):
    os.chdir(ROOT)
    report = {}
    for f in sorted(glob.glob('*.html')):
        s0 = s = open(f, encoding='utf-8').read()
        s, nc = CRAFT.subn(conv_craft, s)
        s, ni = conv_tables(s, f)
        nt = 0
        if f == 'abyss.html':
            def m1(td):
                note = td[2]
                req = re.findall(r'需首通第 [\d / ]+ 层', note)
                lim = re.findall(r'每(?:天|周)(?:最多换 \d+ 次|各? ?\d+ ?(?:次|个))', note)
                rest = note
                for x in req + lim:
                    rest = rest.replace(x, '')
                rest = re.sub(r'^[；;，,、\s]+|[；;，,、\s]+$', '', rest)
                return td[1], td[0], strip_img(td[0]), td[1], rest, [T('t-limit', x) for x in lim] + [T('t-req', x) for x in req]
            s, k = conv_trade_table(s, r'^兑换 \| 价格 \| 说明$', '星辉兑换所', m1); nt += k
        if f == 'abyss2.html':
            def m2(td):
                return td[1], td[0], strip_img(td[0]), td[1], '', [T('t-limit', '每周 ' + strip_img(td[2]))] + ([T('t-req', strip_img(td[3]))] if strip_img(td[3]) else [])
            s, k = conv_trade_table(s, r'^换什么 \| 价格 \| 每周 \| 要求$', '星辉兑换所 · 第二章', m2); nt += k
        if f == 'recipes.html':
            s = add_infoboxes(s)

            def m3(td):
                return td[0], td[1], strip_img(td[1]), '交 ' + strip_img(td[0]), '', []
            s, k = conv_trade_table(s, r'^交 \| 换 1 件$', '特产兑换', m3); nt += k
        if s != s0:
            report[f] = (nc, ni, nt)
            if not dry:
                open(f, 'w', encoding='utf-8').write(s)
    for f, v in report.items():
        print(f, '合成格', v[0], '原料格', v[1], '兑换表', v[2])
    print('找不到图标：', len(MISSING))
    for k, v in sorted(MISSING.items(), key=lambda x: -x[1]):
        print(' ', k, v)


if __name__ == '__main__':
    run(dry='--dry' in sys.argv)
