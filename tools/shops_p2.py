#!/usr/bin/env python3
"""polish-2（2026-12-13）：把剩下的商店 / 商人表换成村民交易式（.mc-trades）。

每一行的价格 / 限购 / 条件都照 SHUMC 仓库 13402e0e（= rel1129 构建源码）逐行抄的，出处写在每组数据上面。
一次性转换：转完的页面就是源文件，以后改价直接改页面。再跑一遍不会重复（找不到原表就跳过）。

  SHUMC_PACK=/tmp/shumc-ref/resource-pack python3 tools/shops_p2.py
"""
import html as H
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mc_icons  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.environ.get('SHUMC_PACK', '/tmp/shumc-ref/resource-pack') + '/assets/shumc/textures/item/'
os.chdir(ROOT)


def icon(ref):
    """'p:xxx' 材质包贴图 / 'v:xxx' 原版物品或方块 / 'w:path' 百科里已有的图。"""
    kind, name = ref.split(':', 1)
    if kind == 'w':
        assert os.path.exists(name), name
        return name, ''
    if kind == 'p':
        dst = f'images/items/{name}.png'
        if not os.path.exists(dst):
            shutil.copy(PACK + name + '.png', dst)
        return dst, 'shumc:' + name
    p = mc_icons.vanilla_icon(name)
    assert p, 'no vanilla icon ' + name
    return p, 'minecraft:' + name


def short(n):
    if n < 1000:
        return str(n)
    return (f'{n / 1000:.1f}'.rstrip('0').rstrip('.')) + 'k'


def slot(name, ref, count=None, lore=''):
    src, iid = icon(ref)
    a = f' data-tip="{H.escape(name)}"'
    if lore:
        a += f' data-lore="{H.escape(lore)}"'
    if iid:
        a += f' data-id="{iid}"'
    ct = ''
    if count not in (None, 1, '1'):
        c = str(count)
        ct = f'<b class="ct{" long" if len(c) > 2 else ""}">{H.escape(c)}</b>'
    return f'<span class="slot" tabindex="0"{a}><img src="{src}" alt="{H.escape(name)}" loading="lazy">{ct}</span>'


CUR = {  # 货币格
    'coin': ('茶屋币', 'w:images/mc/coin.png', '币'),
    'dust': ('星尘', 'w:images/mc/stardust.png', '星尘'),
    'badge': ('星辉徽章', 'p:abyss_star_badge', '徽章'),
    'contrib': ('公会贡献度', 'p:ui_guild_crest', '贡献'),
    'luck': ('福气值', 'p:ui_koi_pool', '福气'),
    'stamp': ('合作印章', 'p:ui_coop_order', '枚印章'),
}


def fmt(n):
    return f'{n:,}'


def cost(kind, n):
    name, ref, unit = CUR[kind]
    return slot(name, ref, short(n), f'{fmt(n)} {unit}')


def trade(costs, result, name, price, tags=(), note=''):
    t = ''.join(f'<span class="{c}">{x}</span>' for c, x in tags)
    return ('<div class="trade"><div class="t-row"><span class="t-cost">' + ''.join(costs) + '</span>'
            '<i class="t-arrow" aria-hidden="true"></i>' + result + '</div>'
            f'<div class="t-info"><div class="t-name">{name}</div><div class="t-price">{price}</div>{t}'
            + (f'<div class="t-note">{note}</div>' if note else '') + '</div></div>')


def block(title, rows):
    return '<div class="mc-trades"><div class="t-head">' + title + '</div>\n' + '\n'.join(rows) + '\n</div>'


LIMIT = lambda s: ('t-limit', s)  # noqa: E731
REQ = lambda s: ('t-req', s)  # noqa: E731


def coin_rows(data):
    out = []
    for name, ref, cnt, price, tags, note in data:
        out.append(trade([cost('coin', price)], slot(name, ref, cnt, note), name + (f' ×{cnt}' if cnt and cnt != 1 else ''),
                         f'{fmt(price)} 币', tags, note))
    return out


