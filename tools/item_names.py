#!/usr/bin/env python3
"""物品名 → 图标 的对照表（配方格、兑换表用）。

来源（按优先级）：
  1. tools/item_names_manual.json  手写的别名 / 修正
  2. 百科页面里已有的「<img src="images/items/X.png">名字」配对（以前人工核过的配图）
  3. SHUMC 源码里 ("id", "emoji 名字", ...) 这类定义 + 材质包里同名贴图
  4. 原版 zh_cn.json（物品名 → images/mc/item/ 或 images/mc/block/ 等轴图）
输出 tools/item_names.json：{名字: {"icon": 路径, "id": "shumc:xxx" 或 "minecraft:xxx", "src": 来源}}
"""
import glob, json, os, re, sys
import regex
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMO = regex.compile(r'[\p{Extended_Pictographic}\u2600-\u27BF\u2B00-\u2BFF\U0001F000-\U0001FAFF\uFE0F\u200D]')
def clean(n):
    n = EMO.sub('', n); n = re.sub(r'<[^>]+>', '', n); return n.strip(' ·').strip()
def main(src_root='/tmp/shumc-live', vanilla='/tmp/vanilla'):
    os.chdir(ROOT)
    out = {}
    # 3. 源码定义
    have = {os.path.splitext(os.path.basename(p))[0]: p for p in glob.glob('images/items/*.png')}
    pack = {os.path.splitext(os.path.basename(p))[0]: p for p in glob.glob('/tmp/pack/assets/shumc/textures/item/**/*.png', recursive=True)}
    for jf in glob.glob(src_root + '/plugin-src/*/src/**/*.java', recursive=True):
        s = open(jf, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'\(\s*"([a-z0-9_]{3,40})",\s*"([^"]{2,24})"([^\n]{0,160})', s):
            iid, name, rest = m.groups()
            n = clean(name)
            if not (1 < len(n) <= 12) or n in out: continue
            cands = [iid] + re.findall(r'"([a-z0-9_]{3,40})"', rest)[:2]
            for c in cands:
                if c in have:
                    out[n] = {"icon": have[c], "id": "shumc:" + c, "src": "code"}; break
                if c in pack:
                    out[n] = {"icon": "PACK:" + pack[c], "id": "shumc:" + c, "src": "code"}; break
    # 2. 百科已有配对
    for f in glob.glob('*.html'):
        s = open(f, encoding='utf-8').read()
        for img, name in re.findall(r'<img class="px" src="(images/(?:items|models/[a-z]+)/[^"]+\.(?:png|webp))"[^>]*>\s*(?:</span>)?\s*(?:<[^>]+>\s*)*([^<>×（(\n]{1,16})', s):
            n = clean(name)
            if 1 < len(n) <= 12 and not re.search(r'[：:，。、]|\d层', n):
                out.setdefault(n, {"icon": img, "id": "shumc:" + os.path.splitext(os.path.basename(img))[0], "src": "wiki"})
    # 4. 原版
    zh = json.load(open(vanilla + '/zh_cn.json', encoding='utf-8'))
    for k, v in sorted(zh.items(), key=lambda kv: not kv[0].startswith('item.')):
        m = re.match(r'(item|block)\.minecraft\.([a-z0-9_]+)$', k)
        if not m or v in out: continue
        out.setdefault(v, {"icon": "VANILLA:" + m.group(2), "id": "minecraft:" + m.group(2), "src": "vanilla"})
    man = os.path.join(ROOT, 'tools/item_names_manual.json')
    if os.path.exists(man):
        for k, v in json.load(open(man, encoding='utf-8')).items():
            out[k] = v
    json.dump(out, open(os.path.join(ROOT, 'tools/item_names.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    print(len(out), 'names')
if __name__ == '__main__':
    main(*sys.argv[1:])
