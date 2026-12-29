#!/usr/bin/env python3
"""炸金花牌型阶梯图（百科 tabletop.html）：用材质包扑克贴图拼，像素放大不糊。
python3 tools/zjh_hands.py <SHUMC 仓库 resource-pack 目录> images/tabletop/zjh_hands.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
RP, OUT = sys.argv[1], sys.argv[2]
T = os.path.join(RP, 'assets/shumc/textures/item/card/')
RED, BLACK = (0xC8, 0x3A, 0x3A), (0x2A, 0x24, 0x2A)
RANK = {'2': 15, 'A': 14, 'K': 13, 'Q': 12, 'J': 11}
def tint(im, col):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a: px[x, y] = (r * col[0] // 255, g * col[1] // 255, b * col[2] // 255, a)
    return im
def card(rank, suit):
    r = RANK.get(rank, None) or int(rank)
    im = Image.open(T + 'pk_face.png').convert('RGBA')
    rk = tint(Image.open(T + f'pk_rank_{r}.png').convert('RGBA'), RED if suit in ('heart', 'diamond') else BLACK)
    im.alpha_composite(rk)
    im.alpha_composite(Image.open(T + f'pk_suit_{suit}.png').convert('RGBA'))
    return im
S = 3
HANDS = [
    ('1 豹子', '三张一样', [('K', 'spade'), ('K', 'heart'), ('K', 'club')]),
    ('2 顺金', '同花色连号', [('9', 'heart'), ('10', 'heart'), ('J', 'heart')]),
    ('3 金花', '同花色不连号', [('2', 'club'), ('7', 'club'), ('J', 'club')]),
    ('4 顺子', '连号不同花', [('4', 'spade'), ('5', 'diamond'), ('6', 'club')]),
    ('5 对子', '两张一样', [('8', 'heart'), ('8', 'spade'), ('K', 'diamond')]),
    ('6 单张', '什么都不是', [('A', 'club'), ('J', 'diamond'), ('6', 'spade')]),
]
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
f1 = ImageFont.truetype(FONT, 22); f2 = ImageFont.truetype(FONT, 16)
CW = 32 * S - 18 * S // 2   # 牌重叠一点（牌面实际宽 22 像素）
PW, PH = 330, 32 * S + 22
W, H = PW * 2 + 30, PH * 3 + 56
img = Image.new('RGB', (W, H), (0xF4, 0xE7, 0xD1)); d = ImageDraw.Draw(img)
d.text((16, 10), '炸金花牌型（从大到小）', font=f1, fill=(0x3A, 0x26, 0x24))
d.text((W - 16, 14), '特例：杂色 2·3·5 只吃豹子', font=f2, fill=(0xA8, 0x42, 0x3D), anchor='ra')
for i, (name, sub, cs) in enumerate(HANDS):
    x0 = 10 + (i % 2) * (PW + 10); y0 = 48 + (i // 2) * PH
    d.rectangle([x0, y0, x0 + PW - 1, y0 + PH - 8], fill=(0xFB, 0xF3, 0xE4), outline=(0x42, 0x2B, 0x23), width=2)
    d.text((x0 + 12, y0 + 8), name, font=f1, fill=(0x3A, 0x26, 0x24))
    d.text((x0 + 12, y0 + 36), sub, font=f2, fill=(0x6B, 0x4A, 0x38))
    for j, (rk, su) in enumerate(cs):
        c = card(rk, su).resize((32 * S, 32 * S), Image.NEAREST)
        img.paste(c, (x0 + 118 + j * 66, y0 + 4), c)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.save(OUT, optimize=True)
print('ok', OUT, img.size)
