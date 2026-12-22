#!/usr/bin/env python3
"""物品查询数据库：python3 tools/gen_items.py [SHUMC 仓库目录] → assets/items-db.json（+ 缺的贴图补进 images/items/）

每次插件发版后重跑（见 README「物品查询」）：
  1. bash tools/item_dump/run.sh <测试服> <JDK>   在本地 Paper 测试服里用线上同版本的 Cozy* JAR 导出
        tools/items-dump.json       每件真物品的名字 / 说明 / 模型 / PDC，和茶屋行情的出货底价
        tools/registries-dump.json  各插件枚举和静态表原样（配方、商店价、鱼区、家具价……）
  2. python3 tools/gen_items.py /path/to/SHUMC   合成 assets/items-db.json
  3. python3 tools/build_search.py               全站搜索带上物品
其余输入：
  - SHUMC 仓库：材质包贴图（补图标）、CozyGames 源码（小游戏道具）
  - tools/items_extra.json：手写的部分（茶签 / 星尘这类账户里的数、原版饵、个别物品的补充来源）
  - 百科各页：工作台合成格、村民交易式兑换表、信息框的「来源 / 用途」，以及自动找「讲这件东西的小节」做链接
"""
import glob
import html
import json
import os
import re
import shutil
import sys

import regex
from pypinyin import Style, lazy_pinyin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, 'tools')
EMO = regex.compile(r'[\p{Extended_Pictographic}\u2600-\u27BF\u2B00-\u2BFF\U0001F000-\U0001FAFF\uFE0F\u200D\u20E3]')
SYM = re.compile(r'^[\s◆◈\u2726\u273f\u25b6•·\-—>|/]+')


