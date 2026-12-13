#!/usr/bin/env python3
"""原版物品 / 方块图标：物品取原版贴图，方块按模型 JSON 画成等轴 3D 小图（三面：顶 / 左 / 右，左右面压暗）。

贴图来源：Minecraft 26.3 客户端 jar（assets/minecraft/textures、models），解到 /tmp/vanilla。
输出：images/mc/item/<id>.png（原样 16×16）、images/mc/block/<id>.png（等轴 128×128）。
"""
import json
import os

from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAN = os.environ.get('VANILLA', '/tmp/vanilla') + '/assets/minecraft'
TINT = {  # 原版里靠生物群系上色的灰度贴图
    'grass_block_top': (124, 189, 107), 'grass_block_side_overlay': (124, 189, 107),
    'oak_leaves': (119, 171, 47), 'birch_leaves': (128, 167, 85), 'spruce_leaves': (97, 153, 97),
    'jungle_leaves': (89, 174, 48), 'acacia_leaves': (174, 164, 42), 'dark_oak_leaves': (89, 174, 48),
    'mangrove_leaves': (146, 192, 89), 'vine': (119, 171, 47), 'lily_pad': (32, 128, 48),
}


def _load_model(name, depth=0):
    p = f'{VAN}/models/{name.replace("minecraft:", "")}.json'
    if not os.path.exists(p) or depth > 8:
        return {}, None
    m = json.load(open(p))
    tex, parent = dict(m.get('textures', {})), m.get('parent')
    if parent:
        ptex, pparent = _load_model(parent, depth + 1)
        ptex.update(tex)
        tex = ptex
        base = pparent or parent
    else:
        base = name
    return tex, (parent if parent and 'block/' in parent and not parent.endswith('/block') else base)


def _resolve(tex, key, depth=0):
    v = tex.get(key)
    while isinstance(v, str) and v.startswith('#') and depth < 8:
        v = tex.get(v[1:])
        depth += 1
    return v


def _tex(ref):
    if not ref:
        return None
    n = ref.replace('minecraft:', '')
    p = f'{VAN}/textures/{n}.png'
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert('RGBA')
    if im.height > im.width:  # 动画贴图取第一帧
        im = im.crop((0, 0, im.width, im.width))
    short = os.path.basename(n)
    if short in TINT:
        r, g, b = TINT[short]
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                pr, pg, pb, pa = px[x, y]
                px[x, y] = (pr * r // 255, pg * g // 255, pb * b // 255, pa)
    return im


def faces_for(block):
    tex, _ = _load_model('block/' + block)
    if not tex:
        return None
    get = lambda *ks: next((_tex(_resolve(tex, k)) for k in ks if _resolve(tex, k) and _tex(_resolve(tex, k))), None)
    top = get('up', 'top', 'end', 'all', 'texture', 'particle')
    side_l = get('south', 'front', 'side', 'all', 'texture', 'particle')
    side_r = get('east', 'side', 'all', 'texture', 'particle')
    if block == 'grass_block':
        side = _tex('block/grass_block_side')
        side_l = side_r = side
    if not (top and side_l and side_r):
        return None
    return top, side_l, side_r


def _face(canvas, img, O, U, V, shade):
    s = 16
    img = img.resize((s, s), Image.NEAREST)
    if shade != 1:
        rgb = ImageEnhance.Brightness(img.convert('RGB')).enhance(shade)
        rgb.putalpha(img.getchannel('A'))
        img = rgb
    # 输出 (x, y) = O + u*U/s + v*V/s  →  反解 (u, v)
    a, b, c, d = U[0] / s, V[0] / s, U[1] / s, V[1] / s
    det = a * d - b * c
    ia, ib, ic, id_ = d / det, -b / det, -c / det, a / det
    data = (ia, ib, -(ia * O[0] + ib * O[1]), ic, id_, -(ic * O[0] + id_ * O[1]))
    layer = img.transform(canvas.size, Image.AFFINE, data, resample=Image.NEAREST)
    canvas.alpha_composite(layer)


def iso(block, size=128):
    f = faces_for(block)
    if not f:
        return None
    top, left, right = f
    S = size
    cv = Image.new('RGBA', (S, S))
    h = S * 0.25  # 顶面半高
    T, R, B, L = (S / 2, 1), (S - 3, h + 1), (S / 2, 2 * h + 1), (3, h + 1)
    down = (0, S - 2 * h - 3)
    _face(cv, left, L, (B[0] - L[0], B[1] - L[1]), down, 0.78)
    _face(cv, right, B, (R[0] - B[0], R[1] - B[1]), down, 0.6)
    _face(cv, top, L, (T[0] - L[0], T[1] - L[1]), (B[0] - L[0], B[1] - L[1]), 1.0)
    return cv


def vanilla_icon(vid):
    """返回网页里用的相对路径；画不出来返回 None。"""
    item_json = f'{VAN}/items/{vid}.json'
    model_ref = None
    if os.path.exists(item_json):
        j = json.load(open(item_json))
        m = j.get('model', {})
        model_ref = m.get('model') if isinstance(m, dict) else None
    # 物品模型直接指 item/ 贴图的：用平面贴图
    if model_ref and model_ref.replace('minecraft:', '').startswith('item/'):
        tex, _ = _load_model(model_ref.replace('minecraft:', ''))
        t = _resolve(tex, 'layer0')
        if t:
            src = _tex(t)
            if src:
                out = f'images/mc/item/{vid}.png'
                os.makedirs(os.path.join(ROOT, 'images/mc/item'), exist_ok=True)
                # 双层（如药水、皮革）只取第一层，够认就行
                src.save(os.path.join(ROOT, out))
                return out
    if os.path.exists(f'{VAN}/textures/item/{vid}.png'):
        out = f'images/mc/item/{vid}.png'
        os.makedirs(os.path.join(ROOT, 'images/mc/item'), exist_ok=True)
        _tex('item/' + vid).save(os.path.join(ROOT, out))
        return out
    blk = (model_ref or '').replace('minecraft:', '').replace('block/', '') or vid
    im = iso(blk) or iso(vid)
    if im:
        out = f'images/mc/block/{vid}.png'
        os.makedirs(os.path.join(ROOT, 'images/mc/block'), exist_ok=True)
        im.save(os.path.join(ROOT, out))
        return out
    return None


if __name__ == '__main__':
    import sys
    for v in sys.argv[1:]:
        print(v, vanilla_icon(v))
