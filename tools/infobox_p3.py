#!/usr/bin/env python3
"""polish-2 第 3 步（2026-12-13 晚）：MC 百科式信息框（.infobox，和配方图鉴同一套写法）。

加在：农耕（12 种特色作物 + 3 种洒水器）、家常菜（4 种做菜料）、钓鱼（11 个钓区各一个 + 昆虫）、
专精工具（6 件传奇工具）、家具（4 件玩法家具）、星渊两章（12 位首领）、扭蛋机。

所有数值照 SHUMC 仓库 13402e0e（= 线上 rel1129 的构建源码）抄，出处写在每组数据上面。
一次性转换：转完的页面就是源文件，以后改数直接改页面。再跑一遍不会重复（找不到原来的表就跳过）。

  python3 tools/infobox_p3.py
"""
import html as H
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def esc(s):
    return H.escape(s, quote=True)


def slot_big(name, img, lore='', iid=''):
    assert os.path.exists(img), img
    a = f' data-tip="{esc(name)}"'
    if lore:
        a += f' data-lore="{esc(lore)}"'
    if iid:
        a += f' data-id="{iid}"'
    return f'<span class="slot big" tabindex="0"{a}><img src="{img}" alt="{esc(name)}" loading="lazy"></span>'


def model(name, img):
    assert os.path.exists(img), img
    return f'<a href="{img}"><img class="ib-model" src="{img}" alt="{esc(name)} 模型渲染" loading="lazy"></a>'


def px(img):
    assert os.path.exists(img), img
    return f'<img class="px" src="{img}" alt="" loading="lazy">'


def ib(title, img, rows, cls=''):
    dl = ''
    for r in rows:
        k, v = r[0], r[1]
        if not v:
            continue
        c = ' class="m-hide"' if k in ('物品 ID', '家具 ID', '方块') else ''   # 手机上不显示 ID 行，卡片短一点
        dl += f'<dt{c}>{k}</dt><dd{c}>{v}</dd>'
    c = 'infobox' + (' ' + cls if cls else '')
    return (f'<aside class="{c}" aria-label="{esc(re.sub("<[^>]+>", "", title))} 信息框"><div class="ib-title">{title}</div>'
            f'<div class="ib-img">{img}</div><dl>{dl}</dl></aside>')


def grid(boxes, cls=''):
    return f'<div class="ib-grid{(" " + cls) if cls else ""}">\n' + '\n'.join(boxes) + '\n</div>'


def code(s):
    return '<code>' + s.replace(':', ':<wbr>').replace('_', '_<wbr>') + '</code>'


SEASON = {'SPRING': ('spring', '春'), 'SUMMER': ('summer', '夏'), 'AUTUMN': ('autumn', '秋'), 'WINTER': ('winter', '冬')}
GROW = {'BEETROOTS': '同原版甜菜根（4 段）', 'WHEAT': '同原版小麦（8 段）', 'POTATOES': '同原版马铃薯（8 段）', 'CARROTS': '同原版胡萝卜（8 段）'}


def season_tag(se):
    c, t = SEASON[se]
    return f'<span class="tag {c}">{t}</span>'