def clean(s):
    if s is None:
        return ''
    s = re.sub(r'\u2605+', lambda m: f'{len(m.group(0))} 星', str(s)).replace('\u2606', '')   # 星级先换成字，下面的 emoji 过滤会吃掉 \u2605
    s = EMO.sub('', str(s))
    s = re.sub(r'[\u2694\u2692\u26cf\u2699\u2728\u2744\u2600\u2602\u2615\u26c4\u26f0\u2693\u26a1\u2708\u2668\u2697\u2b50\u2b55\u2714\u2716\u2606\u2605\U0001f451]', lambda m: m.group(0) if m.group(0) in '\u2605\u2606' else '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    s = SYM.sub('', s).strip()
    return s


def cname(s):
    """物品名：去 emoji、去「[珍品]」这类品质前缀。"""
    s = re.sub(r'^\[[^\]]*\]\s*', '', str(s or ''))
    s = re.sub(r'^\U0001f451\s*珍品\s*', '', s)
    return clean(s).strip()


def load(p):
    return json.load(open(os.path.join(T, p), encoding='utf-8'))


DUMP = load('items-dump.json')
REG = load('registries-dump.json')
EXTRA = load('items_extra.json')
SHUMC = sys.argv[1] if len(sys.argv) > 1 else '/workspace/work/shumc-latest'
PACK = os.path.join(SHUMC, 'resource-pack/assets/shumc')

# ---------------------------------------------------------------- 线上配置（tools/live-config/，fetch_live_config.py 拷来，不进仓库）
# 代码里的价格 / 限购 / 开关只是缺省值，站长可以在线上 config.yml 改；有拷贝就以线上为准。
LIVE_DIR = os.environ.get('SHUMC_LIVE_CFG', os.path.join(T, 'live-config'))
LIVE = {}
try:
    import yaml
    for _pl in ('CozyLife', 'CozyAbyss', 'CozyGames'):
        _f = os.path.join(LIVE_DIR, _pl, 'config.yml')
        if os.path.exists(_f):
            LIVE[_pl] = yaml.safe_load(open(_f, encoding='utf-8')) or {}
except ImportError:
    print('没装 PyYAML：线上配置不读，全按代码缺省')
LIVE_DIFF = []


def live(path, default, plugin='CozyLife'):
    """线上 config.yml 里 path（点分）的值；没有就用代码缺省。和缺省不同的记进 LIVE_DIFF。"""
    cur = LIVE.get(plugin)
    for k in path.split('.'):
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    if cur is None or isinstance(cur, dict):
        return default
    if isinstance(default, bool):
        v = bool(cur)
    elif isinstance(default, int):
        v = int(cur)
    elif isinstance(default, float):
        v = float(cur)
    else:
        v = cur
    if v != default:
        LIVE_DIFF.append(f'{plugin}:{path} = {v}（代码缺省 {default}）')
    return v


# 线上没开的功能：物品照样收录（能搜到），标「尚未开放」
LOOP_ON = lambda sub: bool(live('loop.enabled', True)) and live(f'loop.{sub}.enabled', False)
NOT_OPEN = set()
if LIVE.get('CozyLife') is not None:
    if not LOOP_ON('moon-bait'):
        NOT_OPEN |= {'bait_moon'}
    if not LOOP_ON('abyss-kitchen'):
        NOT_OPEN |= {'seed_star_pepper', 'seed_moon_herb', 'crop_star_pepper', 'crop_moon_herb', 'bento_pepper', 'bento_stew', 'bento_moon', 'bento_family'}


def reg(k):
    for pre in ('CozyLife:cozylife.', 'CozyFish:cozyfish.', 'CozyAbyss:cozyabyss.', 'CozyGames:cozygames.', 'CozyLife:cozyui.', ''):
        if pre + k in REG:
            return REG[pre + k]
    raise KeyError(k)


def by(rows, key='_name'):
    return {r[key]: r for r in rows}


# ---------------------------------------------------------------- 原版名字 / 图标
NAMES = load('item_names.json')
VAN_NAME = {}
for n, v in NAMES.items():
    if v.get('src') == 'vanilla' and v['id'].startswith('minecraft:'):
        VAN_NAME.setdefault(v['id'][10:], n)
VAN_NAME.update({'milk_bucket': '牛奶桶', 'glass_bottle': '玻璃瓶', 'cherry_leaves': '樱花树叶', 'sweet_berries': '甜浆果'})


def van_name(mat):
    m = mat.lower().replace('minecraft:', '')
    return VAN_NAME.get(m, m)


def van_icon(mat):
    m = mat.lower().replace('minecraft:', '')
    for p in (f'images/mc/item/{m}.png', f'images/mc/block/{m}.png'):
        if os.path.exists(os.path.join(ROOT, p)):
            return p
    try:
        sys.path.insert(0, T)
        import mc_icons
        if os.path.isdir(mc_icons.VAN):
            return mc_icons.vanilla_icon(m)
    except Exception:
        pass
    return None


# ---------------------------------------------------------------- shumc 图标（材质包贴图）
def pack_texture(model):
    """材质包 items/<model>.json → 模型 → layer0 贴图路径；3D 模型没有平面贴图返回 None。"""
    f = os.path.join(PACK, 'items', model + '.json')
    if not os.path.exists(f):
        return None
    j = json.load(open(f))

    def first_model(m):
        if not isinstance(m, dict):
            return None
        if m.get('type', '').endswith('model') and 'model' in m:
            return m['model']
        for k in ('fallback', 'on_false', 'on_true'):
            r = first_model(m.get(k))
            if r:
                return r
        for k in ('cases', 'entries'):
            for c in m.get(k, []) or []:
                r = first_model(c.get('model'))
                if r:
                    return r
        return None
    ref = first_model(j.get('model'))
    for _ in range(6):
        if not ref:
            return None
        ns, path = (ref.split(':', 1) + [''])[:2] if ':' in ref else ('minecraft', ref)
        if ns != 'shumc':
            return None
        mf = os.path.join(PACK, 'models', path + '.json')
        if not os.path.exists(mf):
            return None
        mj = json.load(open(mf))
        tex = mj.get('textures', {})
        l0 = tex.get('layer0')
        if l0 and not mj.get('elements'):
            ns2, p2 = l0.split(':', 1) if ':' in l0 else ('minecraft', l0)
            tp = os.path.join(PACK, 'textures', p2 + '.png') if ns2 == 'shumc' else None
            return tp if tp and os.path.exists(tp) else None
        if mj.get('elements'):
            return None
        ref = mj.get('parent')
    return None


sys.path.insert(0, T)
import model_icon  # noqa: E402
MI_PACK = model_icon.Pack(PACK)


def model_info(model):
    ref = model_icon.item_model_ref(MI_PACK, model)
    if not ref:
        return None
    return MI_PACK.model(ref)


def is_atlas(model):
    """百科 images/items/<model>.png 其实是 3D 模型的贴图拼图（不是图标）。"""
    m = model_info(model)
    return bool(m and m.get('elements') and ('shumc:item/' + model) in m.get('textures', {}).values())


def render3d(model):
    out = f'images/items/3d/{model}.png'
    if os.path.exists(os.path.join(ROOT, out)):
        return out
    os.makedirs(os.path.join(ROOT, 'images/items/3d'), exist_ok=True)
    if model_icon.icon(PACK, model, os.path.join(ROOT, out), 128):
        NEW_ICONS.append(out)
        return out
    return None


def icon_for(model, mat=None, fid=None):
    cands = []
    if model:
        if not is_atlas(model):
            cands += [f'images/items/{model}.png']
        cands += [f'images/items/3d/{model}.png']
        for d in ('furniture', 'plush', 'xmas', 'instruments', 'food', 'games', 'items', 'wardrobe'):
            cands += [f'images/models/{d}/{model}.webp', f'images/models/{d}/{model.replace("_3d", "")}.webp']
    if fid:
        cands += [f'images/models/furniture/{fid}.webp', f'images/models/plush/{fid}.webp', f'images/xmas/f_{fid.replace("xmas_", "")}.webp']
    for c in cands:
        if os.path.exists(os.path.join(ROOT, c)):
            return c
    if model:
        for alt in (model, model + '_inv'):
            tp = pack_texture(alt)
            if tp:
                out = f'images/items/{alt}.png'
                if not os.path.exists(os.path.join(ROOT, out)):
                    shutil.copyfile(tp, os.path.join(ROOT, out))
                    NEW_ICONS.append(out)
                return out
        r3 = render3d(model)
        if r3:
            return r3
    if mat:
        return van_icon(mat)
    return None


NEW_ICONS = []
DEDUP = []

# ---------------------------------------------------------------- 分类
CATS = [
    ('farm', '农耕作物', 'farming.html'), ('food', '料理茶饮', 'recipes.html'), ('ingredient', '做菜料', 'homestyle.html'),
    ('fish', '鱼与奇物', 'fishing.html'), ('bug', '昆虫', 'fishing.html#捕虫'), ('bait', '鱼饵', 'fishing.html#诱饵'),
    ('ranch', '牧场', 'farming.html#星露牧场-/ranch'), ('tool', '工具', 'tools.html'), ('forge', '锻造与饰品', 'crafts.html#锻造'),
    ('adventure', '冒险装备', 'adventure.html'), ('abyss', '星渊', 'abyss.html'), ('furniture', '家具', 'furniture.html'),
    ('toy', '玩具乐器', 'toys.html'), ('life', '生活道具', 'items.html'), ('apprentice', '学徒套装', 'newbie.html'),
    ('xmas', '暖冬铃铛节', 'xmas.html'), ('wardrobe', '衣橱外观', 'items.html#衣橱'), ('games', '小游戏道具', 'games.html'),
    ('currency', '货币与点数', 'economy.html'),
]
CAT_NAME = {k: n for k, n, _ in CATS}
CAT_PAGE = {k: p for k, _, p in CATS}

ITEMS = {}      # id → 记录
MODEL2ID = {}   # shumc 模型 → id
KEY2ID = {}     # 各种代码 id（作物 id、工坊 id、宴席 id、做菜料 id……）→ id
RECIPES = []    # {'st': 站点, 'link': 页面#, 'out': id, 'n': 数量, 'ins': [[引用, 数量]], 'note': 说明}


def ref_id(x):
    return {'id': x}


def ref_mc(mat):
    return {'mc': mat.upper()}


def ref_t(text):
    return {'t': text}


def add(iid, name, cat, **kw):
    if iid in ITEMS:
        r = ITEMS[iid]
        for k, v in kw.items():
            if v and not r.get(k):
                r[k] = v
        return r
    r = {'id': iid, 'name': name, 'cat': cat, 'effect': [], 'obtain': [], 'uses': [], 'tags': [], 'alias': []}
    r.update({k: v for k, v in kw.items() if v is not None})
    ITEMS[iid] = r
    if r.get('model'):
        MODEL2ID.setdefault(r['model'], iid)
    return r


def ob(iid, text, link=None, recipe=None):
    r = ITEMS.get(iid)
    if not r:
        return
    e = {'t': text}
    if link:
        e['l'] = link
    if recipe:
        e['r'] = recipe
    if all(x.get('t') != text for x in r['obtain']):
        r['obtain'].append(e)


def use(iid, text, link=None):
    r = ITEMS.get(iid)
    if not r:
        return
    e = {'t': text}
    if link:
        e['l'] = link
    if all(x.get('t') != text for x in r['uses']):
        r['uses'].append(e)


NOISE = re.compile(r'ItemDump|领取人|编号 [0-9a-f]|^\U0001f527 熟练度|熟练度：新手|^\U0001f3a8 鼠鼠茶屋专属家具|鼠鼠茶屋 · 星露冒险公会认证|^\U0001f4cc 右键方块表面摆放|主人：|^\U0001f512 绑定|仅限 .* 使用|^当前模式|^剩余 \d|还能用 \d|^\U0001f590|耐久 \d+ ?/ ?\d+')


def lore_lines(lore):
    eff, src, sell = [], [], []
    for raw in lore or []:
        if not raw or not raw.strip() or NOISE.search(raw):
            continue
        t = clean(raw)
        if not t or t in ('来源', '说明'):
            continue
        m = re.match(r'^(?:来源|获取)[:：]\s*(.*)$', t)
        if m:
            src.append(m.group(1))
            continue
        if re.search(r'/sell 出货|今天的价看 /hangqing|茶屋行情开着时能出货|系统不收购|不能出货|· 系统不收', t):
            sell.append(t)
            continue
        t = re.sub(r'^(说明|能力|效果|家具效果|作用)[:：]\s*', '', t)
        eff.append(t)
    return eff, src, sell


# ================================================================ 1. 导出的真物品
SKIP_GROUPS = {'Elevators#create'}
SEEN_MODEL = set()
for it in DUMP['items']:
    g, model = it['group'], (it.get('model') or '').replace('shumc:', '')
    pdc = it.get('pdc', {})
    name = cname(it.get('name'))
    mat = it['material'].replace('minecraft:', '')
    if model.startswith('minecraft:'):
        mat, model = model[10:], ''
    iid = None
    # 同一模型多件（符文按品质、契约按工种、加油鞭按模式、电梯按颜色）
    if 'shumc:helper_contract' in pdc:
        iid = 'helper_contract_' + pdc['shumc:helper_contract']
    elif model.startswith('rune_'):
        iid = model
    elif 'shumc:cheer_whip' in pdc:
        iid = 'cheer_whip'
    elif 'shumc:farm_crop_giant' in pdc:
        cid = pdc['shumc:farm_crop_id']
        KEY2ID.setdefault('giant:' + cid, cid)
        continue   # 巨型作物并进作物本身
    elif 'cozylife:cozy_food_id' in pdc and not model:
        iid = pdc['cozylife:cozy_food_id']
    elif 'shumc:farm_crop_id' in pdc and not model:
        iid = pdc['shumc:farm_crop_id']
    elif 'cozylife:xmas_fun' in pdc:
        iid = 'xmas_fun_' + pdc['cozylife:xmas_fun']
    elif 'cozylife:tutorial_tool' in pdc:
        iid = 'tutorial_' + pdc['cozylife:tutorial_tool']
    elif 'shumc:abyss_teapot' in pdc:
        iid = 'abyss_teapot'
    elif g.startswith('CozyLife|\U0001f33e') and not model:
        iid = {'azalea_leaves': 'tea_bud', 'prismarine_crystals': 'fish_essence', 'amethyst_shard': 'star_sand'}.get(mat)
    elif 'cozylife:craft_id' in pdc or 'cozylife:workshop_id' in pdc:
        iid = pdc.get('cozylife:craft_id') or pdc.get('cozylife:workshop_id')
    elif name.startswith('失败作'):
        iid = 'mystery_brew'
    elif name.startswith('封印的茶屋漂流宝箱'):
        iid = 'fish_treasure_chest'
    if not iid:
        iid = model or (mat + '_' + g)
    if g in SKIP_GROUPS:
        iid = 'elevator'
        name = '茶屋电梯'
    if model and model in SEEN_MODEL and iid == model:
        # 同模型已经有了（星辉炼台产物在道具总览和工厂里各一份）
        r = ITEMS.get(iid)
        if r:
            continue
    if iid in ITEMS:
        r = ITEMS[iid]
        if iid.startswith('rune_'):
            r['effect'].append(name.split('·', 1)[-1].strip())
        continue
    SEEN_MODEL.add(model)
    eff, src, sell = lore_lines(it.get('lore'))
    r = add(iid, name, None, model=model or None, mat=mat, group=g, stack=it.get('maxStack'), food=it.get('food'),
            equip=it.get('equip'), pdc=pdc)
    if iid.startswith('rune_'):
        q = name.split('·')[0].strip()
        r['name'] = q + '色符文'
        r['effect'] = [name.split('·', 1)[-1].strip()]
        r['lore_tail'] = eff
    elif iid == 'cheer_whip':
        r['effect'] = [e for e in eff if '当前模式' not in e]
    else:
        r['effect'] = eff
    r['src_lore'] = src
    r['sell_lore'] = sell

# 符文：每个品质一条，说明列出所有可能词条
for q in ('white', 'blue', 'purple', 'gold'):
    r = ITEMS.get('rune_' + q)
    if r:
        rolls = r['effect']
        r['effect'] = ['镶在星渊武器 / 防具的符文孔里，带一条随机词条（下面是这个品质能出的词条和最高值）：'] + rolls + (r.pop('lore_tail', [])[:0])

# ================================================================ 2. 分类 + 代码里的来源 / 用途
G = lambda r: r.get('group', '')


def setcat(iid, cat):
    if iid in ITEMS and not ITEMS[iid].get('cat'):
        ITEMS[iid]['cat'] = cat


CropType = reg('FarmManager$CropType')
for c in CropType:
    KEY2ID[c['id']] = c['id']
SEASON = {'ALL': '四季', 'SPRING': '樱春', 'SUMMER': '盛夏', 'AUTUMN': '金秋', 'WINTER': '暖冬'}
for c in CropType:
    cid = c['id']
    r = ITEMS.get(cid)
    if not r:
        continue
    setcat(cid, 'farm')
    if c['seedPrice'] > 0:
        sid = 'seed_' + cid
        setcat(sid, 'farm')
        KEY2ID['seed:' + cid] = sid
        ob(sid, f'农耕中心 /farm 种子商店买：{c["seedPrice"]} 币一颗（{SEASON.get(c["season"], c["season"])}种，玻璃温室里四季都能种）', 'farming.html#农耕中心-/farm')
        use(sid, f'对着耕地右键种下，长成「{r["name"]}」', 'farming.html#17-种作物')
        ob(cid, f'种「{ITEMS[sid]["name"] if sid in ITEMS else "种子"}」收获（{SEASON.get(c["season"], "")}作物' + ('，多茬：收了还会再长' if c.get('regrow') else '') + '）', 'farming.html#17-种作物')
        r['aliases_extra'] = [c['_name'].lower()]
    else:
        ob(cid, f'种原版{van_name(c["itemMat"])}收获时，按收成品质带上星级（普通 ~ 珍品），就是这件', 'farming.html#17-种作物')
    if c.get('desc'):
        r['effect'] = [clean(c['desc'])] + [e for e in r['effect'] if not e.startswith('季节')]
    ob(cid, '农艺师天赋「巨型作物」有机会长出巨型的（出货按珍品价 ×3）', 'jobs.html')

# 肥料 / 洒水器
for f in reg('FarmManager$FertilizerType'):
    setcat(f['id'], 'farm')
    if f['bundlePrice'] > 0:
        ob(f['id'], f'农耕中心 /farm 肥料：{f["bundlePrice"]} 币 / {f["bundleAmount"]} 个', 'farming.html#肥料与洒水器')
    use(f['id'], '对着耕地右键施肥')
ob('fert_rich', f'茶屋回收站：每回收 {live("loop.compost.per-bag", 64)} 件可堆肥的东西出 1 袋（1 星鱼 1 条算 8 件），每天最多 {live("loop.compost.daily-cap", 12)} 袋', 'cozylife.html#沃土')
for s in reg('FarmManager$SprinklerType'):
    setcat(s['id'], 'farm')
    ob(s['id'], f'农耕中心 /farm 洒水器：{s["price"]} 币', 'farming.html#肥料与洒水器')
for s in reg('MochiItems$SeasonalSpice'):
    setcat(s['id'], 'farm')
    KEY2ID[s['id']] = s['id']
    ob(s['id'], '收割当季成熟作物时有机会掉（每季一种）；晶洞也能开出来', 'recipes.html#专精特产与当季香料')
for s in reg('ProfessionManager$SpecialtyItem'):
    setcat(s['id'], 'farm')
    KEY2ID[s['id']] = s['id']
    ITEMS[s['id']]['effect'] = [clean(s['desc'])] + ITEMS[s['id']]['effect'][1:]
ob('tea_bud', '农艺师专精：收作物时掉', 'jobs.html')
ob('fish_essence', '垂钓客专精：钓鱼时掉', 'jobs.html')
ob('star_sand', '探矿匠专精：挖矿时掉', 'jobs.html')
for e in reg('ProfessionManager')['EXCHANGES']:
    fid = e['prize'].lower()
    sid = {'TEA_BUD': 'tea_bud', 'FISH_ESSENCE': 'fish_essence', 'STAR_SAND': 'star_sand'}[e['spec']]
    e['defCost'] = live('specialty-exchange.' + e['cfgKey'], e['defCost'])
    use(sid, f'专精特产兑换：{e["defCost"]} 个换家具「{fid}」', 'recipes.html#专精特产与当季香料')
    RECIPES.append({'st': '专精特产兑换', 'link': 'recipes.html#专精特产与当季香料', 'out': fid, 'n': 1, 'ins': [[ref_id(sid), e['defCost']]]})

# 牧场
for f in reg('RanchManager$RanchFeed'):
    setcat(f['id'], 'ranch')
    ob(f['id'], f'星露牧场 /ranch 饲料：{f["packPrice"]} 币 / {f["packAmount"]} 份', 'farming.html#星露牧场-/ranch')
RP = by(reg('RanchManager$RanchProduct'))
for p in RP.values():
    setcat(p['id'], 'ranch')
    KEY2ID[p['id']] = p['id']
    ITEMS[p['id']]['effect'] = [clean(p['desc'])]
SRC_ANIMAL = {'ranch_milk': '奶牛 / 山羊 / 哞菇', 'ranch_egg': '小鸡', 'ranch_wool': '绵羊 / 羊驼', 'ranch_truffle': '小猪', 'ranch_honey': '蜜蜂（高好感）'}
for k, a in SRC_ANIMAL.items():
    ob(k, f'用牧场饲料喂{a}，按好感和饲料出星级产物', 'farming.html#星露牧场-/ranch')
for m in reg('RanchManager$RanchMachineType'):
    setcat(m['id'], 'ranch')
    ob(m['id'], f'星露牧场 /ranch 机器：{m["price"]} 币', 'farming.html#星露牧场-/ranch')
    i, o = RP[m['input']]['id'], RP[m['output']]['id']
    RECIPES.append({'st': ITEMS[m['id']]['name'] if m['id'] in ITEMS else m['displayName'], 'link': 'farming.html#星露牧场-/ranch', 'out': o, 'n': 1,
                    'ins': [[ref_id(i), 1]], 'note': f'{m["durationSec"]} 秒', 'via': m['id']})
    use(m['id'], f'放进「{clean(RP[m["input"]]["displayName"])}」，{m["durationSec"]} 秒后出「{clean(RP[m["output"]]["displayName"])}」')

# 工坊 / 灶台
CAT_LABEL = {c['_name']: clean(c['label']) for c in reg('WorkshopManager$CraftCategory')}
HD = reg('HomestyleDefs')
HOME_DISHES = set(HD['DISHES'])
for it in reg('HomestyleDefs$Item'):
    KEY2ID[it['id']] = 'home_' + it['id']
for w in reg('WorkshopManager$WorkshopRecipe'):
    KEY2ID[w['id']] = w['id']
WR = reg('WorkshopManager$WorkshopRecipe')


def need_ref(n):
    k = n['kind']
    if k == 'P':
        return ref_mc(n['mat'])
    if k == 'C':
        return ref_id(KEY2ID.get(n['key'], n['key']))
    if k == 'F':
        return ref_t('任意星级鱼')
    if k in ('S', 'T'):
        return ref_id(n['key'])
    if k == 'K':
        return ref_id('home_' + n['key'])
    if k == 'W':
        return ref_id(n['key'])
    return ref_t(n.get('key') or n.get('mat'))


for w in WR:
    wid = w['id']
    if wid not in ITEMS:
        # 和别的菜共用模型的（鱼露鲜汤 / 鱼露拌饭 / 星砂琉璃茶）：在导出里按名字找
        for r in ITEMS.values():
            if r['name'] == cname(w['displayName']) and r.get('group', '').startswith('CozyLife|\U0001f375'):
                ITEMS[wid] = dict(r, id=wid)
                ITEMS[wid]['obtain'], ITEMS[wid]['uses'] = [], []
                break
    if wid not in ITEMS:
        continue
    setcat(wid, 'food')
    ins = [[need_ref(n), n['amount']] for n in (w.get('needs') or [])]
    if not ins:
        ins = [[ref_mc(m), a] for m, a in (w.get('ingredients') or {}).items()]
    if w.get('container') and w.get('containerCount'):
        ins.append([ref_mc(w['container']), w['containerCount']])
    home = wid in HOME_DISHES
    st = ('茶屋灶台 · 家常菜' if home else '茶屋灶台 · ' + CAT_LABEL.get(w['category'], '')) if w.get('fresh') else '茶屋工坊 · ' + CAT_LABEL.get(w['category'], '')
    link = 'recipes.html#家常菜' if home else ('recipes.html#茶屋灶台菜单' if w.get('fresh') else 'recipes.html#茶屋工坊配方')
    note = f'{w["baseSeconds"]} 秒' + (f'，出 {w["yield"]} 份' if w.get('yield', 1) > 1 else '')
    if w.get('secretClue'):
        note += '；' + clean(w['secretClue'])
    RECIPES.append({'st': st, 'link': link, 'out': wid, 'n': w.get('yield', 1), 'ins': ins, 'note': note})
    eff = clean(w.get('effectText'))
    if eff:
        ITEMS[wid]['effect'] = ['吃 / 喝了：' + eff] + [e for e in ITEMS[wid]['effect'] if not e.startswith('效果') and eff not in e][:3]
    if w.get('alcohol'):
        ITEMS[wid]['tags'].append('含酒精')

# 随身小吃（/kitchen）
for f in reg('CozyLifePlugin$CozyFood'):
    setcat(f['id'], 'food')
    RECIPES.append({'st': '随身小吃 /kitchen', 'link': 'recipes.html#随身小吃', 'out': f['id'], 'n': 1, 'ins': [[ref_mc(m), 1] for m in f['ingredients']]})
    ITEMS[f['id']]['effect'] = ['吃 / 喝了：' + clean(f['effectText'])]

# 宴席
FD = reg('FeastManager$FeastDish')
for d in FD:
    did = d['id']
    KEY2ID[did] = did
    setcat(did, 'food')
    ins = []
    for x in d['recipe']:
        k = x['kind']
        if k == 'FARM_CROP':
            ins.append([ref_id(KEY2ID.get(x['key'], x['key'])), x['amount']])
        elif k == 'RANCH_PROD':
            ins.append([ref_id(x['key']), x['amount']])
        elif k == 'ANY_FISH':
            ins.append([ref_t('任意星级鱼'), x['amount']])
        elif k == 'VANILLA':
            ins.append([ref_mc(x['vanillaMat']), x['amount']])
        elif k == 'HOME':
            ins.append([ref_id('home_' + x['key']), x['amount']])
    home = d.get('homestyle')
    RECIPES.append({'st': '宴席灶台' + ('（家常宴席）' if home else ''), 'link': 'recipes.html#宴席大餐-6-道', 'out': did, 'n': 1, 'ins': ins,
                    'note': f'手续费 {d["cookFee"]} 币，{d["cookSeconds"]} 秒；摆上桌能盛 {d["maxServings"]} 份'})
    ITEMS[did]['effect'] = [f'摆上桌的 3D 宴席，大家右键盛一份吃：{clean(d["effectDesc"])}', clean(d['flavorDesc'])]
    pid = ('home_slice_' if d['maxServings'] <= 4 else 'home_portion_') + did[6:]
    if pid in ITEMS:
        setcat(pid, 'food')
        ob(pid, f'从摆好的「{cname(d["displayName"])}」上右键盛一份', 'homestyle.html#家常宴席', {'out': pid, 'ins': [[ref_id(did), 1]], 'st': '盛一份'})
        use(did, f'摆上桌，右键盛出「{ITEMS[pid]["name"]}」（最多 {d["maxServings"]} 份）')
setcat('feast_stove', 'food')

# 做菜料（家常）
HI = reg('HomestyleDefs$Item')
for it in HI:
    iid = 'home_' + it['id']
    setcat(iid, 'ingredient')
    if iid in ITEMS:
        ITEMS[iid]['effect'] = [clean(it['use'])]
        ob(iid, clean(it['from']), 'homestyle.html#家常材料')
for c in HD['CUTS']:
    out = 'home_' + c['out'].lower()
    key = c['key']
    if key.startswith('crop:'):
        src = ref_id(KEY2ID.get(key[5:], key[5:]))
    elif key.startswith('mat:'):
        src = ref_mc(key[4:])
    elif key == 'fish':
        src = ref_t('任意星级鱼')
    elif key.startswith('home:'):
        src = ref_id('home_' + key[5:])
    else:
        src = ref_t(clean(c['label']))
    outs = f'{c["n"]} 个' + (f' + {c["extraN"]} 个{ITEMS.get("home_" + c["extra"].lower(), {}).get("name", "")}' if c.get('extra') else '')
    RECIPES.append({'st': '料理台砧板（拿菜刀切）', 'link': 'homestyle.html#砧板', 'out': out, 'n': c['n'], 'ins': [[src, 1]], 'note': '切出 ' + outs})
    if c.get('extra'):
        RECIPES.append({'st': '料理台砧板（拿菜刀切）', 'link': 'homestyle.html#砧板', 'out': 'home_' + c['extra'].lower(), 'n': c['extraN'], 'ins': [[src, 1]], 'note': '顺带'})
for k, v in HD['SKILLET'].items():
    src = ref_mc(k[4:]) if k.startswith('mat:') else ref_id('home_' + k[5:])
    out = 'home_' + v.lower() if ('home_' + v.lower()) in ITEMS else None
    RECIPES.append({'st': '平底煎锅（营火上煎）', 'link': 'homestyle.html#平底煎锅', 'out': out or ('mc:' + v), 'n': 1, 'ins': [[src, 1]], 'note': '5 秒一个'})
for k in reg('HomestyleDefs$Knife'):
    setcat('home_' + k['id'], 'tool')
setcat('home_skillet', 'tool')

# 鱼
FT = reg('CozyFishPlugin$FishType')
ZONE = {z['_name']: (clean(z['label']), clean(z['desc'])) for z in reg('CozyFishPlugin$FishingZone')}
BT = reg('CozyFishPlugin')['BAIT_TARGETS']
BAITS = by(reg('CozyFishPlugin$BaitType'))
fish_bait = {}
for b, fl in BT.items():
    for f in fl:
        fish_bait.setdefault(f, []).append(b)
for f in FT:
    iid = f['modelId']
    KEY2ID['fish:' + f['id']] = iid
    r = ITEMS.get(iid)
    if not r:
        continue
    setcat(iid, 'fish')
    z = ZONE.get(f['zone'], (f['zone'], ''))
    r['effect'] = [clean(f['hint'])] + ([f'体长 {f["minCm"]:g}–{f["maxCm"]:g} cm'] if not f['nonFish'] else ['非鱼奇物，收藏 / 出货用'])
    t = f'钓鱼：{z[0]}（{z[1]}）' if f['zone'] != 'ANY' else '钓鱼：任何主世界水域都能钓到'
    if f['baseWeight'] <= 5:
        t += '；稀有'
    bs = fish_bait.get(f['_name'])
    if bs:
        t += '；副手拿「' + ' / '.join(clean(BAITS[b]['label']) for b in bs) + '」更容易上钩'
    ob(iid, t, 'fishing.html#钓区')
    r['zone'] = z[0]
setcat('fish_treasure_chest', 'fish')
ob('fish_treasure_chest', '钓鱼时偶尔捞到（寻宝磁石竿更容易）', 'fishing.html#怎么钓')
use('fish_treasure_chest', '右键打开，开出茶屋币和各种小东西')

# 昆虫
HAB = {'PLAINS': '平原 / 草地', 'CHERRY': '樱花林', 'FOREST': '森林', 'JUNGLE': '丛林 / 竹林', 'SWAMP': '沼泽', 'DESERT': '沙漠 / 恶地',
       'SNOW': '雪原', 'MOUNTAIN': '高山', 'CAVE': '溶洞 / 地下', 'NIGHT': '夜里', 'ANY': '各处', 'SAVANNA': '热带草原', 'OCEAN': '海边',
       'BADLANDS': '恶地', 'MEADOW': '草甸'}
for b in reg('BugCatchManager$BugSpecies'):
    iid = b['id']
    if iid not in ITEMS:
        continue
    setcat(iid, 'bug')
    KEY2ID[iid] = iid
    ITEMS[iid]['effect'] = [clean(b['hint']), f'体长 {b["minMm"]}–{b["maxMm"]} mm', '可以放进「3D 玻璃生态瓶」展示，或装进「昆虫标本框」挂墙；也能当活虫饵钓鱼']
    ob(iid, f'捕虫：{HAB.get(b["habitat"], b["habitat"])}' + ('（只在夜里出现）' if b.get('nightOnly') else '') + '，拿捕虫网对着野外花丛 / 草丛 / 树叶右键', 'fishing.html#捕虫')
    use(iid, '副手拿着当「活虫饵」钓鱼：星级越高鱼越大（1–4 星 +4% / 7% / 11% / 16%），对口水域和夜光虫再各 +3%，上钩用掉 1 只', 'fishing.html#诱饵')
for c in reg('BugCatchManager$CaseType'):
    setcat(c['id'], 'furniture')
    ob(c['id'], f'捕虫 / 图鉴菜单里买：{c["price"]} 币', 'fishing.html#捕虫')
for n in reg('BugCatchManager$NetTier'):
    setcat(n['id'], 'tool')
    ob(n['id'], f'捕虫菜单 /bug 里买：{n["price"]} 币', 'fishing.html#捕虫')

# 专精工具
for t in reg('SpecialtyToolManager$Tool'):
    setcat(t['id'], 'tool')
    if t['price'] > 0:
        ob(t['id'], f'专精工具店（/job → 工具）买：{t["price"]} 币', 'tools.html#在哪买')
    else:
        ob(t['id'], '传奇工具：专精升到满级后的天赋 / 大师任务拿到，买不到', 'tools.html#传奇工具')
for r_ in reg('FishingRods$Rod'):
    iid = 'rod_' + r_['id']
    setcat(iid, 'tool')
    ob(iid, f'主城商业街「姜太公鱼竿架」买：{r_["price"]} 币', 'tools.html#rods')
    if iid in ITEMS:
        ITEMS[iid]['effect'] = [f'对口水域：{clean(r_["where"])}', clean(r_['effect'])]
setcat('legendary_rod', 'tool')

# 茶屋神器（杂货铺）
SG = by(reg('CozyLifePlugin$ShopGood'))
for t in reg('MochiItems$CustomTool'):
    setcat(t['id'], 'tool')
for name_, g in SG.items():
    mid = g.get('modelId')
    if mid and mid in MODEL2ID:
        iid = MODEL2ID[mid]
        ob(iid, f'茶屋杂货铺（/shop）：{g["price"]} 币', 'economy.html')
for x in ('mochi_backpack', 'mochi_backpack_big', 'magnet_ring', 'mochi_handbook'):
    setcat(x, 'tool')

# 冒险
for a in reg('AdventureManager$AdventureItem'):
    setcat(a['id'], 'adventure')
    if a['tokenCost']:
        ob(a['id'], f'冒险公会 /adventure 军械库：{a["tokenCost"]} 枚冒险家星辉徽章 + {a["coinCost"]} 币', 'adventure.html')
        RECIPES.append({'st': '冒险公会军械库', 'link': 'adventure.html', 'out': a['id'], 'n': 1, 'ins': [[ref_id('guild_token'), a['tokenCost']], [ref_t('茶屋币'), a['coinCost']]]})

# 饰品 / 锻造
AT = by(reg('AccessoryManager$AccessoryType'))
FM = by(reg('ForgeManager$ForgeMaterial'))
SPEC = {'TEA_BUD': 'tea_bud', 'FISH_ESSENCE': 'fish_essence', 'STAR_SAND': 'star_sand'}
for a in AT.values():
    setcat(a['id'], 'forge')
for ar in reg('ForgeManager$AccessoryRecipe'):
    out = AT[ar['acc']]['id']
    ins = [[ref_id(FM[ar['mat']]['id']), ar['matCount']], [ref_id(SPEC[ar['spec1']]), ar['spec1Count']]]
    if ar.get('spec2'):
        ins.append([ref_id(SPEC[ar['spec2']]), ar['spec2Count']])
    ins.append([ref_t('茶屋币'), ar['coinCost']])
    RECIPES.append({'st': '星露锻造坊 /forge · 饰品打造', 'link': 'crafts.html#饰品', 'out': out, 'n': 1, 'ins': ins})
for m in FM.values():
    setcat(m['id'], 'forge')
    ins = []
    for part in re.split(r'\s*\+\s*', m['recipeDesc']):
        mm = re.match(r'(\d+)×(.+)', part)
        if mm:
            n_, nm = int(mm.group(1)), mm.group(2).strip()
            fid = next((x['id'] for x in FM.values() if cname(x['displayName']) == nm), None)
            ins.append([ref_id(fid) if fid else ref_t(nm), n_])
    ins.append([ref_t('茶屋币'), m['coinCost']])
    RECIPES.append({'st': '星露锻造坊 /forge · 合金', 'link': 'recipes.html#锻造合金', 'out': m['id'], 'n': 1, 'ins': ins})
for s in reg('ForgeManager$BlessingScroll'):
    setcat(s['id'], 'forge')
    RECIPES.append({'st': '星露锻造坊 /forge · 祈福卷轴', 'link': 'crafts.html#锻造', 'out': s['id'], 'n': 1,
                    'ins': [[ref_id(FM[s['costMat']]['id']), 1], [ref_t('茶屋币'), s['coinCost']]], 'note': f'冷却 {s["cooldownSec"]} 秒'})
    ITEMS[s['id']]['effect'] = [clean(s['desc'])]
for gt in reg('GeodeManager$GeodeTier'):
    setcat(gt['id'], 'forge')
    ob(gt['id'], '挖天然矿石时随机掉（晶洞矿灯 / 寻晶镜更容易）', 'crafts.html#晶洞')
    use(gt['id'], f'带去东岸晶洞台 /geode 敲开：{gt["crackCost"]} 币一次 · {clean(gt["desc"])}', 'crafts.html#晶洞')
for t in reg('ForgeCrafts$Tray'):
    iid = t['model']
    setcat(iid, 'forge')
    ITEMS.get(iid, {}).setdefault('effect', [])
for w in reg('LoopCookware$Ware'):
    setcat(w['id'], 'tool')
    ins = [[ref_mc(m), a] for m, a in zip(w['mats'], w['amts'])] + [[ref_t('茶屋币'), w['coins']]]
    RECIPES.append({'st': '锻造厨具 /chayou forge', 'link': 'cozylife.html#锻造厨具', 'out': w['id'], 'n': 1, 'ins': ins, 'note': '能用 200 锅'})

# 星渊
PR = by(reg('floor.Stardust$Product'))
for p in PR.values():
    iid = p['model']
    setcat(iid, 'abyss')
    KEY2ID['abyss:' + p['key']] = iid
    if iid in ITEMS:
        ITEMS[iid]['effect'] = [clean(p['line1']), '用途：' + clean(p['line2'])]
for k in ('star_badge', 'forge_alloy', 'rune_shard'):
    ob(KEY2ID['abyss:' + k], '星渊秘境：把带上来的星尘放进「星辉炼台」炼成（炼台三种模式分配徽章 / 碎片 / 合金）', 'abyss.html#星辉炼台')
ob(KEY2ID['abyss:boss_core'], '星渊首领掉（每只首领概率不同），或星辉兑换所换', 'abyss.html#星辉兑换所')
ob(KEY2ID['abyss:abyss_core'], '星渊深层首领小概率掉（第 30 层无名茶客约 30%），或星辉兑换所换', 'abyss.html#星辉兑换所')
for z in reg('floor.AbyssExtras')['ZONE_MATS']:
    ob(KEY2ID['abyss:' + PR[z['product']]['key']], f'星渊第 {z["bossFloor"]} 层一带的怪和首领掉', 'abyss.html#星渊军械')
for z in reg('floor.AbyssExtras')['ARM_MATS'] + reg('floor.AbyssExtras')['ARM2_MATS']:
    pid = KEY2ID['abyss:' + PR[z['product']]['key']]
    ob(pid, f'星渊军械「材料保底」：{z["badges"]} 枚星辉徽章换 {z["count"]} 个，每周限 {z["weekly"]} 次' + (f'（要首通第 {z["needFloor"]} 层）' if z.get('needFloor') else ''),
       'abyss2.html#季材保底' if z in reg('floor.AbyssExtras')['ARM2_MATS'] else 'abyss.html#星渊军械')
ZONE_DROP = {'spring_pollen': '花信渡口（31–35 层）', 'river_scale': '萤川夜钓（36–40 层）', 'cicada_amber': '夏虫草原（41–45 层）', 'harvest_ear': '秋牧山坡（46–50 层）',
             'hearth_ember': '霜夜茶坊（51–55 层）', 'ring_crystal': '年轮矿脉（56–60 层）', 'abyss_crystal': '31 层以上各区', 'echo_petal': '星渊茶席回响（26–30 层）',
             'abyss_dew': '深层趣味房和稀有精英（20 层以上）', 'mirror_pearl': '21–30 层首领和稀有精英'}
for k, v in ZONE_DROP.items():
    ob(KEY2ID['abyss:' + k], f'星渊：{v}的怪物掉', 'abyss2.html#掉落' if k in ('spring_pollen', 'river_scale', 'cicada_amber', 'harvest_ear', 'hearth_ember', 'ring_crystal', 'abyss_crystal') else 'abyss.html#星渊军械')
for w in reg('AbyssArmory$Weapon'):
    iid = w['model']
    setcat(iid, 'abyss')
    ins = [[ref_id(KEY2ID['abyss:' + w[f'mat{i}']]), w[f'cnt{i}']] for i in (1, 2, 3)] + [[ref_id('abyss_star_badge'), w['badges']]]
    ch2 = w['batch'] in ('batch-abyss-40', 'batch-abyss-50', 'batch-abyss-60')
    RECIPES.append({'st': '星渊军械' + ('（四季渊器）' if ch2 else ''), 'link': 'abyss2.html#四季渊器' if ch2 else 'abyss.html#星渊军械', 'out': iid, 'n': 1, 'ins': ins,
                    'note': '只在星渊生效'})
    ITEMS[iid]['tags'].append('只在星渊生效')
for gd in reg('AbyssArmory$Gadget'):
    iid = gd['model']
    setcat(iid, 'abyss')
    RECIPES.append({'st': '星渊军械 · 战术道具', 'link': 'abyss.html#星渊军械', 'out': iid, 'n': gd['packAmt'],
                    'ins': [[ref_id(KEY2ID['abyss:' + gd['mat']]), gd['matCnt']], [ref_id('abyss_star_badge'), gd['badges']]], 'note': f'一次换 {gd["packAmt"]} 个'})
    ITEMS[iid]['tags'].append('只在星渊生效')
for q in ('white', 'blue', 'purple', 'gold'):
    setcat('rune_' + q, 'abyss')
    ob('rune_' + q, '星辉炼台：10 片符文碎片合成 1 枚（品质随机）；星渊宝箱 / 兑换所的符文袋也会开出', 'abyss.html#星辉炼台')
    use('rune_' + q, '锻造坊「符文」页：镶进星渊装备的符文孔 / 熔铸 / 拆下', 'crafts.html#锻造')
for x in ('abyss_teapot', 'abyss_incense', 'tea_spoon_boomerang', 'tea_whisk_blade'):
    setcat(x, 'abyss')
ob('abyss_incense', '星渊行脚商人：用星尘买，这一趟有效', 'abyss.html#行脚商人')
ob('tea_spoon_boomerang', '星渊行脚商人：用星尘买，这一趟有效', 'abyss.html#行脚商人')
ob('abyss_teapot', '进星渊时自带（守夜茶炉旁补满），星辉兑换所可以升级口数', 'abyss.html#星尘')
ob('tea_whisk_blade', '第一次进星渊时发的初始武器', 'abyss.html#怎么进去')
for b in reg('BrewPacks$Pack'):
    iid = 'brew_pack_' + b['id']
    setcat(iid, 'abyss')
    ins = ([[ref_id(b['spice']), 1]] if b.get('spice') else []) + [[ref_t('茶饮（工坊茶饮冲泡类任一成品）'), b.get('teas', 1)]]
    RECIPES.append({'st': '茶屋灶台界面「冲泡包」按钮', 'link': 'items.html#星渊补给', 'out': iid, 'n': 1, 'ins': ins})

# 家具
FTY = reg('FurnitureManager$FurnitureType')
FCAT = {'TEAHOUSE': '茶室', 'PLANT': '植物', 'LIGHT': '灯具', 'SEAT': '座椅', 'TABLE': '桌子', 'STORAGE': '收纳', 'BED': '床', 'KITCHEN': '厨房', 'DECOR': '装饰',
        'WORKSHOP': '工作台', 'FESTIVAL': '节庆', 'WALL': '墙饰', 'FLOOR': '地面'}
PLUSH = reg('PlushCatalog')['INFO']
for f in FTY:
    iid = f['id']
    if iid not in ITEMS:
        continue
    setcat(iid, 'furniture')
    KEY2ID['furn:' + f['_name']] = iid
    r = ITEMS[iid]
    r['effect'] = [clean(f['desc']), f'占地 {f["w"]}×{f["d"]}' + (f'×{f["h"]}' if f['h'] > 1 else '') + ' 格']
    if f.get('retired'):
        r['tags'].append('已下架')
    if f.get('shop') and f['basePrice'] > 0 and not f.get('retired'):
        ob(iid, f'柚子家具馆（主城商业街，/npcshop furniture）：{f["basePrice"]} 币', 'furniture.html#家具馆')
    if f['_name'] in PLUSH:
        ob(iid, f'茶屋扭蛋机抽到（{ {"common": "普通", "rare": "稀有"}.get(PLUSH[f["_name"]]["rarity"], "") }玩偶）', 'gacha.html#奖品')
# 家具馆里「不在店里卖」的家具，点一下告诉你怎么拿（FurnitureShop.goodButton 的 switch）
fs_src = open(os.path.join(SHUMC, 'plugin-src/CozyLife/src/com/leyson/cozylife/FurnitureShop.java'), encoding='utf-8').read()
mm = re.search(r'String how = switch \(ft\) \{(.*?)\};', fs_src, re.S)
if mm:
    nonshop = [f for f in FTY if not f.get('shop')]
    named = set()
    for cases, txt in re.findall(r'case ([A-Z_, ]+) -> "([^"]+)";', mm.group(1)):
        for c in cases.split(','):
            c = c.strip()
            named.add(c)
            if KEY2ID.get('furn:' + c):
                ob(KEY2ID['furn:' + c], clean(txt), 'furniture.html#免费拿家具')
    dm = re.search(r'default -> "([^"]+)";', mm.group(1))
    if dm:
        for f in nonshop:
            if f['_name'] not in named and not f.get('retired') and f['id'] in ITEMS and not ITEMS[f['id']]['obtain'] and f['_name'] in ('RECYCLE_CRATE',):
                ob(f['id'], clean(dm.group(1)), 'furniture.html#免费拿家具')
for th in reg('SigninCalendar')['DEF_THEMES'].values():
    fid = KEY2ID.get('furn:' + th[2].split(':')[1])
    if fid:
        ob(fid, f'每月签到满签主题奖励（{clean(th[0])}月）', 'signin.html')
for p in reg('Bundles2$Pack'):
    fid = KEY2ID.get('furn:' + p['gift'])
    if fid:
        ob(fid, f'全服共建「{cname(p["title"])}」完成后的谢礼', 'seasons.html')
for e in reg('ProfessionManager')['EXCHANGES']:
    fid = KEY2ID.get('furn:' + e['prize'])
    sid = SPEC[e['spec']]
    if fid:
        ob(fid, f'专精特产兑换：{live("specialty-exchange." + e["cfgKey"], e["defCost"])} 个「{ITEMS[sid]["name"]}」换', 'recipes.html#专精特产与当季香料')

# 工坊外的料理：星渊便当 / 岩盐 / 香饵（茶屋手作台）
LI = by(reg('LoopP2$LItem'), 'id')
for iid in LI:
    if iid in ITEMS:
        setcat(iid, 'bait' if iid.startswith('bait_') else 'food' if iid.startswith('bento_') else 'ingredient' if iid == 'rock_salt' else 'ranch' if iid == 'ranch_feed_deluxe' else 'farm')
        ITEMS[iid]['effect'] = [clean(LI[iid]['l1']), clean(LI[iid]['l2'])]
HAND = {'bait_berry': ([['SWEET_BERRIES', 2], ['WHEAT', 2]], 8, '浆果 + 小麦揉成团子'),
        'bait_chili': ([['id:crop_chili', 1], ['t:任意星级鱼', 1]], 8, '朝天椒 + 一条鱼剁成肉丸'),
        'bait_matcha': ([['id:crop_matcha_tea', 1], ['CHERRY_LEAVES', 4]], 8, '抹茶嫩芽 + 樱花树叶'),
        'ranch_feed_deluxe': ([['t:任意星级作物', 2], ['WHEAT', 4]], 4, '任意星级作物 + 小麦拌成精饲料'),
        'bait_moon': ([['GLOW_BERRIES', 4], ['id:rock_salt', 1]], 8, '发光浆果 + 一撮岩盐，月光下腌一晚')}
# 上面这张表照 LoopP2.java 里 new Recipe(...) 抄的；下面用源码核一遍，变了就以源码为准
src_p2 = open(os.path.join(SHUMC, 'plugin-src/CozyLife/src/com/leyson/cozylife/LoopP2.java'), encoding='utf-8').read()
src_ak = open(os.path.join(SHUMC, 'plugin-src/CozyLife/src/com/leyson/cozylife/LoopAbyssKitchen.java'), encoding='utf-8').read()
for var, body in re.findall(r'TeaOrders\.Req (\w+) = (new TeaOrders\.Req\(.*?\));', src_ak):
    src_ak = re.sub(r'(?<=[(, ])' + var + r'(?=[,)])', body, src_ak)
src_p2 = (src_p2 + src_ak).replace('LoopP2.LItem.', 'LItem.').replace('new LoopP2.Recipe(', 'new Recipe(')
for m in re.finditer(r'new Recipe\(LItem\.(\w+), (\d+), List\.of\((.*?)\), "([^"]*)"\)', src_p2):
    lid = [k for k, v in LI.items() if v['_name'] == m.group(1)][0]
    reqs = []
    for q in re.finditer(r'Req\(TeaOrders\.Kind\.(\w+), (?:"([^"]*)"|null|LItem\.(\w+)\.id), \d+, (\d+)\)', m.group(3)):
        kind, key, lit, n = q.group(1), q.group(2), q.group(3), int(q.group(4))
        if kind == 'VANILLA':
            reqs.append([key, n])
        elif kind == 'CROP':
            reqs.append(['id:' + key, n])
        elif kind == 'FISH':
            reqs.append(['t:任意星级鱼', n])
        elif kind == 'FARMCROP':
            reqs.append(['t:任意星级作物', n])
        elif kind == 'LOOP':
            reqs.append(['id:' + (LI[[k for k, v in LI.items() if v['_name'] == lit][0]]['id'] if lit else key), n])
    HAND[lid] = (reqs, int(m.group(2)), m.group(4))


def parse_ref(s):
    if s.startswith('id:'):
        return ref_id(KEY2ID.get(s[3:], s[3:]))
    if s.startswith('t:'):
        return ref_t(s[2:])
    return ref_mc(s)


for lid, (reqs, n, note) in HAND.items():
    RECIPES.append({'st': '茶屋手作台 /chayou craft', 'link': 'cozylife.html#茶屋手作台', 'out': lid, 'n': n, 'ins': [[parse_ref(a), b] for a, b in reqs], 'note': note})
pct = lambda k, d: f'{round(live("loop.abyss-kitchen." + k, d) * 100):g}%'
seed_cap = live('loop.abyss-kitchen.seed-daily-cap', 6)
grow_h = live('loop.abyss-kitchen.grow-minutes', 180) / 60
grow_t = f'{grow_h:g} 小时'
ob('rock_salt', f'主世界挖天然石头 / 深板岩 / 凝灰岩时偶尔掉（{round(live("loop.salt.chance", 0.008) * 100, 1):g}%，探矿匠 {round(live("loop.salt.chance-miner", 0.03) * 100, 1):g}%），每天最多 {live("loop.salt.daily-cap", 192)} 个', 'cozylife.html#茶屋岩盐')
ob('seed_star_pepper', f'星渊 1–30 层：精英 {pct("chance-elite", 0.06)} / 首领 {pct("chance-boss", 0.30)} / 趣味房宝箱 {pct("chance-chest", 0.15)} 掉，每天最多 {seed_cap} 颗', 'cozylife.html')
ob('seed_moon_herb', f'星渊 31 层以后：精英 {pct("chance-elite", 0.06)} / 首领 {pct("chance-boss-ch2", 0.35)} 掉，每天最多 {seed_cap} 颗', 'cozylife.html')
ob('crop_star_pepper', f'把「星辉椒种子」种在主世界自己领地的耕地上，{grow_t}长成', 'cozylife.html')
ob('crop_moon_herb', f'把「月影香草种子」种在主世界自己领地的耕地上，{grow_t}长成', 'cozylife.html')
use('seed_star_pepper', f'右键耕地种下，{grow_t}长成星辉椒（只在主世界你自己的领地里种得活）')
use('seed_moon_herb', f'右键耕地种下，{grow_t}长成月影香草（只在主世界你自己的领地里种得活）')

# 宠物零食 / 小作台
for t in reg('PetCollars$Trick'):
    iid = 'pet_snack_' + t['id']
    setcat(iid, 'life')
    reqs = reg('NewItems')['SNACK_' + t['_name']]
    RECIPES.append({'st': '小作台（工坊 34 格）', 'link': 'items.html#宠物项圈', 'out': iid, 'n': 2, 'ins': [[ref_mc(x['mat']), x['n']] for x in reqs]})
RECIPES.append({'st': '小作台（工坊 34 格）', 'link': 'items.html#社交道具', 'out': 'share_dango', 'n': 2, 'ins': [[ref_mc(x['mat']), x['n']] for x in reg('NewItems')['DANGO']]})
RECIPES.append({'st': '小作台（工坊 34 格）', 'link': 'items.html#星渊补给', 'out': 'warm_teacup', 'n': 1, 'ins': [[ref_mc(x['mat']), x['n']] for x in reg('NewItems')['CUP']]})
for x in ('bug_frame', 'sakura_can', 'ranch_tag', 'gather_gloves', 'crystal_lens', 'chime_charm', 'firework_tube', 'photo_board', 'tea_letter', 'share_dango'):
    setcat(x, 'life')
setcat('ranch_tag', 'ranch')
setcat('sakura_can', 'tool')
for x in ('lure_river', 'lure_sea', 'lure_ice', 'lure_night'):
    setcat(x, 'bait')

# 帮工契约
for k in reg('HelperManager$Kind'):
    iid = 'helper_contract_' + k['id']
    setcat(iid, 'life')
    ob(iid, f'茶屋职介所（/bangong）签约：{k["price"]} 币', 'helpers.html')
    if iid in ITEMS:
        ITEMS[iid]['effect'] = [f'帮工会：{clean(k["work"])}', f'日薪 {k["wages"][0]} → {k["wages"][-1]} 币（熟练度 Lv1→5，只在真干活的日子扣）'] + \
            [e for e in ITEMS[iid]['effect'] if '右键' in e or '最多雇' in e]

# 疯狂星期四
for f in reg('CrazyThursday$Food'):
    iid = f['model']
    setcat(iid, 'food')
    f['defPrice'] = max(1, live('crazy-thursday.' + f['cfgKey'] + '.price', f['defPrice']))
    f['defLimit'] = max(0, live('crazy-thursday.' + f['cfgKey'] + '.daily-limit', f['defLimit']))
    ob(iid, f'疯狂星期四限定（每周四）：{f["defPrice"]} 币，每人每天限 {f["defLimit"]} 个', 'social.html')
setcat('kfc_bucket_hat', 'wardrobe')
ob('kfc_bucket_hat', '疯狂星期四全服拼单满档的纪念', 'social.html')
setcat('kfc_drumstick_throw', 'toy')

# 学徒套装
for p in reg('ApprenticeKit$Piece'):
    iid = next((m for m in MODEL2ID if m.startswith('apprentice_' + p['id'])), None)
    if iid:
        iid = MODEL2ID[iid]
        setcat(iid, 'apprentice')
        ob(iid, '新人进服自动发（学徒套装）；丢了在学徒手帐「补领」页补领', 'newbie.html')
        ITEMS[iid]['tags'].append('绑定本人')

# 乐器 / 玩具
for k in reg('Instruments$Kind'):
    iid = 'ins_' + k['id']
    setcat(iid, 'toy')
    ob(iid, f'茶屋杂货铺「野外玩具」：{max(0, live("instruments.price." + k["id"], k["defPrice"]))} 币', 'toys.html')
for t in reg('FieldToys$Toy'):
    setcat(t['model'], 'toy')
setcat('cheer_whip', 'toy')
ob('cheer_whip', f'茶屋杂货铺「野外玩具」：{max(0, live("loop.cheer-whip.price", 2000))} 币', 'toys.html')

# 暖冬
for k in reg('XmasFun')['KINDS']:
    iid = 'xmas_fun_' + k['id']
    setcat(iid, 'xmas')
    ob(iid, f'暖冬铃铛节「趣味道具」：{max(1, live("xmas.fun.price." + k["id"], k["price"]))} 个铃铛 / {k["pack"]} 个，' + (f'整个活动限购 {k["limit"]} 个' if k['id'] == 'bell' else f'每天限 {k["limit"]} 次'), 'xmas.html')
for f in reg('XmasLimited')['FISH']:
    iid = 'xmas_fish_' + f['id']
    setcat(iid, 'xmas')
    ob(iid, '暖冬铃铛节「冰湖垂钓」：活动期间去冰湖钓（每天有次数）', 'xmas.html')
for d in reg('XmasLimited')['DISHES']:
    iid = 'xmas_dish_' + d['id']
    setcat(iid, 'xmas')
    ins = [[ref_mc(m), n] for m, n in d['needs'].items()]
    if d.get('needFish'):
        ins.append([ref_t('任意冰湖限定鱼'), 1])
    RECIPES.append({'st': '暖冬厨房（/xmas → 暖冬限定）', 'link': 'xmas.html', 'out': iid, 'n': d['makes'], 'ins': ins})
for e in reg('XmasEvent')['DEF_SHOP']:
    for sp in e['specs']:
        kind, _, val = sp.partition(':')
        tgt = None
        if kind == 'furniture':
            tgt = KEY2ID.get('furn:' + val.split(':')[0])
        elif kind == 'wardrobe':
            tgt = 'wd_' + val.replace('.', '_')
        if tgt:
            ob(tgt, f'暖冬铃铛节兑换铺：' + (f'{e["price"]} 铃铛' if len(e['specs']) == 1 else f'「{cname(e["name"])}」{e["price"]} 铃铛') + f'，限 {e["limit"]} 次（活动期 12-24 – 01-03，兑换到 01-10）', 'xmas.html')
for day, rw in reg('XmasEvent')['DEF_CAL'].items():
    for sp in rw:
        kind, _, val = sp.partition(':')
        tgt = KEY2ID.get('furn:' + val.split(':')[0]) if kind == 'furniture' else ('wd_' + val.replace('.', '_') if kind == 'wardrobe' else None)
        if tgt:
            ob(tgt, f'暖冬日历第 {day} 天的当天礼', 'xmas.html')
for tier, rw in reg('XmasEvent')['DEF_TIER_REWARDS'].items():
    for sp in rw:
        kind, _, val = sp.partition(':')
        if kind == 'furniture' and KEY2ID.get('furn:' + val.split(':')[0]):
            ob(KEY2ID['furn:' + val.split(':')[0]], f'浮宫大雪松第 {tier} 档全员奖励', 'xmas.html')
setcat('xmas_sapling', 'xmas')
ob('xmas_sapling', '暖冬铃铛节「暖冬限定」里领 / 换（每天有次数）', 'xmas.html')

# 其他零散
CATMAP = {'bond_token': 'life', 'build_wand': 'tool', 'signin_card': 'life', 'job_change_card': 'life', 'elevator': 'tool', 'keepsake_four_seasons': 'life',
          'gacha_fuqian': 'life', 'tutorial_shovel': 'tool', 'tutorial_stick': 'tool', 'mystery_brew': 'food', 'festival_lantern': 'furniture',
          'monster_trophy': 'adventure', 'guild_token': 'adventure', 'claim_wand': 'tool'}
for k, v in CATMAP.items():
    setcat(k, v)
for x in list(ITEMS):
    if x.startswith('tea_tray_'):
        setcat(x, 'forge')

# ================================================================ 3. 小游戏道具（CozyGames 源码里的 gameItem(...)）
gsrc = ''
for f in glob.glob(os.path.join(SHUMC, 'plugin-src/CozyGames/src/**/*.java'), recursive=True):
    gsrc += open(f, encoding='utf-8').read()
GAME_OF = {'ph_': '家具躲猫猫', 'sp_': '碎茶盘', 'pk_': '樱花跑酷', 'leave': '所有小游戏', 'rules': '所有小游戏'}
for m in re.finditer(r'gameItem\("(\w+)",\s*Material\.(\w+),\s*"([^"]+)"(.*?)\)\);', gsrc, re.S):
    gid, mat, nm, rest = m.groups()
    iid = 'game_' + gid
    if iid in ITEMS:
        continue
    lore = [clean(x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"', rest)]
    lore = [x for x in re.findall(r'"((?:[^"\\]|\\.)*)"', rest) if x.strip() == x and len(x) > 3]
    lore = [clean(x) for x in lore]
    which = next((v for k, v in GAME_OF.items() if gid.startswith(k)), '小游戏')
    r = add(iid, cname(nm), 'games', mat=mat.lower(), effect=lore)
    r['tags'].append('只在小游戏里')
    ob(iid, f'进「{which}」开局时自动发到快捷栏，离开小游戏收回', 'games.html')

# ================================================================ 4. 衣橱外观（解锁进衣橱，不是背包物品）
WC = reg('WardrobeCatalog')
SRC = {s['_name']: s for s in reg('WardrobeCatalog$Source')}
SLOT_CN = {'HAT': '帽饰', 'BACK': '背饰', 'OUTFIT': '套装', 'WEAPON': '武器皮肤', 'TRAIL': '特效', 'ARMOR': '护甲外观', 'FOOT': '脚印'}
for pid, s in WC['SINGLES'].items():
    if s.get('retired'):
        continue
    p = s['piece']
    iid = 'wd_' + pid.replace('.', '_')
    r = add(iid, cname(p['name']), 'wardrobe', wmodel=p.get('model'), effect=[clean(p['desc']), f'衣橱「{SLOT_CN.get(p["slot"], p["slot"])}」页的外观，换上只改样子、没有属性'])
    r['tags'].append('解锁进衣橱')
    so = SRC.get(s['source'], {})
    unit = so.get('unit', '')
    price = f'：{s["price"]:,} {unit}' if s.get('price') and unit else ''
    ob(iid, clean(so.get('where', s['source'])) + price, 'items.html#衣橱')
for h in reg('MembershipManager')['FREE_HATS_197'] + reg('MembershipManager')['FREE_BACKS_G10']:
    iid = 'wd_' + h.replace('.', '_')
    ob(iid, '茶屋会员（茶友 / 掌柜）期间免费用', 'member.html')

# ================================================================ 5. 手写补充（货币、原版饵、个别来源）
CFG_RE = re.compile(r'\{cfg:([\w.\-]+)=(\d+)\}')


def X(t):
    def sub(m):
        v = live(m.group(1), int(m.group(2)))
        return f'{v:,}' if v >= 1000 else str(v)
    return CFG_RE.sub(sub, t) if isinstance(t, str) else t


for e in EXTRA['entries']:
    r = add(e['id'], e['name'], e['cat'], mat=e.get('mat'), model=e.get('model'), icon=e.get('icon'))
    r['effect'] = [X(x) for x in e.get('effect', r['effect'])]
    for o in e.get('obtain', []):
        ob(e['id'], X(o[0]), o[1] if len(o) > 1 else None)
    for u in e.get('uses', []):
        use(e['id'], X(u[0]), u[1] if len(u) > 1 else None)
    r['tags'] += e.get('tags', [])
    r['alias'] += e.get('alias', [])
for iid, e in EXTRA['patch'].items():
    if iid not in ITEMS:
        print('extra.patch 没有这件：', iid)
        continue
    for o in e.get('obtain', []):
        ob(iid, X(o[0]), o[1] if len(o) > 1 else None)
    for u in e.get('uses', []):
        use(iid, X(u[0]), u[1] if len(u) > 1 else None)
    if 'effect' in e:
        ITEMS[iid]['effect'] = e['effect']
    if 'cat' in e:
        ITEMS[iid]['cat'] = e['cat']
    ITEMS[iid]['alias'] += e.get('alias', [])
    ITEMS[iid]['tags'] += e.get('tags', [])
    if e.get('name'):
        ITEMS[iid]['name'] = e['name']

# ================================================================ 6. 百科里的工作台合成格 / 兑换表 / 信息框
PAGES = json.loads(re.search(r'window\.SHUMC_NAV = (\[.*?\]);', open(os.path.join(ROOT, 'assets/js/nav.js'), encoding='utf-8').read(), re.S).group(1))
PAGES = [p for p in PAGES if p['href'] != 'items-db.html']   # 物品查询页本身是这份数据画的
NAME2ID = {}
for r in ITEMS.values():
    NAME2ID.setdefault(r['name'], r['id'])


def slot_ref(sp):
    did = re.search(r'data-id="([^"]*)"', sp)
    tip = re.search(r'data-tip="([^"]*)"', sp)
    ct = re.search(r'<b class="ct">([\d,]+)</b>', sp)
    n = int(ct.group(1).replace(',', '')) if ct else 1
    tipn = html.unescape(tip.group(1)) if tip else ''
    if did:
        d = did.group(1)
        if d.startswith('shumc:'):
            iid = MODEL2ID.get(d[6:]) or (d[6:] if d[6:] in ITEMS else None)
            if iid:
                return ref_id(iid), n
        if d.startswith('minecraft:') and (not tipn or tipn == VAN_NAME.get(d[10:], tipn)):
            return ref_mc(d[10:]), n
    if tipn in NAME2ID:
        return ref_id(NAME2ID[tipn]), n
    if did and did.group(1).startswith('minecraft:'):
        return {'mc': did.group(1)[10:].upper(), 'as': tipn}, n
    return ref_t(tipn), n


def sections(body):
    out, cur_id, cur_t = [], '', ''
    for part in re.split(r'(<h[23][^>]*>.*?</h[23]>)', body, flags=re.S):
        hm = re.match(r'<h[23][^>]*?(?:id="([^"]*)")?[^>]*>(.*?)</h[23]>', part, re.S)
        if hm:
            cur_id, cur_t = hm.group(1) or cur_id, re.sub(r'<[^>]+>', '', hm.group(2)).strip()
            continue
        out.append((cur_id, cur_t, part))
    return out


FALLBACK = {}
SLOT_RE = r'<span class="slot[^"]*"[^>]*>(?:<img[^>]*>)?(?:<b class="ct">[^<]*</b>)?</span>'
WIKI_SEC = []   # (page, title, id, heading, plaintext)
for p in PAGES:
    s = open(os.path.join(ROOT, p['href']), encoding='utf-8').read()
    m = re.search(r'<main class="content">(.*)</main>', s, re.S)
    body = m.group(1) if m else ''
    for sid, stitle, part in sections(body):
        link = p['href'] + ('#' + sid if sid else '')
        WIKI_SEC.append((p['href'], p['title'], sid, stitle, part))
        # 工作台合成格
        for rm in re.finditer(r'<div class="mc-recipe">.*?<div class="mc-gui-title">(.*?)</div>.*?<div class="mc-grid">(.*?)</div><i class="mc-arrow"[^>]*></i>(' + SLOT_RE + r')', part, re.S):
            title = re.sub(r'<[^>]+>', '', rm.group(1)).strip()
            outr, outn = slot_ref(rm.group(3))
            if 'id' not in outr:
                continue
            cnt = {}
            for sp in re.findall(SLOT_RE, rm.group(2)):
                if 'empty' in sp.split('>')[0]:
                    continue
                rr, n = slot_ref(sp)
                k = json.dumps(rr, ensure_ascii=False)
                cnt[k] = cnt.get(k, 0) + n
            ins = [[json.loads(k), v] for k, v in cnt.items()]
            if not any(x['out'] == outr['id'] and x['st'].startswith('工作台') for x in RECIPES):
                RECIPES.append({'st': title.split('·')[0].strip() + ('（' + title.split('·', 1)[1].strip().replace(' · ', '，') + '）' if '·' in title else ''),
                                'link': link, 'out': outr['id'], 'n': outn, 'ins': ins})
        # 兑换表（村民交易式）
        for tb in re.finditer(r'<div class="mc-trades"><div class="t-head">(.*?)</div>(.*?)</div>\s*(?=<(?:/section|h[23]|p|div class="mc-trades"|ul|figure|div class="callout|div class="table-wrap|$))', part, re.S):
            head = re.sub(r'<[^>]+>', '', html.unescape(tb.group(1))).strip()
            for tr in re.finditer(r'<div class="trade[^"]*"><div class="t-row"><span class="t-cost">(.*?)</span><i class="t-arrow"[^>]*></i>(.*?)</div><div class="t-info">(.*?)</div></div>', tb.group(2), re.S):
                outs = re.findall(SLOT_RE, tr.group(2))
                if not outs:
                    continue
                info = tr.group(3)
                g = lambda c: html.unescape(re.sub(r'<[^>]+>', '', (re.search(r'<[^>]*class="' + c + r'"[^>]*>(.*?)</(?:div|span)>', info, re.S) or [None, ''])[1])).strip()
                costs = [slot_ref(sp) for sp in re.findall(SLOT_RE, tr.group(1))]
                bits = [x for x in (g('t-price'), g('t-limit'), g('t-req')) if x]
                for o in outs:
                    rr, n = slot_ref(o)
                    if 'id' not in rr:
                        continue
                    txt = f'{head}：' + '，'.join(bits)
                    ob(rr['id'], clean(txt), link, {'st': head, 'out': rr['id'], 'n': n, 'ins': [[c, k] for c, k in costs]})
        # 信息框
        for ib in re.finditer(r'<aside class="infobox.*?<div class="ib-title">(.*?)</div>(.*?)</aside>', part, re.S):
            img = re.search(SLOT_RE, ib.group(2))
            rr = slot_ref(img.group(0))[0] if img else ref_t(re.sub(r'<[^>]+>', '', ib.group(1)))
            iid = rr.get('id') or NAME2ID.get(clean(re.sub(r'<[^>]+>', '', ib.group(1))))
            if not iid:
                continue
            for dt, dd in re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>', ib.group(2), re.S):
                v = clean(html.unescape(re.sub(r'<[^>]+>', ' ', dd)))
                if dt in ('来源', '怎么拿', '免费拿', '在哪', '价格') and v:
                    ob(iid, (dt + '：' if dt in ('价格', '在哪') else '') + v, link)
                elif dt == '用途' and v:
                    use(iid, v, link)

        # 表格里「价格 / 获得」「哪里拿」「材料」「配方」「用途」这类列：首列是物品名的行
        for tb in re.findall(r'<table.*?</table>', part, re.S):
            ths = [clean(html.unescape(re.sub(r'<[^>]+>', '', x))) for x in re.findall(r'<th[^>]*>(.*?)</th>', tb, re.S)]
            if not ths:
                continue
            cols = [(i, h) for i, h in enumerate(ths) if re.search(r'获得|获取|哪里|怎么拿|^来源|^在哪$|^价格|^材料$|^配方$|^用途$|在哪买|哪里拿|^兑换$', h) and not re.search(r'在哪页|在哪看|换一件|换碎片|试衣间', h)]
            if not cols:
                continue
            for row in re.findall(r'<tr[^>]*>(.*?)</tr>', tb, re.S):
                tds = re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)
                if len(tds) < 2:
                    continue
                first = tds[0]
                fid = None
                sm = re.search(SLOT_RE, first)
                if sm:
                    rr = slot_ref(sm.group(0))[0]
                    fid = rr.get('id')
                fname = clean(html.unescape(re.sub(r'<[^>]+>', ' ', first)))
                fname = re.sub(r'\s*(12-\d+ 新|新)$', '', fname)
                if not fid:
                    fid = NAME2ID.get(fname) or NAME2ID.get(re.sub(r'（.*?）', '', fname).strip())
                if not fid:
                    continue
                for i, h in cols:
                    if i >= len(tds) or i == 0:
                        continue
                    v = clean(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(SLOT_RE, ' ', re.sub(r'<span class="slots">.*?</span></span>', ' ', tds[i], flags=re.S)))))
                    if not v or v in ('—', '-', '–'):
                        continue
                    if h == '用途':
                        use(fid, v, link)
                    elif h == '价格':
                        FALLBACK.setdefault(fid, []).append((f'价格：{v}', link))
                    elif h in ('材料', '配方'):
                        ob(fid, f'{h}：{v}', link)
                    else:
                        ob(fid, v, link)

