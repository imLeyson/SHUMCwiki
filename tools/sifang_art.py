#!/usr/bin/env python3
"""私房菜页（sifang.html）的图：全部从 SHUMC 材质包的真贴图 / 模型 / 界面底图渲染，原版图标取自 26.3 客户端 jar。

  SHUMC=/path/to/SHUMC VANILLA=/tmp/vanilla python3 tools/sifang_art.py all     （gui / furn / dish / icons / misc 单独出也行）
  VANILLA = 解开的 Minecraft 26.3 客户端 jar（只用 assets/minecraft/textures 下的 item / block / mob_effect）。
  出完图跑一遍 pngquant --quality 92-100 压缩。

输出 images/sifang/（PNG，像素图一律最近邻放大，透明底）。
数字（效果秒数、份数、毒性、酒精度）不在这里写死，页面文字按 PdLogic 核对。
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH = os.environ.get('SHUMC', '/workspace/work/SHUMC')
VAN = os.environ.get('VANILLA', '/tmp/vanilla') + '/assets/minecraft/textures'
PD = os.path.join(SH, 'resource-pack', 'private_dish')
OUT = os.path.join(ROOT, 'images', 'sifang')
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, 'i'), exist_ok=True)
os.environ.setdefault('VANILLA_ITEMS', VAN + '/item')

_argv = sys.argv
sys.argv = [sys.argv[0], '/tmp/pdui_unused']
sys.path.insert(0, PD)
sys.path.insert(0, os.path.join(SH, 'resource-pack', 'furniture'))
import pd_ui_preview as UP  # noqa: E402
import pd_placed_preview as PP  # noqa: E402
import frender  # noqa: E402
sys.argv = _argv

S = 3
UP.S = S
FONTP = UP.U.font_path()
UP.FONT = ImageFont.truetype(FONTP, 9 * S)
A = os.path.join(SH, 'resource-pack', 'assets', 'shumc')
ITEM = os.path.join(A, 'textures', 'item')


def save(im, name):
    p = os.path.join(OUT, name)
    im.save(p)
    return p


# ---------------------------------------------------------------- 贴图

def vtex(n):
    """原版物品贴图（16×16）；方块类用百科已有的等轴小图。"""
    for p in (f'{VAN}/item/{n}.png', f'{VAN}/block/{n}.png'):
        if os.path.exists(p):
            im = Image.open(p).convert('RGBA')
            return im.crop((0, 0, im.width, im.width))
    raise FileNotFoundError(n)


def stex(n):
    im = Image.open(os.path.join(ITEM, n + '.png')).convert('RGBA')
    return im.crop((0, 0, im.width, im.width))


def tex(n):
    """先找茶屋贴图，再找原版。"""
    if os.path.exists(os.path.join(ITEM, n + '.png')):
        return stex(n)
    return UP.tex(n) if n in UP.ICONS else vtex(n)


def dish_icon(c, base, g='none', q='none', tint=0xE8E2D0, drink=False):
    return PP.gui_icon('pd_drink' if drink else 'pd_dish', [c, base, g, q], tint)


def dish_3d(c, base, g='none', q='none', tint=0xE8E2D0, bites=3, drink=False, table=False, yaw=45, pitch=30, scale=8):
    qs = PP.placed_quads('pd_drink' if drink else 'pd_dish', [c, base, g, q, str(bites)], tint)
    lists = [qs] + ([PP.table_quads()] if table else [])
    return frender.render(lists, scale=scale, cam=frender.Camera(yaw, pitch), pad=2, outline=None)


def up(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


# ---------------------------------------------------------------- 界面截图（真界面底图 + 真图标）

class Scene(UP.Scene):
    """pd_ui_preview.Scene，但底是透明的（页面上不要黑框）。"""

    def __init__(self, layers, title=''):
        super().__init__(layers, title)
        self.cv = Image.new('RGBA', (240 * S, 240 * S), (0, 0, 0, 0))
        self.paste1x(UP.G54, self.cx, self.cy)
        for name in layers:
            self.paste1x(UP.PAGES[name], self.gx, self.gy)
        if title:
            d = ImageDraw.Draw(self.cv)
            d.fontmode = '1'
            d.text(((self.cx + 8) * S, (self.cy + 5) * S - S), title, font=UP.FONT, fill=(90, 46, 20, 255))
        self.badges = []

    def badge(self, r, c, n, dx=-5, dy=-5, center=False):
        x, y = self.sxy(r, c)
        if center:
            dx, dy = 4, 4
        self.badges.append((x + dx, y + dy, n))

    def draw_badges(self):
        d = ImageDraw.Draw(self.cv)
        f = ImageFont.truetype(FONTP, 9 * S // 2 + 4)
        R = 6 * S // 2 + 3
        for x, y, n in self.badges:
            cx, cy = x * S + R // 2, y * S + R // 2
            d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 248, 230, 255))
            d.ellipse([cx - R + 2, cy - R + 2, cx + R - 2, cy + R - 2], fill=(168, 46, 40, 255))
            t = str(n)
            w = d.textlength(t, font=f)
            d.text((cx - w / 2, cy - R + 2), t, font=f, fill=(255, 255, 255, 255))

    def crop(self, top_only=True):
        self.draw_badges()
        x0, y0 = (self.gx - 4) * S, (self.gy - 4) * S
        x1 = (self.cx + 176 + 4) * S
        y1 = (self.cy + 131) * S if top_only else (self.cy + 222 + 4) * S
        return self.cv.crop((x0, y0, x1, y1))


WALK = [('beef', 2), ('beef', 2), ('home_minced_beef', 2), ('porkchop', 2)]


def cook_scene(stage, step=None):
    """stage: empty / ings / season / fire / done"""
    sc = Scene(['pd_cook', 'pd_banner_stir', 'pd_rig_stir'], '私房菜 · 炒')
    sc.item(0, 7, tex('ui_pd_fire'))
    sc.item(0, 8, tex('ui_pd_tab_custom'))
    meat = dish_icon('plate', 'meat', tint=0xE8E2D0)
    spicy = dish_icon('plate', 'meat', 'petal', tint=0xC8321E)
    if stage in ('ings', 'season', 'fire', 'done'):
        for i, (n, k) in enumerate(WALK):
            sc.item(0, i, tex(n), (k - 1) if stage in ('fire', 'done') else k)
    if stage in ('season', 'fire'):
        sc.item(0, 5, tex('crop_chili'), 1 if stage != 'fire' else None)
        sc.item(0, 6, tex('spice_sakura_petal'))
    if stage == 'empty':
        sc.item(1, 2, tex('ui_pd_preview'))
    else:
        if stage == 'done':
            sc.item(1, 0, tex('ui_star_full'))
        pv = meat if stage in ('ings', 'done') else spicy
        sc.item(1, 2, pv)
        sc.item(2, 0, pv, 3)
        fx = ['blaze_powder', 'campfire'] if stage in ('ings', 'done') else ['blaze_powder', 'pink_petals']
        for i, n in enumerate(fx):
            sc.item(1, 5 + i, vtex(n))
    # 火候条
    if step is None:
        for c in range(9):
            sc.heat(3, c, [UP.C_EMPTY] * 4, [''] * 4, None)
    else:
        UP.heat_row(sc, step=step)
    # 开火牌
    if stage == 'empty':
        sc.item(4, 3, tex('ui_pd_fire_lock'))
        sc.item(4, 4, tex('ui_pd_fire_off'))
        sc.item(4, 5, tex('ui_pd_fire_lock'))
    else:
        sc.item(4, 4, tex('ui_pd_fire'))
    UP.bar(sc)
    return sc


def gui_shots():
    out = []
    # 1 空的做菜页 + 编号
    sc = cook_scene('empty')
    for n, (r, c, ctr) in enumerate([(0, 2, 1), (0, 5, 1), (0, 6, 1), (0, 8, 1), (1, 0, 1), (2, 0, 1), (1, 2, 0), (1, 6, 1), (3, 4, 1), (4, 4, 0),
                                      (5, 1, 0), (5, 7, 0)], 1):
        sc.badge(r, c, n, center=bool(ctr))
    out.append(save(sc.crop(), 'gui_1_empty.png'))
    sc = cook_scene('ings')
    sc.badge(0, 0, 1)
    sc.badge(1, 2, 2, dx=17, dy=0)
    sc.badge(2, 0, 3)
    sc.badge(1, 7, 4, center=True)
    out.append(save(sc.crop(), 'gui_2_ings.png'))
    sc = cook_scene('season')
    sc.badge(0, 5, 1)
    sc.badge(0, 6, 2)
    sc.badge(1, 2, 3, dx=17, dy=0)
    sc.badge(4, 4, 4)
    out.append(save(sc.crop(), 'gui_3_season.png'))
    sc = cook_scene('fire', step=4)
    sc.badge(3, 1, 1, dx=8, dy=4)
    sc.badge(4, 4, 2)
    out.append(save(sc.crop(), 'gui_4_fire.png'))
    # 火候条四种落点：只截火候条 + 开火牌
    for name, step in (('raw', 8), ('normal', 22), ('perfect', 24), ('burnt', 32)):
        sc = cook_scene('fire', step=step)
        x0, y0 = (sc.gx + 44) * S, (sc.gy + 70) * S
        im = sc.cv.crop((x0, y0, (sc.gx + 214) * S, (sc.gy + 91) * S))
        out.append(save(im, f'heat_{name}.png'))
    sc = cook_scene('done')
    sc.badge(1, 0, 1)
    sc.inv(3, 0, dish_icon('plate', 'meat', 'petal', 'perfect', 0xC8321E), 3)
    x, y = sc.cx + 8, sc.cy + 197
    sc.badges.append((x - 5, y - 5, 2))
    out.append(save(sc.crop(top_only=False), 'gui_5_done.png'))
    return out


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('gui', 'all'):
        for p in gui_shots():
            print(p)


# ---------------------------------------------------------------- 厨具：3D + 和人比大小

FURN = ['stove', 'steamer', 'claypot', 'grill', 'oven', 'crock', 'tea_table', 'juicer', 'millstone', 'brew_vat', 'still', 'barrel',
        'square_table', 'tea_stand', 'wine_rack']


def box(x0, y0, z0, x1, y1, z1, rgb, faces=('up', 'north', 'south', 'west', 'east')):
    s = np.zeros((2, 2, 4), np.uint8)
    s[...] = (*rgb, 255)
    out = []
    for f in faces:
        TL, TR, BL = (np.array(p, float) for p in frender.face_corners((x0, y0, z0), (x1, y1, z1), f))
        n = np.cross(TR - TL, BL - TL)
        n = -n / np.linalg.norm(n)
        out.append((TL, TR, BL, s, n, f))
    return out


def player_quads(x, z, k=0.9, rgb=(120, 136, 152)):
    """站着的人（原版玩家比例，高 32×0.9 ≈ 1.8 格），脚在 (x, 0, z)，面朝北。"""
    q = []
    u = k
    q += box(x - 4 * u, 0, z - 2 * u, x, 12 * u, z + 2 * u, rgb)               # 左腿
    q += box(x, 0, z - 2 * u, x + 4 * u, 12 * u, z + 2 * u, rgb)               # 右腿
    q += box(x - 4 * u, 12 * u, z - 2 * u, x + 4 * u, 24 * u, z + 2 * u, rgb)  # 身子
    q += box(x - 8 * u, 12 * u, z - 2 * u, x - 4 * u, 24 * u, z + 2 * u, rgb)  # 左臂
    q += box(x + 4 * u, 12 * u, z - 2 * u, x + 8 * u, 24 * u, z + 2 * u, rgb)  # 右臂
    q += box(x - 4 * u, 24 * u, z - 4 * u, x + 4 * u, 32 * u, z + 4 * u, rgb)  # 头
    return q


def floor_quads(cells, rgb=(214, 200, 172)):
    """地上一格一格的浅色地砖（看得出占几格）。"""
    s = np.zeros((16, 16, 4), np.uint8)
    s[...] = (*rgb, 255)
    s[0, :, :3] = s[-1, :, :3] = s[:, 0, :3] = s[:, -1, :3] = (186, 168, 136)
    out = []
    for cx, cz in cells:
        x0, z0 = cx * 16, cz * 16
        TL, TR, BL = (np.array(p, float) for p in ((x0, 0, z0), (x0 + 16, 0, z0), (x0, 0, z0 + 16)))
        out.append((TL, TR, BL, s, np.array([0., 1., 0.]), 'up'))
    return out


def furn_quads(k):
    mj = os.path.join(A, 'models', 'item', f'pd_{k}_3d.json')
    d = json.load(open(mj))
    tx = next(iter(d['textures'].values())).split(':')[1]
    return frender.model_quads(d, Image.open(os.path.join(A, 'textures', tx + '.png')))


def furn_shots():
    out = []
    for k in FURN:
        qs = furn_quads(k)
        pts = np.array([p for q in qs for p in q[:3]])
        lo, hi = pts.min(0), pts.max(0)
        cells = {(cx, cz) for cx in range(int(lo[0] // 16), int(math.ceil(hi[0] / 16))) for cz in range(int(lo[2] // 16), int(math.ceil(hi[2] / 16)))}
        pc = (min(c[0] for c in cells) - 1, max(c[1] for c in cells) + 1)   # 斜对角那一格 = 画面右边，远近一样，不挡家具
        cells.add(pc)
        px, pz = pc[0] * 16 + 8, pc[1] * 16 + 8
        img = frender.render([qs, player_quads(px, pz), floor_quads(sorted(cells))], scale=6, cam=frender.Camera(45, 30), pad=4, outline=None)
        out.append(save(img, f'furn_{k}.png'))
    return out


# ---------------------------------------------------------------- 图标（16×16 原大，页面上 CSS 像素放大）

VANILLA_ICONS = ['beef', 'porkchop', 'mutton', 'rabbit', 'chicken', 'egg', 'cod', 'salmon', 'pufferfish', 'tropical_fish', 'wheat', 'bread', 'potato',
                 'carrot', 'beetroot', 'kelp', 'dried_kelp', 'brown_mushroom', 'red_mushroom', 'apple', 'melon_slice', 'sweet_berries', 'glow_berries',
                 'sugar', 'honey_bottle', 'cocoa_beans', 'milk_bucket', 'nether_wart', 'poisonous_potato', 'spider_eye', 'fermented_spider_eye',
                 'rotten_flesh', 'suspicious_stew', 'pink_petals', 'glowstone_dust', 'amethyst_shard', 'slime_ball', 'chorus_fruit', 'feather',
                 'firework_star', 'crimson_fungus', 'warped_fungus', 'wither_rose', 'snowball', 'ender_eye', 'paper', 'blaze_powder', 'campfire',
                 'gold_nugget', 'charcoal']
EFFECTS = ['strength', 'water_breathing', 'speed', 'night_vision', 'jump_boost', 'saturation', 'poison', 'nausea', 'hunger', 'weakness', 'slowness']

# 页面上用到的私房菜 / 饮背包图标：文件名 → (容器, 底座, 点缀, 品质, 酱色 / 酒色, 是饮品)
DISH_ICONS = {
    'walk': ('plate', 'meat', 'petal', 'none', 0xC8321E, False),
    'walk_perfect': ('plate', 'meat', 'petal', 'perfect', 0xC8321E, False),
    'stew_perfect': ('claypot', 'meat.veg', 'none', 'perfect', 0xD9963A, False),
    'stew_normal': ('claypot', 'meat.veg', 'none', 'none', 0xD9963A, False),
    'stew_burnt': ('claypot', 'meat.veg', 'none', 'burnt', 0x2A2018, False),
    'steam': ('basket', 'seafood.veg', 'none', 'none', 0xE8E2D0, False),
    'tea': ('gaiwan', 'liquid.tea', 'petal', 'none', 0x9DB86A, True),
    'ricewine': ('jar', 'liquid.grain', 'none', 'none', 0xE8C07A, True),
    'dark': ('plate', 'dark.veg', 'none', 'none', 0xE8E2D0, False),
    'poison': ('paper', 'seafood.veg', 'none', 'none', 0xD9963A, False),
    'poison_cake': ('paper', 'sweet.veg', 'none', 'none', 0xE0683C, False),
    'juice': ('glass', 'liquid.fruit', 'ice', 'none', 0xE8574A, True),
    'grow_cake': ('paper', 'sweet', 'grow', 'none', 0xD9963A, False),
    'skewer': ('skewer', 'poultry.veg', 'sparkle', 'none', 0xD9963A, False),
    'bowl': ('bowl', 'grain.veg', 'none', 'none', 0xE8E2D0, False),
    'distill': ('bottle', 'liquid.alcohol', 'none', 'none', 0xF2EEDC, True),
    'woodcup': ('woodcup', 'liquid.dairy', 'none', 'none', 0xEEE6D0, True),
    'glaze': ('glaze', 'liquid.fruit', 'none', 'perfect', 0xE8C07A, True),
    'wine_fruit': ('jar', 'liquid.fruit', 'none', 'none', 0xE8C07A, True),
    'wine_sweet': ('jar', 'liquid.sweet', 'none', 'none', 0xE8C07A, True),
}


def icons():
    out = []
    for n in VANILLA_ICONS:
        p = os.path.join(ROOT, 'images', 'mc', 'item', n + '.png')
        if not os.path.exists(p):
            vtex(n).save(p)
            out.append(p)
    os.makedirs(os.path.join(ROOT, 'images', 'mc', 'effect'), exist_ok=True)
    for n in EFFECTS:
        p = os.path.join(ROOT, 'images', 'mc', 'effect', n + '.png')
        Image.open(f'{VAN}/mob_effect/{n}.png').convert('RGBA').save(p)
        out.append(p)
    for n in ('crop_star_pepper', 'crop_moon_herb', 'ui_star_full'):
        p = os.path.join(ROOT, 'images', 'items', n + '.png')
        if not os.path.exists(p):
            tex(n).save(p)
            out.append(p)
    for k, (c, b, g, q, t, dr) in DISH_ICONS.items():
        out.append(save(dish_icon(c, b, g, q, t, dr), f'i/{k}.png'))
    return out


# ---------------------------------------------------------------- 菜的 3D（摆上桌的样子）

def shift(qs, dx=0, dy=0, dz=0):
    o = np.array([dx, dy, dz], float)
    return [(TL + o, TR + o, BL + o, sub, n, f) for TL, TR, BL, sub, n, f in qs]


def dish_q(key, bites=3):
    c, b, g, q, t, dr = DISH_ICONS[key]
    return PP.placed_quads('pd_drink' if dr else 'pd_dish', [c, b, g, q, str(bites)], t)


def hero():
    """一张八仙桌摆香辣肉（完美），一张八仙桌摆砂锅，小茶几上一碗抹茶。"""
    L = [furn_quads('square_table'), shift(dish_q('walk_perfect'), 0, 13, 0),
         shift(furn_quads('square_table'), 16, 0, 0), shift(dish_q('stew_normal'), 16, 13, 0),
         shift(furn_quads('tea_stand'), 32, 0, 0), shift(dish_q('tea'), 32, 10, 0)]
    return save(frender.render(L, scale=7, cam=frender.Camera(200, 30), pad=4, outline=None), 'hero.png')


def dish_shots():
    out = [hero()]
    for k in ('stew_perfect', 'stew_normal', 'stew_burnt', 'steam', 'tea', 'ricewine', 'dark', 'poison', 'poison_cake'):
        img = frender.render([dish_q(k)], scale=9, cam=frender.Camera(45, 30), pad=2, outline=None)
        out.append(save(img, f'dish_{k}.png'))
    return out


SAUCES = [('清淡', 0xE8E2D0), ('辣', 0xC8321E), ('甜', 0xD9963A), ('酸', 0xE0683C), ('咸鲜', 0x7A4A2A), ('麻', 0xA0402A), ('茶香', 0x8AB04A),
          ('暖', 0xB86A32), ('清凉', 0x9AD8C8), ('浓香', 0x3A2A1E), ('糊了', 0x2A2018)]
DCONT = [('plate', '白瓷圆盘'), ('basket', '竹编小笼'), ('claypot', '迷你砂锅'), ('skewer', '竹签托盘'), ('paper', '油纸包'), ('bowl', '粗陶碗'), ('lacquer', '漆木食盒')]
DRCONT = [('gaiwan', '盖碗'), ('woodcup', '木杯'), ('glass', '玻璃杯'), ('jar', '小酒坛'), ('bottle', '方酒瓶'), ('gourd', '葫芦'), ('glaze', '琉璃盏')]
DMAINS = [('meat', '红烧肉块'), ('poultry', '烤鸡'), ('seafood', '整条鱼'), ('grain', '米饭'), ('veg', '青菜'), ('mushroom', '香菇'), ('fruit', '草莓'),
          ('sweet', '夹层蛋糕'), ('tea', '抹茶麻薯'), ('dairy', '豆腐'), ('dark', '黑暗料理')]
DRMAINS = [('fruit', '橙红'), ('tea', '茶绿'), ('dairy', '奶白'), ('grain', '米黄'), ('sweet', '樱粉'), ('veg', '青绿'), ('alcohol', '酒红'), ('mushroom', '栗褐'),
           ('meat', '琥珀'), ('poultry', '金黄'), ('seafood', '海蓝')]
INK = (78, 50, 38, 255)


def grid_sheet(rows, cols, cell_fn, name, k=3, label_w=96, head_h=30):
    """一张图：每行一个容器，每列一种酱色 / 样子；图标原大 ×k（整数倍最近邻）。"""
    f = ImageFont.truetype(FONTP, 12)
    cw = 16 * k + 6
    W = label_w + len(cols) * cw + 4
    H = head_h + len(rows) * cw + 4
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    for j, (_, lab) in enumerate(cols):
        x = label_w + j * cw + cw // 2
        if len(lab) <= 2:
            w = d.textlength(lab, font=f)
            d.text((x - w / 2, head_h - 16), lab, font=f, fill=INK)
        else:  # 长名字竖着写，免得挤在一起
            for t, ch in enumerate(lab[:4]):
                w = d.textlength(ch, font=f)
                d.text((x - w / 2, head_h - 16 - (len(lab[:4]) - 1 - t) * 12), ch, font=f, fill=INK)
    for i, (rk, rl) in enumerate(rows):
        y = head_h + i * cw
        d.text((4, y + cw // 2 - 7), rl, font=f, fill=INK)
        for j, (ck, _) in enumerate(cols):
            x = label_w + j * cw
            d.rectangle([x + 1, y + 1, x + cw - 2, y + cw - 2], fill=(227, 204, 159, 255))
            ic = cell_fn(rk, ck)
            im.alpha_composite(up(ic, k), (x + 3, y + 3))
    return save(im, name)


def look_sheets():
    out = []
    sauce_cols = [(t, lab) for lab, t in SAUCES]
    sauce_rows = [(t, lab) for lab, t in SAUCES]
    short = {'plate': '瓷盘', 'basket': '竹笼', 'claypot': '砂锅', 'skewer': '竹签', 'paper': '油纸', 'bowl': '陶碗', 'lacquer': '食盒',
             'gaiwan': '盖碗', 'woodcup': '木杯', 'glass': '玻璃', 'jar': '酒坛', 'bottle': '方瓶', 'gourd': '葫芦', 'glaze': '琉璃'}
    DC = [(c, short[c]) for c, _ in DCONT]
    DR = [(c, short[c]) for c, _ in DRCONT]
    out.append(grid_sheet(sauce_rows, DC, lambda t, c: dish_icon(c, 'meat', 'none', 'burnt' if t == 0x2A2018 else 'none', t), 'look_dish_sauce.png',
                          k=2, label_w=40, head_h=24))
    out.append(grid_sheet(DRMAINS, DR, lambda m, c: dish_icon(c, 'liquid.' + m, 'none', 'none', 0xFFFFFF, True), 'look_drink.png',
                          k=2, label_w=40, head_h=24))
    for m, _ in DMAINS:
        out.append(save(dish_icon('plate', m, 'none', 'none', 0xD9963A), f'i/main_{m}.png'))
    sk = {'清淡': 'none', '辣': 'spicy', '甜': 'sweet', '酸': 'sour', '咸鲜': 'salty', '麻': 'numb', '茶香': 'bitter', '暖': 'warm', '清凉': 'cool',
          '浓香': 'rich'}
    for lab, t in SAUCES:
        if lab in sk:
            out.append(save(dish_icon('plate', 'meat', 'none', 'none', t), f'i/sauce_{sk[lab]}.png'))
    return out


# ---------------------------------------------------------------- 小插图：人形剪影（原版玩家比例 16×32）

BODY = (120, 136, 152, 255)
EDGE = (62, 72, 86, 255)


def figure(k=4, col=BODY):
    """正面站立的人形剪影，16×32 像素 × k；四肢之间有一条暗缝。"""
    m = Image.new('RGBA', (16, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.rectangle([4, 0, 11, 7], fill=col)       # 头
    d.rectangle([4, 8, 11, 19], fill=col)      # 身子
    d.rectangle([0, 8, 3, 19], fill=col)       # 左臂
    d.rectangle([12, 8, 15, 19], fill=col)     # 右臂
    d.rectangle([4, 20, 11, 31], fill=col)     # 腿
    dk = tuple(int(c * .72) for c in col[:3]) + (255,)
    d.line([(7, 20), (7, 31)], fill=dk)
    d.line([(3, 8), (3, 19)], fill=dk)
    d.line([(12, 8), (12, 19)], fill=dk)
    d.line([(4, 8), (11, 8)], fill=dk)
    return up(m, k)


def outline(im, w, col):
    a = np.asarray(im)[..., 3] > 0
    o = a.copy()
    for dx in range(-w, w + 1):
        for dy in range(-w, w + 1):
            o |= np.roll(np.roll(a, dy, 0), dx, 1)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    arr = np.zeros((*a.shape, 4), np.uint8)
    arr[o & ~a] = col
    out = Image.fromarray(arr, 'RGBA')
    out.alpha_composite(im)
    return out


def pad(im, p):
    o = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0))
    o.alpha_composite(im, (p, p))
    return o


def ground(w, h=8):
    g = Image.new('RGBA', (w, h), (126, 170, 82, 255))
    d = ImageDraw.Draw(g)
    d.rectangle([0, 3, w, h], fill=(134, 96, 67, 255))
    for x in range(0, w, 8):
        d.rectangle([x, 3, x + 3, 4], fill=(126, 170, 82, 255))
    return g


def size_pic():
    figs = [(3, 'warped_fungus'), (4, None), (5, 'crimson_fungus')]
    W, H, gap = 3 * 80 + 2 * 28 + 24, 160 + 48 + 10, 28
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x = 12
    base = H - 10
    for k, icon in figs:
        f = outline(pad(figure(k), 2), 2, EDGE)
        im.alpha_composite(f, (x + (80 - f.width) // 2 + 2, base - f.height + 2))
        if icon:
            ic = up(vtex(icon), 2)
            im.alpha_composite(ic, (x + (80 - 32) // 2 + 2, base - f.height - 34))
        x += 80 + gap
    im.alpha_composite(ground(W, 10), (0, base))
    return save(im, 'fx_size.png')


def glow_pic():
    W, H = 200, 180
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 10, fill=(38, 32, 54, 255))
    for i in range(14):   # 夜空星星
        x, y = (37 * i * 7) % (W - 10) + 5, (23 * i * 5) % 70 + 6
        d.rectangle([x, y, x + 1, y + 1], fill=(220, 220, 255, 255))
    f = outline(pad(figure(4), 4), 3, (255, 255, 255, 255))
    im.alpha_composite(f, ((W - f.width) // 2 - 20, H - f.height - 4))
    ic = up(vtex('glowstone_dust'), 3)
    im.alpha_composite(ic, (W - 62, 18))
    d.rectangle([0, H - 10, W - 1, H - 1], fill=(60, 52, 78, 255))
    return save(im, 'fx_glow.png')


def petal_pic():
    W, H = 260, 170
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    f = outline(pad(figure(4), 2), 2, EDGE)
    im.alpha_composite(f, (W - f.width - 30, H - 10 - f.height + 2))
    d = ImageDraw.Draw(im)
    pink = [(255, 183, 213, 255), (247, 140, 186, 255), (255, 214, 230, 255)]
    import random
    rnd = random.Random(4)
    for i in range(46):   # 身后飘一路樱花瓣
        x = rnd.randint(6, W - 100)
        y = rnd.randint(40, H - 14) if rnd.random() < .5 else H - 14 - rnd.randint(0, 10)
        s = rnd.choice((3, 4, 4, 5))
        d.rectangle([x, y, x + s, y + s - 1], fill=rnd.choice(pink))
    im.alpha_composite(ground(W, 10), (0, H - 10))
    ic = up(vtex('pink_petals'), 2)
    im.alpha_composite(ic, (8, 4))
    return save(im, 'fx_petal.png')


def feed_pic():
    W, H = 240, 190
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a = outline(pad(figure(4), 2), 2, EDGE)
    b = outline(pad(figure(4, (176, 140, 120, 255)), 2), 2, (96, 70, 58, 255))
    im.alpha_composite(a, (14, H - 10 - a.height + 2))
    im.alpha_composite(b, (W - b.width - 14, H - 10 - b.height + 2))
    dish = up(dish_icon('plate', 'meat', 'petal', 'none', 0xC8321E), 3)
    im.alpha_composite(dish, (W // 2 - 24, H - 10 - 128 + 32))
    heart = Image.open(os.path.join(ROOT, 'images', 'mc', 'heart.png')).convert('RGBA')
    hh = up(heart, max(1, 18 // heart.width))
    for (x, y) in ((W - 66, 6), (W - 40, 18), (W - 90, 20)):
        im.alpha_composite(hh, (x, y))
    im.alpha_composite(ground(W, 10), (0, H - 10))
    return save(im, 'fx_feed.png')


DRUNK = [((242, 193, 78), 3), ((232, 135, 58), 3), ((201, 80, 143), 2), ((125, 75, 176), 2)]


def drunk_pic():
    f = ImageFont.truetype(FONTP, 12)
    cell, gap = 26, 4
    W = 10 * (cell + gap) + 16
    H = cell + 40
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    i = 0
    for col, n in DRUNK:
        for _ in range(n):
            x = 8 + i * (cell + gap)
            d.rectangle([x, 6, x + cell - 1, 6 + cell - 1], fill=(*col, 255), outline=(66, 43, 35, 255), width=2)
            d.rectangle([x + 3, 9, x + 8, 11], fill=(255, 255, 255, 120))
            t = str(i + 1)
            w = d.textlength(t, font=f)
            d.text((x + cell / 2 - w / 2, 6 + cell + 6), t, font=f, fill=INK)
            i += 1
    return save(im, 'drunk_bar.png')


def drunk_sleep_pic():
    W, H = 200, 90
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    f = outline(pad(figure(3), 2), 2, EDGE).rotate(90, expand=True)
    im.alpha_composite(f, (20, H - 10 - f.height + 2))
    fz = ImageFont.truetype(FONTP, 24)
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    for i, (s, sz) in enumerate((('Z', 12), ('z', 12), ('Z', 24))):
        d.text((132 + i * 18, 34 - i * 14), s, font=ImageFont.truetype(FONTP, sz), fill=(125, 75, 176, 255))
    im.alpha_composite(ground(W, 10), (0, H - 10))
    return save(im, 'drunk_sleep.png')


def menu_gui():
    sc = Scene(['pd_menu'], '阿鼠的私房小馆 · 菜单')
    sc.item(0, 4, tex('ui_menu_board'))
    for i, k in enumerate(['walk', 'stew_normal', 'steam', 'grow_cake', 'skewer', 'tea', 'juice', 'ricewine']):
        c, b, g, q, t, dr = DISH_ICONS[k]
        sc.item(1 + i // 9, i % 9, dish_icon(c, b, g, q, t, dr))
    sc.item(5, 4, tex('ui_back_arrow'))
    return save(sc.crop(top_only=True), 'gui_menu.png')


def book_gui():
    sc = Scene(['pd_book'], '私房配方本 · 菜 4/6 · 饮 2/6')
    for i, k in enumerate(['walk', 'stew_normal', 'steam', 'grow_cake', 'tea', 'ricewine']):
        c, b, g, q, t, dr = DISH_ICONS[k]
        sc.item(0, i, dish_icon(c, b, g, q, t, dr))
    sc.item(5, 4, tex('ui_back_arrow'))
    return save(sc.crop(top_only=True), 'gui_book.png')


def barrel_gui(years=6):
    sc = Scene(['pd_barrel'], '陈酿木桶 · 已陈 %d 年' % years)
    c, b, g, q, t, dr = DISH_ICONS['ricewine']
    sc.item(1, 4, dish_icon(c, b, g, q, t, dr), 3)
    sc.item(2, 4, tex('ui_pd_age'), years)
    sc.item(3, 4, tex('ui_pd_unseal'))
    for col in range(9):
        cols = [UP.C_AGED if (col * 4 + k + 0.5) / 36.0 <= years / 10.0 else UP.C_EMPTY for k in range(4)]
        sc.heat(4, col, cols, [''] * 4)
    sc.item(5, 4, tex('ui_back_arrow'))
    sc.item(5, 7, tex('ui_pd_help'))
    return save(sc.crop(top_only=True), 'gui_barrel.png')


def custom_gui(drink=False):
    if drink:
        sc = Scene(['pd_custom_drink', 'pd_banner_juice'], '家常草莓果汁')
    else:
        sc = Scene(['pd_custom_dish', 'pd_banner_stir'], '香辣肉末肉片小炒')
    sc.item(0, 0, tex('ui_pd_brush'))
    sc.item(0, 7, tex('ui_pd_fire'))
    sc.item(0, 8, tex('ui_pd_tab_custom'))
    if drink:
        sc.item(1, 1, UP.layered('pd/i_l_glass'))
        sc.item(2, 1, dish_icon('glass', 'liquid.fruit', 'none', 'none', 0xFFFFFF, True))
        sc.item(2, 4, dish_icon('glass', 'liquid.fruit', 'ice', 'none', 0xFFFFFF, True), scale=UP.U.BIG_SCALE)
    else:
        sc.item(1, 1, UP.layered('pd/i_c_plate_back', 'pd/i_c_plate_front'))
        sc.item(2, 1, tex('pd/i_b_plate_meat_food'))
        sc.item(3, 1, dish_icon('plate', 'meat', 'none', 'none', 0xC8321E))
        sc.item(2, 4, dish_icon('plate', 'meat', 'petal', 'none', 0xC8321E), scale=UP.U.BIG_SCALE)
    sc.item(1, 8, tex('ui_pd_eye_on'))
    sc.item(2, 8, tex('ui_pd_menu_add'))
    sc.item(3, 8, tex('ui_pd_card_copy'))
    UP.bar(sc)
    return save(sc.crop(top_only=True), 'gui_custom_drink.png' if drink else 'gui_custom_dish.png')


def misc():
    return [custom_gui(False), custom_gui(True), size_pic(), glow_pic(), petal_pic(), feed_pic(), drunk_pic(), drunk_sleep_pic(), menu_gui(), book_gui(), barrel_gui()]


if __name__ == '__main__' and len(sys.argv) > 1:
    w = sys.argv[1]
    res = []
    if w in ('furn', 'all'):
        res += furn_shots()
    if w in ('icons', 'all'):
        res += icons()
    if w in ('dish', 'all'):
        res += dish_shots() + look_sheets()
    if w in ('misc', 'all'):
        res += misc()
    for p in res:
        print(p)