# ---------------------------------------------------------------- 作物（CozyLife FarmManager.CropType：id, 名, itemMat, cropBlock, season, basePrice, seedPrice, regrow, extraDrop, desc）
# 收获数 = 1 + extraDrop（dropHarvestResult），珍品价 = calculateCropSellPrice(c, 4) = 基准 ×2；种子 seedPrice 币 / 颗，左键买 4 右键买 16
CROPS = [
    ('strawberry', '樱桃草莓', 'sweet_berries', 'BEETROOTS', 'SPRING', 10, 22, True, 1, '多茬连采，果香浓郁酸甜多汁'),
    ('matcha_tea', '宇治抹茶嫩芽', 'azalea_leaves', 'WHEAT', 'SPRING', 14, 26, True, 0, '鼠鼠茶屋招牌手摘春茶，可反复采摘'),
    ('parsnip', '奶油防风草', 'carrot', 'CARROTS', 'SPRING', 12, 14, False, 0, '星露谷经典春日早熟作物'),
    ('blueberry', '星露蓝莓', 'sweet_berries', 'POTATOES', 'SUMMER', 8, 22, True, 1, '一株多果的爆产蓝莓，可连续采摘'),
    ('sun_melon', '阳光蜜瓜', 'melon_slice', 'WHEAT', 'SUMMER', 22, 26, False, 0, '盛夏阳光孕育的高价黄金蜜瓜'),
    ('chili', '炽焰朝天椒', 'red_dye', 'BEETROOTS', 'SUMMER', 11, 22, True, 1, '热辣提神的夏日香辛作物，可连续采摘'),
    ('chestnut_pumpkin', '板栗金南瓜', 'pumpkin', 'WHEAT', 'AUTUMN', 24, 28, False, 0, '粉糯香甜的秋日巨型金南瓜'),
    ('sweet_cranberry', '红宝石蔓越莓', 'sweet_berries', 'BEETROOTS', 'AUTUMN', 8, 22, True, 1, '饱满红润的多产浆果，可连续采摘'),
    ('honey_grape', '紫晶蜜葡萄', 'glow_berries', 'POTATOES', 'AUTUMN', 13, 26, True, 1, '晶莹剔透的秋酿佳果，可连续采摘'),
    ('frost_berry', '冰晶冬莓', 'glow_berries', 'BEETROOTS', 'WINTER', 12, 24, True, 1, '霜雪中依然清脆甘甜的寒冬浆果'),
    ('snow_lotus', '天山雪莲', 'white_tulip', 'WHEAT', 'WINTER', 30, 34, False, 0, '傲雪盛开的珍稀冰晶雪莲'),
    ('winter_truffle', '黑金冬松露', 'brown_mushroom', 'POTATOES', 'WINTER', 35, 40, False, 0, '农田深处孕育的顶级奢华珍馐'),
]
HOME_CROPS = [  # 家常作物：物品底材全是纸（放不下、种不下），不算图鉴发币里程碑
    ('onion', '茶屋洋葱', 'paper', 'CARROTS', 'SPRING', 5, 18, False, 1, '炒饭浓汤都离不了的香葱头',
     '最常用：炒饭、浓汤、汉堡、烤全鸡……'),
    ('tomato', '藤架番茄', 'paper', 'WHEAT', 'SUMMER', 4, 20, True, 1, '要拿麻绳搭架才长得高，可连续采摘',
     '<strong>要搭架</strong>：没架子只长到一半就停，拿<a href="recipes.html#麻绳">麻绳</a>右键苗搭架'),
    ('rice', '水田稻谷', 'paper', 'WHEAT', 'AUTUMN', 4, 18, False, 1, '耕地旁边要有水（水田）才长，收割顺带稻草',
     '<strong>要水田</strong>：耕地东南西北至少挨着一格水才长；收割必掉 1 根稻草'),
    ('cabbage', '暖冬卷心菜', 'paper', 'POTATOES', 'WINTER', 6, 22, False, 0, '层层包裹的清甜菜心，切成菜叶入菜',
     '切成卷心菜叶，汤、三明治、沙拉、饺子都要'),
]


def crop_box(c, note=None):
    cid, name, mat, blk, se, base, seed, regrow, extra, desc = c[:10]
    img = f'images/items/crop_{cid}.png'
    simg = f'images/items/seed_crop_{cid}.png'
    lore = f'{SEASON[se][1]}季作物 · {desc}\n基准 {base} ~ {base * 2} 币 × 当天行情'
    qty = 1 + extra
    rows = [
        ('季节', season_tag(se) + '（不当季进<a href="farming.html#温室">温室</a>）'),
        ('种子', px(simg) + f' {seed} 币 / 颗'),
        ('卖价', f'{base} ~ {base * 2} 币（普通 ~ 珍品）'),
        ('每茬', f'{qty} 个 · ' + ('多茬，收完留苗再长' if regrow else '单茬，收一次就没了')),
        ('长法', GROW[blk]),
    ]
    if note:
        rows.append(('要注意', note))
    rows.append(('物品 ID', code(f'minecraft:{mat}') + '<br>模型 ' + code(f'shumc:crop_{cid}')))
    return ib(name, slot_big(name, img, lore, f'shumc:crop_{cid}'), rows)