# ================================================================ 7. 配方 → 来源 / 用途
for rc in RECIPES:
    out = rc['out']
    if out not in ITEMS:
        continue
    ob(out, rc['st'], rc['link'], {'st': rc['st'], 'out': out, 'n': rc['n'], 'ins': rc['ins'], 'note': clean(rc.get('note', ''))})
    for ref, n in rc['ins']:
        if 'id' in ref and ref['id'] in ITEMS and ref['id'] != out:
            r = ITEMS[ref['id']]
            key = 'into:' + out
            if any(u.get('k') == key for u in r['uses']):
                continue
            r['uses'].append({'k': key, 'into': out, 'n': n, 'st': rc['st'], 'l': rc['link']})

# ================================================================ 8. 出货价（茶屋行情：1 星 / 珍品底价 = 原价 × 平衡倍率，行情前）
for m in DUMP['market']:
    key = m['key']
    iid = None
    if key.startswith('farm_'):
        iid = KEY2ID.get(key[5:]) or ('home_' + key[10:] if key.startswith('farm_home_') else None)
    elif key.startswith('home_'):
        iid = key
    elif key.startswith('fish_'):
        iid = KEY2ID.get('fish:' + key[5:])
    elif key.startswith('bug_'):
        iid = key[4:]
    elif key.startswith('ranch_'):
        iid = key[6:]
    elif key.startswith('craft_'):
        iid = key[6:]
    elif key.startswith('feast_'):
        iid = (MODEL2ID.get(m.get('model') or '') or m.get('model'))
    elif key.startswith('spice_'):
        iid = key[6:]
    elif key.startswith('adv_'):
        iid = key[4:]
    elif key == 'spec_tea_bud' or m.get('model') == 'tea_bud':
        iid = 'tea_bud'
    elif key.startswith('crop_'):
        continue   # 原版作物（不带星的）
    if not iid or iid not in ITEMS:
        continue
    p1, p4 = m['ref1'] * m['mult'], m['ref4'] * m['mult']
    f = lambda v: (f'{v:.1f}'.rstrip('0').rstrip('.') if v < 10 else f'{round(v):,}')
    if m['cat'] == 'fish' and not key.startswith('bug_'):
        txt = f'{f(p1)} 币（中等体型普通）~ {f(p4)} 币（巨物 + 最高品质）'
    elif abs(p1 - p4) < 0.05:
        txt = f'{f(p1)} 币'
    else:
        txt = f'{f(p1)} 币（普通）~ {f(p4)} 币（最高品质）'
    ITEMS[iid]['sell'] = txt
    ITEMS[iid]['sell_cat'] = {'farm': '农', 'fish': '渔 · 虫', 'ranch': '牧', 'craft': '工坊', 'adventure': '冒险'}.get(m['cat'], '')

