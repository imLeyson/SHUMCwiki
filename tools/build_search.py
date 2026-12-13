#!/usr/bin/env python3
"""站内搜索索引：python3 tools/build_search.py → assets/search-index.json

  sections：每页按 h2 / h3 分段的纯文字（和以前 site.js 现场抓页面建的索引一样）
  items：物品名 → 图标、所在页面和小标题（搜物品名时带图显示在最前面）
手机上第一次搜索只下载这一个文件，不用再把 39 页全抓一遍。改了页面内容后重跑。
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def text(s):
    s = re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S)
    s = re.sub(r'<span class="slots">.*?</span></span>(?=<span class="ing-txt">)', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def main():
    nav_js = open(os.path.join(ROOT, 'assets/js/nav.js'), encoding='utf-8').read()
    nav = json.loads(re.search(r'window\.SHUMC_NAV = (\[.*?\]);', nav_js, re.S).group(1))
    sections, items, seen = [], [], set()
    for p in nav:
        s = open(os.path.join(ROOT, p['href']), encoding='utf-8').read()
        m = re.search(r'<main class="content">(.*)</main>', s, re.S)
        body = m.group(1) if m else ''
        body = re.sub(r'<aside class="infobox.*?</aside>', ' ', body, flags=re.S)
        body = re.sub(r'<figure class="shot-todo".*?</figure>', ' ', body, flags=re.S)
        parts = re.split(r'(<h[23][^>]*>.*?</h[23]>)', body, flags=re.S)
        cur = {'p': p['title'], 'h': p['href'], 'id': '', 't': p['title'], 'x': ''}
        for part in parts:
            hm = re.match(r'<h[23][^>]*?(?:id="([^"]*)")?[^>]*>(.*?)</h[23]>', part, re.S)
            if hm:
                sections.append(cur)
                cur = {'p': p['title'], 'h': p['href'], 'id': hm.group(1) or '', 't': text(hm.group(2)), 'x': ''}
                continue
            t = text(re.sub(r'<h1.*?</h1>', '', part, flags=re.S))
            cur['x'] += ' ' + t
            # 物品：物品格（data-tip + 图）和图鉴卡片
            for sm in re.finditer(r'<span class="slot[^"]*"[^>]*data-tip="([^"]+)"[^>]*>(?:<img src="([^"]+)")?', part):
                name, icon = html.unescape(sm.group(1)), sm.group(2)
                if icon and name not in seen:
                    seen.add(name)
                    items.append({'n': name, 'i': icon, 'p': p['title'], 'h': p['href'] + ('#' + cur['id'] if cur['id'] else ''), 'd': ''})
            for im in re.finditer(r'<div class="item[^"]*"><img class="px" src="([^"]+)"[^>]*><div><div class="i-name">(.*?)</div>(?:<div class="i-sub">(.*?)</div>)?', part, re.S):
                name = text(im.group(2))
                if name and name not in seen and len(name) <= 16:
                    seen.add(name)
                    items.append({'n': name, 'i': im.group(1), 'p': p['title'], 'h': p['href'] + ('#' + cur['id'] if cur['id'] else ''), 'd': text(im.group(3) or '')[:60]})
        sections.append(cur)
    for sec in sections:
        sec['x'] = re.sub(r'\s+', ' ', sec['x']).strip()
    out = os.path.join(ROOT, 'assets/search-index.json')
    json.dump({'v': 25, 'sections': sections, 'items': items}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(sections), '段', len(items), '个物品 →', out, os.path.getsize(out), '字节')


if __name__ == '__main__':
    main()