# ---------------------------------------------------------------- 洒水器（FarmManager.SprinklerType：方块, 半径, 间隔, 催熟, 品质, 价格；每人最多 24 个；图鉴 8 / 12 / 17 种送）
SPRINKLERS = [
    ('copper', '铜制洒水器', 'waxed_copper_bulb', 3, 30, 4, 0, 320, '农耕图鉴 8 种'),
    ('silver', '银质洒水器', 'lodestone', 5, 25, 7, 0, 780, '农耕图鉴 12 种'),
    ('iridium', '铱金洒水器', 'amethyst_block', 7, 20, 10, 3, 1680, '农耕图鉴 17 种'),
]


def sprinkler_box(s):
    sid, name, blk, r, sec, pct, q, price, free = s
    lore = f'自动保持周围 {r}×{r} 耕地满湿润，每 {sec} 秒 {pct}% 概率催熟' + ('，品质更高' if q else '')
    rows = [
        ('范围', f'周围 {r}×{r} 耕地一直湿润'),
        ('催熟', f'每 {sec} 秒，每格 {pct}% 长一阶（施了速长肥的格再 +5%）' + ('；范围里的作物品质更高' if q else '')),
        ('价格', f'{price:,} 币（<code class="cmd">/farm</code> 肥料与洒水器页）'),
        ('免费拿', free + '奖励'),
        ('上限', '每人最多摆 24 个（三种合计）'),
        ('方块', code(f'minecraft:{blk}')),
    ]
    return ib(name, slot_big(name, f'images/items/sprinkler_{sid}.png', lore, f'shumc:sprinkler_{sid}'), rows)