# ================================================================ 9. 百科链接：自动找讲这件东西的小节
def plain(s):
    s = re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', s))


SEC_TXT = [(pg, ti, sid, st, plain(part), part) for pg, ti, sid, st, part in WIKI_SEC]
PREF = {
    'farm': ['farming.html', 'homestyle.html', 'recipes.html'], 'food': ['recipes.html', 'crafts.html', 'homestyle.html', 'cozylife.html'],
    'ingredient': ['homestyle.html', 'recipes.html'], 'fish': ['fishing.html'], 'bug': ['fishing.html'], 'bait': ['fishing.html', 'cozylife.html'],
    'ranch': ['farming.html'], 'tool': ['tools.html', 'items.html', 'recipes.html', 'economy.html'], 'forge': ['crafts.html', 'recipes.html'],
    'adventure': ['adventure.html'], 'abyss': ['abyss.html', 'abyss2.html', 'items.html'], 'furniture': ['furniture.html', 'models.html'],
    'toy': ['toys.html'], 'life': ['items.html', 'social.html'], 'apprentice': ['newbie.html'], 'xmas': ['xmas.html'],
    'wardrobe': ['items.html', 'gacha.html', 'member.html'], 'games': ['games.html'], 'currency': ['economy.html'],
}
for r in ITEMS.values():
    if r.get('wiki'):
        continue
    nm, cat = r['name'], r.get('cat')
    model = r.get('model') or ''
    best, score = None, 0
    for pg, ti, sid, st, txt, part in SEC_TXT:
        s = 0
        if model and ('shumc:' + model + '"') in part:
            s += 6
        if len(nm) >= 2 and nm in txt:
            s += 3 + min(3, txt.count(nm))
        if nm and nm in st:
            s += 6
        if s == 0:
            continue
        if pg in PREF.get(cat, []):
            s += 4 - PREF[cat].index(pg)
        if pg in ('index.html', 'faq.html', 'commands.html', 'route.html', 'models.html'):
            s -= 3
        if s > score:
            best, score = (pg, ti, sid, st), s
    if best and score >= 5:
        r['wiki'] = {'h': best[0] + ('#' + best[2] if best[2] else ''), 'p': best[1], 's': best[3]}

