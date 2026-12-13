#!/usr/bin/env python3
"""标题像素字：从「缝合像素」Fusion Pixel 12px（OFL-1.1，https://github.com/TakWolf/fusion-pixel-font）
只取百科标题里用到的字，生成 assets/fonts/fusion-pixel-12px-sub.woff2（几十 KB）。

改了标题 / 导航后重跑：
  python3 tools/build_font.py /path/to/fusion-pixel-12px-proportional-zh_hans.ttf.woff2
用到像素字的地方：h1、h2、品牌名、侧栏分组名、配方面板标题、兑换表标题、信息框标题、页底导航框、物品数量、步骤编号、截图占位。
"""
import glob
import html
import os
import re
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def chars():
    s = set(chr(c) for c in range(0x20, 0x7F))
    s |= set('·、，。：；！？（）「」《》—–…×→←↑↓')
    pats = [r'<h1[^>]*>(.*?)</h1>', r'<h2[^>]*>(.*?)</h2>', r'class="brand-name">(.*?)<',
            r'class="mc-gui-title">(.*?)<', r'class="t-head">(.*?)<', r'class="ib-title">(.*?)<',
            r'<figure class="shot-todo">.*?<b>(.*?)</b>', r'<title>(.*?)</title>']
    for f in glob.glob(os.path.join(ROOT, '*.html')):
        t = open(f, encoding='utf-8').read()
        for p in pats:
            for m in re.findall(p, t, re.S):
                s |= set(html.unescape(re.sub(r'<[^>]+>', '', m)))
    nav = open(os.path.join(ROOT, 'assets/js/nav.js'), encoding='utf-8').read()
    s |= set(''.join(re.findall(r'"(?:group|name|title)": "([^"]+)"', nav)))
    s |= set('SHUMC鼠鼠茶屋百科目录实机截图待补工作台有序无序合成背包就行灶台砧板星辉兑换所第二章特产')
    return ''.join(sorted(c for c in s if c.strip()))


def main(src):
    out = os.path.join(ROOT, 'assets/fonts/fusion-pixel-12px-sub.woff2')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    text = chars()
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.layout_features = ['*']
    opts.name_IDs = ['*']
    font = TTFont(src)
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    font.flavor = 'woff2'
    font.save(out)
    print(len(text), '个字 →', out, os.path.getsize(out), '字节')


if __name__ == '__main__':
    main(sys.argv[1])