# ---------------------------------------------------------------- 钓区（CozyFish FishingZone + rollFishType 加权分支 + catchTips + shared FishingRods.Rod）
SAKURA, GLOW, SWEET, MEAT = '樱花诱饵', '荧光诱饵', '蜜糖诱饵', '鱼肉诱饵'
ZONES = {  # h3 id → (招牌鱼 id, 招牌说明, 更好钓, 诱饵, 鱼竿)
    '全水域通用': ('rubber_duck', '漂流小黄鸭', '8 种奇物（不是鱼）：小黄鸭、旧雨靴、许愿瓶……',
              '红鲑秋天 ×2；河豚、霓虹鱼夏天 ×2；草鲤、鲈鱼春秋 ×1.4。在别的专属钓区里，这 6 种鱼减半',
              f'{SWEET}：小黄鸭 / 许愿瓶 / 抹茶杯 ×1.5；{SAKURA}：鼠鼠玩偶 ×2；{GLOW}：珍珠贝 ×2（夜里或海边也 ×2）', '寻宝磁石竿（奇物）'),
    '樱花林-/-茶屋主城': ('gold_koi', '黄金锦鲤王', '传说：黄金锦鲤王、烈焰龙鲤',
                   '锦鲤、水晶虾、青鳉、花鳅春天 ×2；锦鲤王秋天、雨天或夜里更多；龙鲤春夏更多',
                   f'{SAKURA}：6 种全部 ×2', '樱花锦鲤竿'),
    '河流-/-森林溪流': ('sturgeon', '皇家中华鲟', '传说：皇家中华鲟（雨天更多）',
                  '大闸蟹秋天 ×3；溪鳟、鳜鱼春天 ×1.8；鲫鱼、香鱼、溪哥春秋 ×1.4',
                  f'{MEAT}：大闸蟹、中华鲟 ×2，溪鳟、鳜鱼 ×1.5', '溪流竹竿'),
    '沼泽-/-红树林': ('alligator_gar', '鳄雀鳝', '稀有：鳄雀鳝（95–235 cm）',
                '下雨天：大鲶鱼、黑鱼、鳄雀鳝 ×2，弹涂鱼、泥鳅、躄鱼 ×1.6',
                f'{MEAT}：三种大鱼 ×2；{SWEET}：三种小鱼 ×1.5', '溪流竹竿'),
    '丛林-/-竹林': ('arapaima', '巨骨舌鱼', '传说：巨骨舌鱼',
               '食人鱼、巨骨舌鱼夏天或雨天 ×1.6；龙鱼、灯鱼、神仙鱼、斗鱼夏天 ×1.5',
               f'{MEAT}：食人鱼、巨骨舌鱼 ×2；{SWEET}：另外 4 种 ×2', '溪流竹竿'),
    '温暖海洋-/-珊瑚礁-/-海滩': ('sea_turtle', '青苔小海龟', '稀有：青苔小海龟、珊瑚蓑鲉',
                        '观赏鱼和海龟夏天 ×2；蜜桃水母雨天 ×3（晴天减半）',
                        f'{SWEET}：观赏鱼和海龟 ×1.8，水母 ×2', '远洋海钓竿'),
    '海洋-/-深海-/-冷水海': ('oarfish', '皇带鱼', '传说：皇带鱼（140–320 cm，全图鉴最长）',
                     '月光灯笼鱼、星斑海鳗、皇带鱼夜里 ×2（白天少）',
                     f'{GLOW}：三种夜鱼 ×2；{MEAT}：魔鬼鱼、金枪鱼、剑鱼、翻车鱼 ×2', '远洋海钓竿'),
    '雪原-/-冻海-/-针叶林': ('glacier_narwhal', '冰晶独角鱼', '传说：冰晶独角鱼',
                     '6 种全部冬天 ×2', f'{MEAT}：6 种全部 ×1.6', '霜雪冰钓竿'),
    '沙漠绿洲-/-恶地-/-热带草原': ('sun_pharaoh_fish', '太阳神法老鱼', '传说：太阳神法老鱼',
                         '法老鱼、蜃楼幻彩鱼晴天白天 ×1.8；另外 4 种夏天 ×1.5',
                         f'{SWEET}：法老鱼、幻彩鱼 ×2；{MEAT}：另外 4 种 ×1.6', '沙海金竿'),
    '地下溶洞-/-繁茂洞穴-/-深暗之域': ('fossil', '远古活化石鱼', '传说：远古活化石鱼、幽匿深暗灯鱼',
                            '不挑季节和天气', f'{GLOW}：6 种全部 ×2', '萤火夜钓竿'),
    '高山云海天池': ('celestial_crane_fish', '仙鹤羽鱼', '传说：仙鹤羽鱼',
               '不挑季节和天气', f'{SAKURA}：云海雪鲤、仙鹤羽鱼 ×2；{MEAT}：凌霄虹鳟、高山冰鲵 ×1.6', '霜雪冰钓竿'),
}
FISH_HINT = {  # 鱼的游戏内说明（FishType.hint 去掉 emoji 和区域前缀）
    'rubber_duck': '不知谁洗澡时飘进河里的治愈小黄鸭', 'gold_koi': '稀有祥瑞锦鲤 · 象征茶屋好运',
    'sturgeon': '大河深潭罕见的远古巨型鱼王', 'alligator_gar': '红树林深水区的长吻巨型掠食鱼',
    'arapaima': '丛林深河传说级活化石巨鱼', 'sea_turtle': '盛夏浅滩偶遇的温顺小海龟',
    'oarfish': '深海极罕见的红冠银带传说巨鱼', 'glacier_narwhal': '冰原冻海传说级头顶冰角的奇幻鱼',
    'sun_pharaoh_fish': '罕见的金蓝条纹沙漠圣鱼', 'fossil': '传说级古鱼 · 荧光诱饵加成',
    'celestial_crane_fish': '展鳍宛如白鹤振翅的云海传说鱼',
}