# ================================================================ 10. 收尾：图标、名字查重、别名、输出
for r in ITEMS.values():
    if not r.get('cat'):
        print('没分类：', r['id'], r['name'], r.get('group'))
        r['cat'] = 'life'
    if not r.get('icon'):
        r['icon'] = icon_for(r.get('model'), None, r['id'])
    if not r.get('icon') and (r.get('model') or '').startswith('home_portion_') and not os.path.exists(os.path.join(PACK, 'items', r['model'] + '.json')):
        # 材质包缺这几份宴席的「一份」模型（游戏里显示成缺图），借宴席本身的图标
        r['icon'] = icon_for('feast_' + r['model'][13:], None, None)
        r['icon_note'] = '材质包没有 ' + r['model']
    if not r.get('icon') and r['id'] in ('wd_apprentice_hat', 'wd_apprentice_outfit'):
        r['icon'] = icon_for({'wd_apprentice_hat': 'apprentice_hat_v0', 'wd_apprentice_outfit': 'apprentice_haori_v0'}[r['id']], None, None)
    if not r.get('icon'):
        # 百科页面里已经配过图的同名物品（扭蛋奖品渲染图、家具图……）
        w = NAMES.get(r['name'])
        if w and w.get('src') in ('wiki', 'manual') and not str(w.get('icon', '')).startswith(('PACK:', 'VANILLA:')) and os.path.exists(os.path.join(ROOT, w['icon'])):
            r['icon'] = w['icon']
    if not r.get('icon') and r.get('mat'):
        r['icon'] = van_icon(r['mat'])
    if r['cat'] == 'wardrobe' and r['id'].startswith('wd_'):
        wm, slot = r.get('wmodel') or '', r['id'][3:].split('_')[0]
        cands = {'hat': ['wd6_hat_' + wm.replace('v6_', ''), 'wd_hat_' + wm, 'apprentice_hat_v0' if wm == 'hat' else ''],
                 'back': ['wd5_icon_back_' + wm], 'outfit': ['wd_outfit_' + wm + '_chest', 'apprentice_haori_v0' if wm == 'outfit' else '']}.get(slot, [])
        for c in cands:
            if c and (os.path.exists(os.path.join(PACK, 'items', c + '.json')) or os.path.exists(os.path.join(ROOT, f'images/items/{c}.png'))):
                ic = icon_for(c, None, None)
                if ic:
                    r['icon'] = ic
                    break
    if not r.get('wiki'):
        p = CAT_PAGE[r['cat']]
        r['wiki'] = {'h': p, 'p': next((x['title'] for x in PAGES if x['href'] == p.split('#')[0]), ''), 's': ''}
    # 兜底：百科表格里只有价格的、代码说明里写的「来源：」
    if not r['obtain']:
        for t, l in FALLBACK.get(r['id'], []):
            ob(r['id'], t, l)
    # 代码和百科表格各写了一遍的同一个价（「360 币」和「柚子家具馆：360 币」）：留字多的那条
    def nums(t):
        return set(re.findall(r'\d+(?:\.\d+)?', t.replace(',', '')))
    units = lambda t: set(re.findall(r'币|铃铛|徽章|星尘|印章', t))
    keep = []
    for e in r['obtain']:
        n1, u1 = nums(e['t']), units(e['t'])
        dupe = not e.get('r') and n1 and u1 and any(
            o is not e and not o.get('r') and len(o['t']) > len(e['t']) and n1 <= nums(o['t']) and u1 <= units(o['t'])
            and len(set(re.findall(r'[\u4e00-\u9fff]', e['t'])) - set(re.findall(r'[\u4e00-\u9fff]', o['t'])) - set('价格页的在里卖')) <= 3 for o in r['obtain'])
        if dupe:
            DEDUP.append((r['id'], e['t']))
        else:
            keep.append(e)
    r['obtain'] = keep
    src_l = r.pop('src_lore', []) or []
    if not r['obtain']:
        for s in src_l:
            ob(r['id'], s)
    if not r.get('sell'):
        sl = ' '.join(r.pop('sell_lore', []) or [])
        if re.search(r'系统不收|不能出货|不收购', sl) or r['cat'] in ('furniture', 'wardrobe', 'currency', 'games', 'apprentice'):
            r['sell'] = '' if r['cat'] in ('wardrobe', 'currency', 'games') else '不能卖给系统'
        elif '/sell' in sl:
            r['sell'] = '能 /sell（今天的价看 /hangqing）'
    r.pop('sell_lore', None)
    if r['id'] in NOT_OPEN and '尚未开放' not in r['tags']:
        r['tags'].insert(0, '尚未开放')
        r['notopen'] = 1
    for x, y in (('钓竿', '鱼竿'), ('鱼竿', '钓竿'), ('诱饵', '鱼饵')):
        if x in r['name']:
            r['alias'].append(r['name'].replace(x, y))
    py = lazy_pinyin(r['name'], errors='ignore')
    r['py'] = ''.join(py)
    r['pyi'] = ''.join(x[0] for x in py if x)
    r['alias'] = sorted(set(a for a in r['alias'] + r.pop('aliases_extra', []) if a and a != r['name']))

