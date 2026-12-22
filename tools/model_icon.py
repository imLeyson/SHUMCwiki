#!/usr/bin/env python3
"""把材质包里的 3D 物品模型（Minecraft JSON 模型 elements）画成背包里那样的小图标。

用法：python3 tools/model_icon.py <材质包 assets/shumc 目录> <物品模型 id> <输出.png> [尺寸]
gen_items.py 给没有平面贴图、百科里也没有渲染图的 3D 物品（家具、帽饰、背饰、茶托……）调用。
画法：按模型 display.gui 的旋转（没有就用方块默认的 30 / 225 / 0）正交投影，每个面按贴图 uv 仿射贴上去，
从后往前画；上面亮、侧面暗一点（和游戏里背包图标的光照差不多）。不处理半透明排序和动画，只取贴图第一帧。
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

VANILLA = os.environ.get('VANILLA', '/tmp/vanilla') + '/assets/minecraft'


class Pack:
    def __init__(self, root):
        self.root = root      # …/assets/shumc
        self.cache = {}

    def model(self, ref, depth=0):
        ns, path = ref.split(':', 1) if ':' in ref else ('minecraft', ref)
        f = os.path.join(self.root, 'models', path + '.json') if ns == 'shumc' else os.path.join(VANILLA, 'models', path + '.json')
        if not os.path.exists(f) or depth > 10:
            return {}
        j = json.load(open(f))
        if 'parent' in j:
            p = self.model(j['parent'], depth + 1)
            tex = dict(p.get('textures', {}))
            tex.update(j.get('textures', {}))
            out = dict(p)
            out.update(j)
            out['textures'] = tex
            if 'elements' not in j and 'elements' in p:
                out['elements'] = p['elements']
            disp = dict(p.get('display', {}))
            disp.update(j.get('display', {}))
            out['display'] = disp
            return out
        return j

    def texture(self, ref):
        if ref in self.cache:
            return self.cache[ref]
        ns, path = ref.split(':', 1) if ':' in ref else ('minecraft', ref)
        f = os.path.join(self.root, 'textures', path + '.png') if ns == 'shumc' else os.path.join(VANILLA, 'textures', path + '.png')
        im = None
        if os.path.exists(f):
            im = Image.open(f).convert('RGBA')
            if im.height > im.width and im.height % im.width == 0:   # 动画贴图取第一帧
                im = im.crop((0, 0, im.width, im.width))
        self.cache[ref] = im
        return im


def item_model_ref(pack, item_id):
    f = os.path.join(pack.root, 'items', item_id + '.json')
    if not os.path.exists(f):
        return None
    j = json.load(open(f))

    def first(m):
        if not isinstance(m, dict):
            return None
        if 'model' in m and isinstance(m['model'], str):
            return m['model']
        for k in ('on_false', 'fallback', 'on_true'):
            r = first(m.get(k))
            if r:
                return r
        for k in ('cases', 'entries'):
            for c in m.get(k) or []:
                r = first(c.get('model'))
                if r:
                    return r
        return None
    return first(j.get('model'))


def rot(v, axis, ang, origin):
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    x, y, z = v[0] - origin[0], v[1] - origin[1], v[2] - origin[2]
    if axis == 'x':
        y, z = y * c - z * s, y * s + z * c
    elif axis == 'y':
        x, z = x * c + z * s, -x * s + z * c
    else:
        x, y = x * c - y * s, x * s + y * c
    return (x + origin[0], y + origin[1], z + origin[2])


# 每个面的四个角（按贴图 uv 的左上、右上、右下、左下）
def face_corners(fr, to, face):
    x0, y0, z0 = fr
    x1, y1, z1 = to
    return {
        'north': [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)],
        'south': [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
        'west': [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
        'east': [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)],
        'up': [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
        'down': [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)],
    }[face]


def auto_uv(fr, to, face):
    x0, y0, z0 = fr
    x1, y1, z1 = to
    return {'north': [16 - x1, 16 - y1, 16 - x0, 16 - y0], 'south': [x0, 16 - y1, x1, 16 - y0], 'west': [z0, 16 - y1, z1, 16 - y0],
            'east': [16 - z1, 16 - y1, 16 - z0, 16 - y0], 'up': [x0, z0, x1, z1], 'down': [x0, 16 - z1, x1, 16 - z0]}[face]


SHADE = {'up': 1.0, 'down': 0.5, 'north': 0.8, 'south': 0.8, 'east': 0.62, 'west': 0.62}


def render(pack, model_ref, size=128, gui=None):
    m = pack.model(model_ref)
    els = m.get('elements')
    if not els:
        return None
    tex = m.get('textures', {})

    def resolve(r, d=0):
        while isinstance(r, str) and r.startswith('#') and d < 10:
            r = tex.get(r[1:])
            d += 1
        return r
    g = gui or (m.get('display', {}).get('gui', {}) or {}).get('rotation') or [30, 225, 0]
    rx, ry, rz = [math.radians(a) for a in g]

    def view(p):
        x, y, z = p[0] - 8, p[1] - 8, p[2] - 8
        # Minecraft ItemTransform：rotationXYZ → 先 Z 再 Y 再 X
        c, s = math.cos(rz), math.sin(rz)
        x, y = x * c - y * s, x * s + y * c
        c, s = math.cos(ry), math.sin(ry)
        x, z = x * c + z * s, -x * s + z * c
        c, s = math.cos(rx), math.sin(rx)
        y, z = y * c - z * s, y * s + z * c
        return (x, -y, z)

    faces = []
    for e in els:
        fr, to = e['from'], e['to']
        r = e.get('rotation')
        for fname, f in (e.get('faces') or {}).items():
            t = pack.texture(resolve(f.get('texture', '')) or '') if f.get('texture') else None
            if t is None:
                continue
            cs = face_corners(fr, to, fname)
            if r and r.get('angle'):
                cs = [rot(p, r.get('axis', 'y'), r['angle'], r.get('origin', [8, 8, 8])) for p in cs]
            vs = [view(p) for p in cs]
            # 法线朝向（看不到的背面跳过）
            ax, ay = vs[1][0] - vs[0][0], vs[1][1] - vs[0][1]
            bx, by = vs[3][0] - vs[0][0], vs[3][1] - vs[0][1]
            cross = ax * by - ay * bx
            if abs(cross) < 1e-6:
                continue
            uv = f.get('uv') or auto_uv(fr, to, fname)
            depth = sum(v[2] for v in vs) / 4
            faces.append((depth, vs, uv, f.get('rotation', 0), t, fname, cross))
    if not faces:
        return None
    # 判断哪一侧是正面：up 面在 30° 俯视下一定看得到
    ref = [f for f in faces if f[5] == 'up']
    sign = 1 if not ref or ref[0][6] > 0 else -1
    faces = [f for f in faces if f[6] * sign > 0]
    xs = [v[0] for f in faces for v in f[1]]
    ys = [v[1] for f in faces for v in f[1]]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    S = size * 4
    k = (S * 0.9) / max(w, h, 1e-3)
    ox = S / 2 - (min(xs) + max(xs)) / 2 * k
    oy = S / 2 - (min(ys) + max(ys)) / 2 * k
    canvas = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    for depth, vs, uv, frot, t, fname, _ in sorted(faces, key=lambda f: f[0]):
        P = [(v[0] * k + ox, v[1] * k + oy) for v in vs]
        tw, th = t.size
        u0, v0, u1, v1 = [c * tw / 16 for c in uv[:2]] + [c * tw / 16 for c in uv[2:]]
        T = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        n = (frot // 90) % 4
        T = T[n:] + T[:n]
        # 画布 → 贴图 的仿射：用 P0、P1、P3 三点解
        (x0, y0), (x1, y1), (x3, y3) = P[0], P[1], P[3]
        (s0, t0), (s1, t1), (s3, t3) = T[0], T[1], T[3]
        det = (x1 - x0) * (y3 - y0) - (x3 - x0) * (y1 - y0)
        if abs(det) < 1e-6:
            continue
        # 解 [s] = a x + b y + c
        a = ((s1 - s0) * (y3 - y0) - (s3 - s0) * (y1 - y0)) / det
        b = ((s3 - s0) * (x1 - x0) - (s1 - s0) * (x3 - x0)) / det
        c = s0 - a * x0 - b * y0
        d = ((t1 - t0) * (y3 - y0) - (t3 - t0) * (y1 - y0)) / det
        e_ = ((t3 - t0) * (x1 - x0) - (t1 - t0) * (x3 - x0)) / det
        f_ = t0 - d * x0 - e_ * y0
        src = t
        sh = SHADE.get(fname, 0.8)
        if sh < 1:
            r_, g_, b_, a_ = src.split()
            r_, g_, b_ = [ch.point(lambda p, sh=sh: int(p * sh)) for ch in (r_, g_, b_)]
            src = Image.merge('RGBA', (r_, g_, b_, a_))
        layer = src.transform((S, S), Image.AFFINE, (a, b, c, d, e_, f_), resample=Image.NEAREST)
        mask = Image.new('L', (S, S), 0)
        ImageDraw.Draw(mask).polygon(P, fill=255)
        la = layer.split()[3]
        from PIL import ImageChops
        mask = ImageChops.multiply(mask, la)
        canvas.paste(layer, (0, 0), mask)
    return canvas.resize((size, size), Image.LANCZOS)


def icon(pack_root, item_id, out, size=128):
    pack = Pack(pack_root)
    ref = item_model_ref(pack, item_id)
    if not ref:
        return False
    im = render(pack, ref, size)
    if im is None or im.getbbox() is None:
        return False
    im.save(out)
    return True


if __name__ == '__main__':
    ok = icon(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 128)
    print(sys.argv[2], 'ok' if ok else 'no 3D model')