def zone_box(hid, where):
    fid, fname, star, better, bait, rod = ZONES[hid]
    title = re.sub(r'-/-', ' / ', hid)
    rows = [('在哪', where), ('招牌', star), ('加成', better), ('诱饵', bait), ('鱼竿', f'<a href="tools.html#rods">{rod}</a>')]
    return ib(title, slot_big(fname, f'images/items/fish_{fid}.png', FISH_HINT[fid], f'shumc:fish_{fid}'), rows, 'float dup')


# ---------------------------------------------------------------- 昆虫（CozyLife BugCatchManager.BugSpecies + CozyFish detectOffhandBugBait / rollFishType / 尺寸加成）
BUG_BOX = ib('昆虫', slot_big('虹彩吉丁虫', 'images/items/bug_jewel_beetle.png', '全图鉴最稀有的七彩宝石甲虫！', 'shumc:bug_jewel_beetle'), [
    ('图鉴', '24 种，看地形和白天黑夜；体长 8–168 mm'),
    ('卖价', '基准 5（菜粉蝶）~ 48 币（虹彩吉丁虫）'),
    ('当鱼饵', '副手放活虫（没拿普通诱饵时）：鱼大 4–16%，看虫的星级；珍品虫要 Shift 起竿才会用掉'),
    ('对口区', '虫是哪片地形的就对哪片钓区：那里的鱼 ×2.2（溶洞 / 高山 ×2.5）'),
    ('稀有饵', '茶香小绿蝉、夏夜萤火虫、月光长尾蛾：稀有鱼和奇物 ×1.8；虹彩吉丁虫 ×2.4'),
], 'float')


# ---------------------------------------------------------------- 传奇工具（CozyLife SpecialtyToolManager.Tool / legendaryGoal、RECLAIM_PRICE 3000；传奇钓竿 = shared FishingRods.createLegendary + LEGEND_*）
LEGEND = [
    ('legendary_rod', '传奇钓竿', '钓鱼', '鱼类图鉴集齐 32 种', '海之眷顾 III、饵钓 III、耐久 III、经验修补；稀有鱼 ×1.3、鱼大 3%、上钩快 15%；选中的方向对口 ×1.5',
     '主手', 'minecraft:fishing_rod'),
    ('net_galaxy', '星河捕梦网', '捕虫', '昆虫图鉴 24 种全齐', '铱金网底子、冷却 2.2 秒；稀有虫更爱出现，所有虫星级更高', '主手', 'minecraft:blaze_rod'),
    ('hoe_seasons', '四季神锄', '农耕', '农耕图鉴 17 种全解锁', '所有作物品质更高；当季特色作物自动专精；10% 丰收涟漪，连收周围 8 格', '主手右键收割', 'minecraft:netherite_hoe'),
    ('ranch_goldbell', '牧场主金铃', '牧场', '牧场执照 3 级 + 累计喂食 200 次', '所有动物产出星级更高，抚摸好感 +20%', '副手', 'minecraft:paper'),
    ('craft_kettle', '大师茶釜', '工坊', '工坊累计收获 50 份金星以上成品', '所有配方（含隐藏秘方）开工时 8% 升一星', '主手或副手', 'minecraft:paper'),
    ('lamp_starhead', '星辉矿工头灯', '挖矿', '挖矿累计发现 60 个晶洞', '副手拿着自带夜视；晶洞掉率 +3%', '副手，主手拿镐', 'minecraft:paper'),
]


def legend_box(t):
    tid, name, line, goal, eff, hand, mat = t
    rows = [('专精', line), ('怎么拿', goal + '，自动发（全服播报）'), ('效果', eff), ('拿在哪', hand),
            ('换方向', '主手拿着 Shift + 左键空气'), ('物品 ID', code(mat) + '<br>模型 ' + code('shumc:' + tid))]
    return ib(name, slot_big(name, f'images/items/{tid}.png', eff, 'shumc:' + tid), rows)