# 名字一样的（不同物品同名）加分类区分
seen = {}
for r in ITEMS.values():
    seen.setdefault(r['name'], []).append(r)
for nm, lst in seen.items():
    if len(lst) > 1:
        for r in lst:
            r['dup'] = CAT_NAME[r['cat']]

out = []
order = {k: i for i, (k, _, _) in enumerate(CATS)}
for r in sorted(ITEMS.values(), key=lambda r: (order[r['cat']], r['id'])):
    o = {'id': r['id'], 'n': r['name'], 'c': r['cat'], 'i': r.get('icon') or '', 'e': [x for x in r['effect'] if x][:12], 'o': r['obtain'], 'u': r['uses']}
    for k, kk in (('sell', 's'), ('sell_cat', 'sc'), ('tags', 'tg'), ('alias', 'a'), ('py', 'py'), ('pyi', 'pi'), ('dup', 'd'), ('notopen', 'x'), ('model', 'm'), ('stack', 'st'), ('zone', 'z')):
        if r.get(k):
            o[kk] = r[k]
    o['w'] = r['wiki']
    out.append(o)
# 配方里用到的原版物品：名字 + 图标（页面上画物品格）
MC = {}
for o in out:
    for e in o['o']:
        for ref, _ in (e.get('r') or {}).get('ins', []):
            if 'mc' in ref and ref['mc'] not in MC:
                MC[ref['mc']] = {'n': van_name(ref['mc']), 'i': van_icon(ref['mc']) or ''}
