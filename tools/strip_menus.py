#!/usr/bin/env python3
"""2026-12-30：去掉百科里所有菜单渲染图（站长：新菜单上面有文字，百科不再放菜单）。
删 <figure> 里引用这些图的整块；删空掉的 <div class="shots">。可重复运行。"""
import re, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = {"images/menus/pd_plate_bites.png", "images/menus/instrument_hud.png"}
def is_menu(src):
    if src in KEEP: return False
    return (src.startswith("images/menus/") or src.startswith("images/sifang/gui_")
            or src in ("images/newbie/journal.png", "images/newbie/reclaim.png", "images/renders/brew_station_menu.png",
                       "images/renders/liar_menu.png", "images/xmas/menu_home.png"))
total = 0
for f in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
    s = open(f, encoding="utf-8").read(); o = s
    def fig(m):
        srcs = re.findall(r'src="([^"]+)"', m.group(0)) + re.findall(r'href="(images/[^"]+)"', m.group(0))
        return "" if srcs and any(is_menu(x) for x in srcs) else m.group(0)
    s = re.sub(r'<figure\b[^>]*>.*?</figure>\s*', fig, s, flags=re.S)
    s = re.sub(r'<div class="shots2?">\s*</div>\s*', '', s)
    n = len(re.findall(r'<figure', o)) - len(re.findall(r'<figure', s))
    if s != o:
        open(f, "w", encoding="utf-8").write(s); total += n
        print(os.path.basename(f), "-", n)
left = [x for f in glob.glob(os.path.join(ROOT, "*.html")) for x in re.findall(r'(?:src|href)="(images/[^"]+)"', open(f).read()) if is_menu(x)]
print("removed", total, "left refs", left)