# ---------------------------------------------------------------- 玩法家具（CozyLife FurnitureManager.FurnitureType；守夜小茶炉 = CozyAbyss AbyssExtras 兑换所 4 徽章）
FURN = [
    ('brew_station', '茶屋酿造台', [
        ('价格', '680 币（家具馆 工作台页）；第一块 <code class="cmd">/brew tai</code> 免费'),
        ('右键', '打开<a href="crafts.html#茶屋灶台">茶屋灶台</a>，做菜快 15%'),
        ('灶位', '每块台子自带 3 个灶位，各做各的'),
        ('上限', '每人 4 块 · 每块领地 8 块'),
        ('收回', '只能左键（工坊家具）')]),
    ('kitchen_counter', '料理台', [
        ('价格', '360 币（家具馆 厨房页）'),
        ('右键', '拿能切的食材 = 放上砧板；拿菜刀 = 切（见<a href="homestyle.html#砧板">砧板</a>）'),
        ('空手', '板上没东西时打开茶屋食谱'),
        ('砧板', '每人同时最多占 4 块')]),
    ('shipping_bin', '茶屋出货箱', [
        ('价格', '420 币；农艺师 Lv5 突破送一个'),
        ('右键', '45 格箱子 + 一键出货（同 <code class="cmd">/sell</code> 规则）'),
        ('箱上', '显示预计卖价和今天还剩多少出货额度')]),
    ('abyss_hearth', '守夜小茶炉', [
        ('怎么拿', '不卖：<a href="abyss.html#星辉兑换所">星辉兑换所</a> 4 枚徽章换一座'),
        ('亮度', '真光源，亮度 12'),
        ('右键', '喝守夜热茶回血，播报你的星渊最深纪录')]),
]


def furn_box(f):
    fid, name, rows = f
    return ib(name, model(name, f'images/models/furniture/{fid}.webp'), rows + [('家具 ID', code(fid))])


# ---------------------------------------------------------------- 星渊首领（CozyAbyss resources/config.yml：health × floors.scaling.health（0.12.3 降难度后）= 单人血量；phase*-at；params）
def hp(base, mult):
    v = base * mult
    return f'约 {round(v / 10) * 10:,}' if v >= 1000 else f'约 {round(v / 10) * 10:,}'


BOSS1 = [  # id, 名, 层, 区域, health, 第 N 层曲线值, 阶段, 要点
    ('luoying', '初代茶樱·落英', 5, '初代茶庭', 300, 1.4, '血 60% 进二阶段', '树灵站着不动；二阶段召樱花浪人（单人每次 1 只），5 分钟后花瓣雨铺满全场'),
    ('zixiao', '晶窟织主·紫绡', 10, '雾沼晶窟', 250, 2.45, '', '吐丝打中定身 1.5 秒；每 50 秒孵 3 只小蛛；每 16 秒里后 8 秒腹部晶心发光，绕到身后打伤害 ×2'),
    ('zhuye', '千灯祭主·烛夜', 15, '千灯夜市', 260, 3.45, '血 50% 进二阶段', '先打灭场上 4 盏大灯，它才会受伤并跪地'),
    ('baizong', '霜原狼王·白鬃', 20, '白鬃霜原', 320, 4.8, '血 55% / 20% 换阶段', '后退刨雪 = 要冲锋：站柱子前最后一刻侧滚，它撞柱晕 3.5 秒'),
    ('wuyue', '镜影剑鬼·无月', 25, '潮镜回廊', 300, 6.162, '血 50% 进二阶段', '会从背后出招；二阶段两面镜子里走出镜影重放它的招，完美弹反无月碎一个镜影'),
    ('wuming', '星渊之主·无名茶客', 30, '星渊茶席', 420, 7.225, '血 70% / 35% 换阶段', '轮流用前五位首领的招 → 打碎星渊茶壶 → 弹反决战（三阶段每次完美弹反削 3% 血）；首通得称号「星渊茶客」'),
]
BOSS2 = {  # h3 id → id, 名, 层, 区域, health, 曲线值, 拖尾, 季材
    '苗苗': ('miaomiao', '春耕神·苗苗', 35, '花信渡口（春）', 400, 8.008, '春芽', '春信花露'),
    '鲤老': ('lilao', '川主·鲤老', 40, '萤川夜钓（夏）', 430, 8.536, '锦鲤涟漪', '萤川星鳞'),
    '七月': ('qiyue', '蝉鸣女王·七月', 45, '夏虫草原（夏）', 460, 9.064, '夏萤', '蝉翼珀'),
    '大角': ('dajiao', '丰年牛王·大角', 50, '秋牧山坡（秋）', 500, 9.592, '金穗', '丰年穗'),
    '焰姑': ('yangu', '冬炉老灶·焰姑', 55, '霜夜茶坊（冬）', 540, 10.12, '炉火', '暖炉炭芯'),
    '岁衡': ('suiheng', '一年·岁衡', 60, '年轮矿脉（第二章终局）', 600, 10.648, '年轮光环', '年轮晶髓'),
}
PARTY = '组队 2 / 3 / 4 人 ×1.6 / 2.1 / 2.6'