# ---------------------------------------------------------------- 杂货铺 /shop（CozyLifePlugin.ShopGood、SHOP_TOOLS_B / SHOP_SUPPLIES_J；转职卡价 / 限购 config job-change-card）
SHOP_TOOLS = [
    ('茶屋金铲圈地杖', 'p:claim_wand', None, 120, [], '右键两点圈地'),
    ('樱花纸伞', 'p:sakura_umbrella', None, 680, [], '缓降 + 速度 I，飘樱花'),
    ('茶屋传呼铃', 'p:mochi_bell', None, 450, [], '右键回主城'),
    ('星露丰收镰', 'p:harvest_sickle', None, 780, [], '3×3 收割补种'),
    ('芝芝幸运御守', 'p:lucky_charm', None, 980, [], '一直有幸运 I'),
    ('甘露浇水壶', 'p:water_wand', None, 580, [], '3×3 浇水并催熟'),
    ('随身茶屋背包', 'p:mochi_backpack', None, 680, [], '27 格'),
    ('星露磁铁指环', 'p:magnet_ring', None, 520, [], '吸附掉落物和经验球'),
    ('登山大背包', 'p:mochi_backpack_big', None, 3000, [], '54 格，只有主人能开（<a href="items.html#登山大背包">详情</a>）'),
]
SHOP_SUPPLIES = [
    ('招牌樱花抹茶拿铁', 'p:matcha_latte', None, 90, [], '速度 I 2 分钟 + 脚下飘樱花'),
    ('矿工浓缩冰美式', 'p:miner_coffee', None, 120, [], '急迫 II + 夜视 3 分钟'),
    ('命名牌', 'v:name_tag', None, 180, [], ''),
    ('茶屋转职卡', 'p:job_change_card', None, 3000, [LIMIT('每周 1 张')], '换专精冷却中也能马上换一次（<a href="jobs.html#转职卡">转职卡</a>）'),
    ('樱花建造礼盒', 'v:cherry_sapling', None, 240, [], '樱花原木 ×32 + 樱花树苗 ×4 + 落樱花瓣 ×16 + 灯笼 ×8'),
    ('柔光建筑礼盒', 'v:sea_lantern', None, 280, [], '海晶灯 ×8 + 萤石 ×8'),
    ('附魔之瓶', 'v:experience_bottle', 16, 360, [LIMIT('每天 2 次')], ''),
    ('金苹果', 'v:golden_apple', 2, 520, [LIMIT('每天 2 次')], ''),
    ('烟花火箭', 'v:firework_rocket', 32, 180, [], ''),
    ('不死图腾', 'v:totem_of_undying', None, 2800, [LIMIT('每周 1 次')], ''),
    ('潜影盒', 'w:images/mc/block/shulker_box.png', None, 2400, [LIMIT('每周 2 次')], ''),
    ('经验修补附魔书', 'v:enchanted_book', None, 3800, [LIMIT('每周 1 次')], ''),
    ('鞘翅', 'v:elytra', None, 6800, [LIMIT('一辈子 1 次')], ''),
]

# ---------------------------------------------------------------- 称号（CozyLifePlugin.TitleType 281–286）
TITLES = [('樱花茶客', 'v:cherry_sapling', 0), ('垂钓大师', 'v:fishing_rod', 200), ('茶屋主厨', 'v:cake', 300),
          ('萌宠饲养员', 'v:honeycomb', 400), ('秘境勇者', 'v:diamond_sword', 600), ('茶屋名誉镇长', 'v:nether_star', 1200)]