db = {'v': 1, 'live': bool(LIVE.get('CozyLife')), 'cats': [{'k': k, 'n': n, 'h': p} for k, n, p in CATS], 'mc': MC, 'versions': DUMP['versions'], 'items': out}
json.dump(db, open(os.path.join(ROOT, 'assets/items-db.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
cc = Counter(o['c'] for o in out)
print(len(out), '件', ' '.join(f'{CAT_NAME[k]} {v}' for k, v in sorted(cc.items(), key=lambda kv: order[kv[0]])))
print('新补图标', len(NEW_ICONS), '张；没图标', sum(1 for o in out if not o['i']), '件；没来源', sum(1 for o in out if not o['o']), '件；没作用', sum(1 for o in out if not o['e']), '件')
print('线上配置：' + ('已读 ' + LIVE_DIR if LIVE else '没有（全按代码缺省）') + f'；和代码缺省不同 {len(set(LIVE_DIFF))} 项')
for d in sorted(set(LIVE_DIFF)):
    print('  ', d)
print('尚未开放', sorted(NOT_OPEN))
print('合并重复来源', len(DEDUP), '条')
if os.environ.get('SHOW_DEDUP'):
    for x in DEDUP:
        print('  ', *x)
print('assets/items-db.json', os.path.getsize(os.path.join(ROOT, 'assets/items-db.json')), '字节')