def boss1_box(b):
    bid, name, fl, zone, h, m, ph, tip = b
    rows = [('位置', f'第 {fl} 层首领'), ('区域', zone), ('血量', f'{hp(h, m)}（单人；<a href="abyss.html#组队（2–4-人）">组队</a>更厚）'), ('阶段', ph), ('要点', tip)]
    return ib(name, model(name, f'images/models/monsters/boss_{bid}.webp'), rows)


def boss2_box(b):
    bid, name, fl, zone, h, m, trail, mat = b
    rows = [('位置', f'第 {fl} 层首领'), ('区域', zone), ('场地', '首领房 35×35'), ('血量', f'{hp(h, m)}（单人；<a href="abyss.html#组队（2–4-人）">组队</a>更厚）'),
            ('阶段', '三阶段：血 55% / 20% 换'), ('季材', f'{mat} 3–5 个'), ('拖尾', f'「{trail}」每次 2%，打 40 次必出')]
    return ib(name, model(name, f'images/models/monsters/boss_{bid}.webp'), rows, 'float dup')


# ---------------------------------------------------------------- 扭蛋机（CozyLife config.yml gacha.* + GachaMachine）
GACHA_BOX = ib('茶屋扭蛋机', model('茶屋扭蛋机', 'images/models/furniture/gacha_machine.webp'), [
    ('占地', '2×2，高 3 格'),
    ('在哪', '站长摆在公共地点（第一台在主城）'),
    ('用', px('images/items/gacha_key.png') + ' 茶签：右键 1 抽，Shift + 右键十连'),
    ('概率', '传说 1.5% · 史诗 8.5% · 稀有 30% · 普通 60%'),
    ('保底', '10 抽必出史诗以上，70 抽必出传说'),
    ('奖池', '44 件：16 帽饰 · 10 背饰 · 18 玩偶'),
    ('指令', '<code class="cmd">/niudan</code>'),
], 'float')


# ================================================================ 套到页面上
def sub1(s, pat, rep, label, flags=re.S):
    m = re.search(pat, s, flags)
    if not m:
        print('  跳过（找不到 / 已经转过）：', label)
        return s, 0
    return s[:m.start()] + (rep(m) if callable(rep) else rep) + s[m.end():], 1