# ---------------------------------------------------------------- 建材百货（BuildingStoreManager；限购 building-store.daily-limit 64、ITEM_CAPS sponge 4 / iron_block 2、建筑棒 1）
BUILD_COMMON = [
    ('16 色染料（彩色与玻璃页）', 'v:red_dye', 16, 64, [], ''),
    ('常见树叶（橡木、云杉等 7 种）', 'v:oak_leaves', 64, 96, [], ''),
    ('樱花 / 杜鹃 / 苍白橡木树叶', 'v:cherry_leaves', 64, 128, [], ''),
    ('盛开的杜鹃树叶', 'v:flowering_azalea_leaves', 64, 160, [], ''),
    ('末地烛', 'w:images/mc/item/end_rod.png', 16, 128, [], ''),
    ('雪', 'v:snow_block', 64, 40, [], '薄雪层，可叠 8 层'),
    ('冰', 'v:ice', 32, 96, [], ''),
    ('浮冰', 'v:packed_ice', 32, 128, [], ''),
    ('蓝冰', 'v:blue_ice', 16, 160, [], ''),
]
BUILD_NEW = [
    ('小花 14 种（庭院与室内 → 花）', 'v:poppy', 16, 48, [], '蒲公英、虞美人、兰花、郁金香 4 色、矢车菊、铃兰、粉红色花簇、野花簇等'),
    ('稀有花 5 种', 'v:torchflower', 8, 96, [], '火把花、瓶子草、张开 / 闭合的眼眸花、仙人掌花'),
    ('两格高的花 4 种', 'v:sunflower', 8, 64, [], '向日葵、丁香、玫瑰丛、牡丹'),
    ('铁块（铜饰页）', 'v:iron_block', 4, 480, [LIMIT('每天 2 份')], '铁锭去铁匠铺买'),
    ('朱砂 / 硫磺（石材页）', 'v:cinnabar', 64, 96, [], '磨制 160 币、砖 176 币；台阶减半、楼梯 ×1.5、墙同价'),
    ('雕纹朱砂 / 雕纹硫磺', 'v:chiseled_cinnabar', 64, 200, [], ''),
    ('茶屋电梯（16 色，梯子 · 电梯 · 建筑棒页）', 'w:images/items/elevator_white.png', 2, 160, [], '同一竖列放两块，跳一下上楼、Shift 下楼（<a href="building.html#电梯">电梯</a>）'),
    ('茶屋建筑棒（同上）', 'p:build_wand', None, 1200, [LIMIT('每天 1 根')], '<a href="building.html">建筑棒</a>'),
]
BUILD_OCEAN = [
    ('海带', 'v:kelp', 64, 64, [], ''), ('海草', 'v:seagrass', 64, 64, [], ''),
    ('干海带块', 'v:dried_kelp_block', 16, 184, [], ''), ('海泡菜', 'v:sea_pickle', 16, 64, [], ''),
    ('睡莲', 'v:lily_pad', 32, 64, [], ''),
    ('珊瑚块（5 色）', 'v:brain_coral_block', 16, 96, [], '要泡在水里，离水几秒就失活变灰'),
    ('珊瑚 / 珊瑚扇（5 色）', 'v:brain_coral', 16, 64, [], '同上'),
    ('失活珊瑚块', 'v:dead_brain_coral_block', 16, 48, [], ''),
    ('失活珊瑚 / 珊瑚扇', 'v:dead_brain_coral', 16, 32, [], ''),
    ('沙子', 'v:sand', 64, 48, [], ''), ('沙砾', 'v:gravel', 64, 48, [], ''),
    ('海绵', 'v:sponge', 4, 256, [LIMIT('每天 4 份')], ''),
]

# ---------------------------------------------------------------- 星渊行脚商人（CozyAbyss config abyss.merchant.items；驱暗香 / 回旋茶匙 RunManager INCENSE_PRICE / SPOON_PRICE）
MERCHANT = [
    ('磨刀石', 'v:flint', 60, '打怪伤害 +10%'), ('护身符纸', 'v:paper', 70, '受到怪招伤害 -10%'),
    ('轻身符', 'v:feather', 40, '翻滚少花 5 点体力'), ('疾风草鞋', 'w:images/mc/item/leather_boots.png', 40, '移动速度 +10%'),
    ('星辉护符', 'v:heart_of_the_sea', 80, '生命上限 +4（2 颗心）'), ('多一口茶', 'v:flower_pot', 50, '随身茶壶 +1 口'),
]

# ---------------------------------------------------------------- 公会商店（CozyLife config guilds.shop；图标 = 奖励物品的模型）
GUILD = [
    ('樱桃草莓种子', 'p:seed_crop_strawberry', 8, 60, 0, ''), ('宇治抹茶种子', 'p:seed_crop_matcha_tea', 8, 80, 0, ''),
    ('天山雪莲种子', 'p:seed_crop_snow_lotus', 4, 120, 2, ''), ('速长沃土肥', 'p:fert_speed', 4, 120, 0, ''),
    ('丰产农家肥', 'p:fert_yield', 4, 140, 0, ''), ('金星品质肥', 'p:fert_quality', 4, 180, 3, ''),
    ('优质牧草饲料', 'p:ranch_feed_hay', 8, 80, 0, ''), ('樱花营养精料', 'p:ranch_feed_sakura', 4, 200, 3, ''),
    ('樱花晶洞', 'p:geode_sakura', 3, 120, 0, ''), ('紫晶晶洞', 'p:geode_amethyst', 2, 260, 4, '每周 3 次'),
    ('星辉铱金晶洞', 'p:geode_iridium', None, 500, 6, '每周 1 次'), ('灵雨丰收卷轴', 'p:scroll_harvest', None, 200, 3, ''),
    ('晴空祈愿卷轴', 'p:scroll_sun', None, 220, 4, ''), ('星露精铁锭', 'p:star_iron_ingot', 4, 160, 2, ''),
    ('星辉紫晶核', 'p:amethyst_core', None, 400, 5, '每周 2 次'), ('樱花抹茶拿铁', 'p:matcha_latte', 3, 90, 0, ''),
    ('盐渍樱花瓣（春季香料）', 'p:spice_sakura_petal', 4, 100, 0, ''), ('附魔之瓶', 'v:experience_bottle', 16, 100, 0, ''),
    ('铜制洒水器', 'p:sprinkler_copper', None, 250, 3, ''), ('银质洒水器', 'p:sprinkler_silver', None, 600, 6, '每周 1 次'),
    ('公会旗帜（鼠纹暖帘家具）', 'w:images/models/furniture/noren.webp', None, 150, 4, ''), ('樱花许愿河灯', 'v:lantern', 2, 150, 5, ''),
    ('称号「公会砥柱」', 'p:ui_title', None, 3000, 5, '一辈子 1 次'), ('衣橱「花环」', 'p:wd_tab_hat', None, 4500, 7, '一辈子 1 次'),
    ('永久光环「金秋落叶」', 'v:gold_nugget', None, 8000, 8, '一辈子 1 次'),
]