def main():
    n = 0
    # ---- farming.html
    p = 'farming.html'
    s = open(p, encoding='utf-8').read()
    s, k = sub1(s, r'(<h3 id="特色作物">.*?</p>\s*)<div class="table-wrap stack-wrap"><table class="stack">.*?</tbody></table></div>',
                lambda m: m.group(1) + grid([crop_box(c) for c in CROPS]), '12 种特色作物'); n += k
    s, k = sub1(s, r'(<h3 id="洒水器（每人最多-24-个）">[^<]*</h3>\s*)<div class="item-grid">.*?</div></div></div>\s*</div>',
                lambda m: m.group(1) + grid([sprinkler_box(x) for x in SPRINKLERS]), '洒水器'); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- homestyle.html
    p = 'homestyle.html'
    s = open(p, encoding='utf-8').read()
    s, k = sub1(s, r'(<h2 id="四种做菜料">.*?</p>\s*)<div class="table-wrap stack-wrap"><table class="stack">.*?</tbody></table></div>',
                lambda m: m.group(1) + grid([crop_box(c[:10], c[10]) for c in HOME_CROPS], 'g4'), '4 种做菜料'); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- fishing.html：每个钓区的「在哪」一句换成信息框
    p = 'fishing.html'
    s = open(p, encoding='utf-8').read()
    for hid in ZONES:
        s, k = sub1(s, r'(<h3 id="' + re.escape(hid) + r'">[^<]*</h3>\s*)<p>在哪：([^<]*?) · ([^<]*)</p>',
                    lambda m, hid=hid: m.group(1) + zone_box(hid, m.group(2) + '<br>' + m.group(3)), '钓区 ' + hid); n += k
    s, k = sub1(s, r'(<h2 id="捕虫">[^<]*</h2>\s*)', lambda m: m.group(1) + BUG_BOX + '\n', '昆虫') if 'aria-label="昆虫 信息框"' not in s else (s, 0); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- tools.html：传奇工具表 → 6 个信息框
    p = 'tools.html'
    s = open(p, encoding='utf-8').read()
    s, k = sub1(s, r'(<h2 id="传奇工具">[^<]*</h2>\s*<p>[^<]*</p>\s*)<div class="table-wrap"><table>.*?</table></div>',
                lambda m: m.group(1) + grid([legend_box(t) for t in LEGEND]), '传奇工具'); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- furniture.html：玩法家具的模型格 → 4 个信息框 + 3 张牌桌模型
    p = 'furniture.html'
    s = open(p, encoding='utf-8').read()

    def furn_rep(m):
        keep = re.findall(r'<figure class="model"><img src="images/models/furniture/(?:ddz_table|uno_table|werewolf_table)\.webp".*?</figure>', m.group(0))
        return grid([furn_box(f) for f in FURN]) + '\n<div class="model-grid">' + ''.join(keep) + '</div>'
    s, k = sub1(s, r'<div class="model-grid">\s*<figure class="model"><img src="images/models/furniture/brew_station\.webp".*?</div>', furn_rep, '玩法家具'); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- abyss.html：第一章 6 位首领模型格 → 信息框
    p = 'abyss.html'
    s = open(p, encoding='utf-8').read()
    s, k = sub1(s, r'<div class="model-grid"><figure class="model boss"><img src="images/models/monsters/boss_luoying\.webp".*?</figure></div>',
                grid([boss1_box(b) for b in BOSS1]), '第一章首领'); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- abyss2.html：第二章每位首领的单张模型图 → 浮动信息框
    p = 'abyss2.html'
    s = open(p, encoding='utf-8').read()
    for hid, b in BOSS2.items():
        s, k = sub1(s, r'(<h3 id="' + re.escape(hid) + r'">[^<]*</h3>\s*)<div class="model-grid big"><figure class="model boss">.*?</figure></div>',
                    lambda m, b=b: m.group(1) + boss2_box(b), '首领 ' + hid); n += k
    open(p, 'w', encoding='utf-8').write(s)

    # ---- gacha.html：顶上的模型图 → 浮动信息框
    p = 'gacha.html'
    s = open(p, encoding='utf-8').read()
    s, k = sub1(s, r'<figure class="menu-shot"><a href="images/models/furniture/gacha_machine\.webp">.*?</figure>\s*', '', '扭蛋机'); n += k
    if k:  # 信息框放在第一段前面，电脑上才浮到右边
        s = s.replace('<section class="sec sec-top">\n<p> <strong>茶屋扭蛋机</strong>',
                      '<section class="sec sec-top">\n' + GACHA_BOX + '\n<p><strong>茶屋扭蛋机</strong>', 1)
    open(p, 'w', encoding='utf-8').write(s)
    print('转换', n, '处')


if __name__ == '__main__':
    main()