# ---------------------------------------------------------------- 福气商店（WishingPoolManager.LuckReward + 按钮模型 370–375；风铃护身符 NewItems.CHIME_LUCK 40、每周 1；两副翅膀 12-12 下架）
POOL = [
    ('茶屋美食礼盒', 'p:pool_gift_box', 50, '', '樱花抹茶拿铁 ×1 + 焦糖蜂蜜松饼 ×1 + 附魔之瓶 ×8'),
    ('锦鲤祈福卷轴礼袋', 'p:scroll_sun', 80, '', '随机 1 张祈福卷轴（晴空 / 丰收 / 探矿 / 庇护）'),
    ('柚子精选家具礼盒', 'p:ui_shop_furniture', 80, '', '随机开出 1 件在售 3D 家具'),
    ('星辉铱金晶洞', 'p:geode_iridium', 120, '', ''),
    ('风铃护身符', 'p:chime_charm', 40, '每周 1 个', '星渊第一次死亡不掉星尘'),
    ('樱花气象仪', 'p:pool_sakura_meter', 300, '永久，买一次', '永久樱花飘落，<code class="cmd">/pool aura</code> 开关'),
    ('锦鲤大善人（称号）', 'p:ui_title', 600, '永久，买一次', '主城商店永久 9 折，兑换时全服播报'),
]

# ---------------------------------------------------------------- 合作印章小铺（LoopP3 Ware + config loop.stamp-shop）
STAMP = [('茶屋沃土', 'p:fert_rich', 4, 2, '管 8 茬的沃土'), ('果香团子饵', 'p:bait_berry', 16, 2, '副手钓鱼，尺寸 +6%'),
         ('牧场精饲料', 'p:ranch_feed_deluxe', 8, 2, '牧场动物好感 +8'), ('称号［印章收藏家］', 'p:ui_stamp_shop', None, 30, '一次性，换过就不再卖')]

# ---------------------------------------------------------------- 疯四小吃（CozyLife config town-prosperity 下的 kfc shop 段：bucket / drumstick / tart / ammo）
KFC = [('疯狂炸鸡桶', 'p:kfc_bucket', None, 500, 2, '急迫 3 分钟'), ('黄金鸡腿', 'p:kfc_drumstick', None, 100, 6, '速度 1 分钟'),
       ('葡式蛋挞', 'p:kfc_egg_tart', None, 150, 4, '伤害吸收 1 分钟'), ('鸡腿弹', 'p:kfc_drumstick_throw', 16, 80, 8, '')]


def replace_once(s, pat, new, what, flags=re.S):
    m = re.search(pat, s, flags)
    if not m:
        print('  跳过（没找到原表）：', what)
        return s, 0
    return s[:m.start()] + m.expand(new) + s[m.end():], 1


def main():
    n = 0
    # ---- economy.html
    p = 'economy.html'
    s = open(p, encoding='utf-8').read()
    s, k = replace_once(s, r'(<h3 id="茶屋神器">茶屋神器</h3>\s*)<div class="item-grid">.*?</div>\s*</div>\s*</div>\s*(?=<h3 id="礼盒与珍藏")',
                        r'\1' + block('杂货铺 · 茶屋神器', coin_rows(SHOP_TOOLS)).replace('\\', r'\\') + '\n', '杂货铺 茶屋神器'); n += k
    s, k = replace_once(s, r'(<h3 id="礼盒与珍藏">礼盒与珍藏</h3>\s*)<div class="table-wrap"><table>.*?</table></div>\s*<p>另有拿铁、冰美式、命名牌、建造礼盒、烟花。',
                        r'\1' + block('杂货铺 · 礼盒与珍藏', coin_rows(SHOP_SUPPLIES)).replace('\\', r'\\') + '\n<p>', '礼盒与珍藏'); n += k
    s, k = replace_once(s, r'(<h2 id="建材百货".*?)<div class="table-wrap"><table>\s*<tr><th>常问的</th>.*?</table></div>',
                        r'\1' + block('建材百货 · 常问的', coin_rows(BUILD_COMMON)).replace('\\', r'\\'), '建材百货 常问的'); n += k
    s, k = replace_once(s, r'(<h3 id="新上架建材">.*?)<div class="table-wrap"><table>\s*<tr><th>商品（在哪一页）</th>.*?</table></div>',
                        r'\1' + block('建材百货 · 12-12 新上架', coin_rows(BUILD_NEW)).replace('\\', r'\\'), '新上架建材'); n += k
    s, k = replace_once(s, r'(<h3 id="海洋建材">.*?)<div class="table-wrap"><table>\s*<tr><th>商品</th><th>一份</th>.*?</table></div>',
                        r'\1' + block('建材百货 · 海洋', coin_rows(BUILD_OCEAN)).replace('\\', r'\\'), '海洋建材'); n += k
    rows = []
    for name, ref, price in TITLES:
        rows.append(trade([cost('coin', price)] if price else [], slot(name, ref), name, f'{fmt(price)} 币' if price else '免费'))
    s, k = replace_once(s, r'(「获取更多称号」可以买：</p>\s*)<div class="table-wrap"><table>\s*<tr><th>称号</th><th>价格</th></tr>.*?</table></div>',
                        r'\1' + block('获取更多称号', rows).replace('\\', r'\\'), '称号'); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- abyss.html 行脚商人 + 战术道具 / 材料兑换
    p = 'abyss.html'
    s = open(p, encoding='utf-8').read()
    rows = [trade([cost('dust', pr)], slot(nm, ref, None, ef), nm, f'{pr} 星尘起（第 1 层价）', [LIMIT('这一趟 1 次')], ef) for nm, ref, pr, ef in MERCHANT]
    rows.append(trade([cost('dust', 150)], slot('驱暗香', 'p:abyss_incense'), '驱暗香', '150 星尘（不涨价）', [],
                      '右键点燃：60 秒内身边「隐匿」怪显形'))
    rows.append(trade([cost('dust', 400)], slot('回旋茶匙', 'p:tea_spoon_boomerang'), '回旋茶匙', '400 星尘（不涨价）', [REQ('一半的商人带')],
                      '丢出 6 格后飞回，打断小怪 / 精英的前摇（<a href="items.html#星渊装备">详情</a>）'))
    s, k = replace_once(s, r'<div class="table-wrap"><table>\s*<tr><th>货</th><th>价格（星尘，第 1 层）</th><th>效果</th></tr>.*?</table></div>',
                        block('行脚商人（价格是第 1 层的，每深一层 +10%）', rows), '行脚商人'); n += k
    dew = lambda c: slot('星渊凝露', 'p:abyss_dew', c, f'{c} 个')  # noqa: E731
    g = [trade([dew(2), cost('badge', 1)], slot('暖心星露茶包', 'p:abyss_warm_tea', 3), '暖心星露茶包 ×3', '星渊凝露 ×2 + 1 徽章', [],
               '回 40 体力 + 3 颗心，解定身减速（15 秒冷却）'),
         trade([dew(2), cost('badge', 1)], slot('镇魂小茶铃', 'p:abyss_echo_bell', 3), '镇魂小茶铃 ×3', '星渊凝露 ×2 + 1 徽章', [],
               '打散 8 格内回声、融 5 格霜面（20 秒冷却）'),
         trade([dew(3), cost('badge', 2)], slot('替身纸灯笼', 'p:abyss_decoy_lantern', 2), '替身纸灯笼 ×2', '星渊凝露 ×3 + 2 徽章', [],
               '4 秒嘲讽 8 格内小怪，炸开晕 1.5 秒（25 秒冷却）')]
    m_ = [trade([cost('badge', 1)], slot('星渊凝露', 'p:abyss_dew', 2), '星渊凝露 ×2', '1 徽章', [LIMIT('每周 10 次')]),
          trade([cost('badge', 4)], slot('潮镜夜明珠', 'p:abyss_mirror_pearl'), '潮镜夜明珠 ×1', '4 徽章', [LIMIT('每周 2 次'), REQ('首通第 25 层')]),
          trade([cost('badge', 2)], slot('残响星瓣', 'p:abyss_echo_petal', 3), '残响星瓣 ×3', '2 徽章', [LIMIT('每周 5 次'), REQ('首通第 30 层')])]
    s, k = replace_once(s, r'<div class="table-wrap"><table>\s*<tr><th>战术道具（星渊内右键）</th><th>兑换</th><th>效果</th></tr>.*?</table></div>',
                        block('军械 · 战术道具（星渊内右键）', g) + '\n' + block('军械 · 材料兑换', m_), '战术道具'); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- guilds.html
    p = 'guilds.html'
    s = open(p, encoding='utf-8').read()
    rows = []
    for nm, ref, cnt, pr, lv, lim in GUILD:
        tags = ([REQ(f'公会 Lv{lv}')] if lv else []) + ([LIMIT(lim)] if lim else [])
        rows.append(trade([cost('contrib', pr)], slot(nm, ref, cnt), nm + (f' ×{cnt}' if cnt else ''), f'{fmt(pr)} 贡献', tags))
    s, k = replace_once(s, r'<div class="table-wrap"><table>\s*<tr><th>商品</th><th>贡献</th><th>条件 / 限购</th></tr>.*?</table></div>',
                        block('公会商店（花个人贡献度）', rows), '公会商店'); n += k
    s = s.replace('用贡献度买，<strong>退会贡献清零</strong>。「Lv」是公会等级要求。', '用贡献度买，<strong>退会贡献清零</strong>。红色标签是公会等级要求。')
    open(p, 'w', encoding='utf-8').write(s)

    # ---- social.html 福气商店
    p = 'social.html'
    s = open(p, encoding='utf-8').read()
    rows = [trade([cost('luck', pr)], slot(nm, ref, None, nt), nm, f'{pr} 福气', [LIMIT(lim)] if lim else [], nt) for nm, ref, pr, lim, nt in POOL]
    s, k = replace_once(s, r'(<h3 id="福气商店-/pool-shop">.*?</p>\s*)<div class="item-grid">.*?</div>\s*</div>\s*</div>\s*<p>另有「柚子精选家具礼盒」.*?</p>',
                        r'\1' + block('福气商店（花福气值）', rows).replace('\\', r'\\')
                        + '\n<p>以前的两副翅膀（樱瓣羽翼 / 墨骨龙翼）已经下架，这里不再能换；已经有的照穿（见<a href="items.html#背饰">衣橱</a>）。</p>', '福气商店'); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- cozylife.html 合作印章小铺（原来是一句话）
    p = 'cozylife.html'
    s = open(p, encoding='utf-8').read()
    rows = [trade([cost('stamp', pr)], slot(nm, ref, cnt, nt), nm + (f' ×{cnt}' if cnt else ''), f'{pr} 枚印章', [], nt) for nm, ref, cnt, pr, nt in STAMP]
    s, k = replace_once(s, r'<p><code class="cmd">/chayou shop</code>，花合作印章，不花币：沃土 ×4 / 果香团子饵 ×16 / 牧场精饲料 ×8 各 2 枚；称号［印章收藏家］30 枚。</p>',
                        '<p><code class="cmd">/chayou shop</code>，花合作印章，不花币。</p>\n' + block('合作印章小铺', rows), '印章小铺'); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- seasons.html 疯四小吃（表格里的一行文字 → 下面补一张交易表）
    p = 'seasons.html'
    s = open(p, encoding='utf-8').read()
    if 'class="t-head">疯四小吃' not in s:
        rows = [trade([cost('coin', pr)], slot(nm, ref, cnt, ef), nm + (f' ×{cnt}' if cnt else ''), f'{pr} 币', [LIMIT(f'每天 {lim} 份')], ef) for nm, ref, cnt, pr, lim, ef in KFC]
        m = re.search(r'<tr><td>疯四小吃</td>.*?</table></div>', s, re.S)
        if m:
            s = s[:m.end()] + '\n' + block('疯四小吃（只在星期四卖）', rows) + s[m.end():]
            n += 1
        open(p, 'w', encoding='utf-8').write(s)
    print('转换', n, '处')


if __name__ == '__main__':
    main()
