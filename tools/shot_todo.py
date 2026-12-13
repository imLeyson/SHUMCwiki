#!/usr/bin/env python3
"""实机截图清单（站长 2026-12-13 19:42：「有实机演示的截图就最好」；20:40：「我就不拍了」）。

站长不拍实机截图了，所以 2026-12-13 polish-2 把 18 个「实机截图待补」占位全部撤掉：
5 处换成我们自己素材做的图（标明「模型渲染」「菜单示意」，见 RENDERED），其余 13 处直接去掉。
默认运行只重写 docs/screenshot-shotlist.md，**不再往页面里插占位**。

以后谁拍到了真截图：放到 images/shots/<文件名>，运行
  python3 tools/shot_todo.py --fill
会在对应小标题下插入 <figure class="menu-shot wide"> 实机截图（已有渲染图的地方插在渲染图前面；已插过的不重复插）。
"""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (页面, 放在哪个 h2/h3 后面（id）, 文件名, 拍什么, 角度 / 设置)
SHOTS = [
    ('index.html', '前-10-分钟', 'spawn_teahouse.png', '出生点茶屋镇全景：茶屋、樱花树、商业街入口', '白天晴天，出生点往茶屋方向退后约 15 格，稍俯视；F1 隐藏界面'),
    ('town.html', '茶屋镇', 'town_overview.png', '茶屋镇主街：NPC、商业街专柜、传送点', '白天，站在主街中间平视，能看到 2–3 个 NPC 头顶名字；F1'),
    ('town.html', '主城-NPC', 'town_npc.png', '对着一个主城 NPC 右键后打开的菜单（真实界面）', '不按 F1，保留菜单；GUI 缩放 2–3'),
    ('farming.html', '温室', 'farm_greenhouse.png', '温室里种满特色作物、带洒水器', '傍晚暖光，温室门口往里看；F1'),
    ('homestyle.html', '四种做菜料', 'home_tomato_trellis.png', '番茄搭架（麻绳右键番茄苗）和水田稻谷长成', '白天，蹲下近景能看清架子和稻穗；F1'),
    ('homestyle.html', '砧板', 'home_cutting_board.png', '料理台砧板上放着食材、手拿菜刀准备切', '第一人称，对准料理台；保留手持物品，F1 关掉准星以外的 HUD 可选'),
    ('fishing.html', '怎么钓', 'fish_bite.png', '钓区里抛竿、浮漂下沉上钩的瞬间', '第一人称，黄昏水面；保留 HUD 能看到动作栏提示'),
    ('crafts.html', '灶台怎么用', 'brew_station_cooking.png', '茶屋酿造台打开灶台菜单、3 个灶位在做菜', '先拍家具外观（F1），再拍打开的灶台界面（不按 F1）'),
    ('furniture.html', '怎么摆', 'furniture_room.png', '一间摆好茶屋家具的屋子（茶桌、坐垫、灯）', '室内，晚上开灯更好看；F1'),
    ('abyss.html', '怎么进去', 'abyss_well.png', '星渊井入口和井旁的起点茶炉', '站在井边稍俯视，能看到井口特效；F1'),
    ('abyss.html', '战斗操作', 'abyss_fight.png', '星渊房间里和怪物交战、读招颜色提示亮起', '第三人称背后（F5），保留 HUD 和 Boss 血条'),
    ('abyss2.html', '区域一览', 'abyss2_zone.png', '第二章任一区域（如花信渡口）的场景', '刚进层时的远景；F1'),
    ('gacha.html', '怎么开', 'gacha_machine.png', '茶屋扭蛋机本体和抽奖动画', '注意：要等材质包 1.9.129a 热修上线后才看得见机器本体；平视近景，F1'),
    ('tabletop.html', '骗子酒馆', 'liar_tavern_table.png', '鼠鼠骗子酒馆一局：3×3 桌、几位玩家落座', '俯视 45° 能看到桌面和茶杯；F1'),
    ('games.html', '三个小游戏', 'lucky_pillar.png', '幸运之柱开局：一圈石柱上站着玩家、云海', '旁观视角从高处斜拍整圈石柱；F1'),
    ('bond.html', '喜宴', 'bond_feast.png', '结茶缘喜宴现场：宴席、浮字、宾客', '宴席旁平视；F1'),
    ('building.html', '电梯', 'elevator.png', '茶屋电梯：动作栏写「上楼」时的样子', '第一人称站在电梯方块上，保留 HUD 动作栏'),
    ('land.html', '环城庄园-/dipi', 'manor_plot.png', '环城庄园一块地：边界粒子 / 告示牌', '空中俯视整块地；F1'),
]


# 现在页面上放的是哪张渲染 / 示意图（polish-2）；没列的 = 占位已去掉、没放图
RENDERED = {
    'farm_greenhouse.png': 'images/renders/crop_field.webp（作物模型渲染）',
    'home_cutting_board.png': 'images/models/furniture/kitchen_counter.webp（料理台模型渲染）',
    'brew_station_cooking.png': 'images/renders/brew_station_menu.png（灶台菜单示意）',
    'furniture_room.png': 'images/renders/furniture_room.webp（家具模型渲染）',
    'liar_tavern_table.png': 'images/renders/liar_table.webp + liar_menu.png（模型渲染 + 菜单示意）',
}


def figure(title, desc, angle, fname):
    return ('<figure class="shot-todo" data-shot="' + fname + '"><div class="shot-box"><div><b>实机截图待补</b>'
            '<span>' + html.escape(title) + '</span></div></div>'
            '<figcaption>这里会换成游戏里的实机截图（还没拍，先不放假图）。</figcaption></figure>')


VOID = {'img', 'br', 'hr', 'input', 'meta', 'link', 'source', 'wbr', 'i'}


def block_end(s, start):
    """start 之后第一个完整同级块的结束位置；遇到下一个标题 / 外层结束就停在那里。"""
    depth, seen = 0, False
    for t in re.finditer(r'<(/?)([a-zA-Z0-9]+)[^>]*?(/?)>', s[start:]):
        name = t.group(2).lower()
        if name in VOID and not t.group(1):
            continue
        if t.group(1):
            depth -= 1
            if depth == 0 and seen:
                return start + t.end(), False
            if depth < 0:
                return start + t.start(), True
        else:
            if name in ('h2', 'h3') and depth == 0:
                return start + t.start(), True
            depth += 1
            seen = True
    return start, True


def insert(s, anchor, fig):
    m = re.search(r'<h[23] id="' + re.escape(anchor) + r'"[^>]*>.*?</h[23]>', s, re.S)
    if not m:
        raise SystemExit('找不到锚点 ' + anchor)
    pos, stop = block_end(s, m.end())
    # 「……：」结尾的段落后面通常紧跟列表 / 表格，图放到它们后面
    while not stop and re.search(r'[：:]\s*(</strong>)?\s*</p>$', s[:pos]):
        pos, stop = block_end(s, pos)
    return s[:pos] + '\n' + fig + s[pos:]


def write_list():
    lines = ['# 实机截图清单（2026-12-13，polish-2 更新）', '',
             '**站长 2026-12-13 20:40：「我就不拍了」。** 所以页面上不再放「实机截图待补」占位：'
             f'{len(RENDERED)} 处换成用我们自己素材做的图（图注写明「模型渲染」或「菜单示意」，不当成实机截图），其余 {len(SHOTS) - len(RENDERED)} 处直接去掉。', '',
             '这份清单留着备用：以后有人拍到实机截图，按「文件名」放到 `images/shots/`，运行 `python3 tools/shot_todo.py --fill`，'
             '会插到对应小标题下（图注「实机截图」）。拍法：Java 版 26.3、正式服材质包、GUI 缩放 2 或 3、1920×1080 或 1280×720、PNG；风景按 F1，菜单不按。', '',
             '| # | 页面 | 位置（小标题） | 文件名 | 拍什么 | 角度 / 设置 | 现在页面上 |', '|---|---|---|---|---|---|---|']
    for i, (page, anchor, fname, what, angle) in enumerate(SHOTS, 1):
        now = RENDERED.get(fname, '（占位已去掉）')
        lines.append(f'| {i} | {page} | #{anchor} | `images/shots/{fname}` | {what} | {angle} | {now} |')
    open(os.path.join(ROOT, 'docs/screenshot-shotlist.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')


def main():
    os.chdir(ROOT)
    fill = '--fill' in sys.argv
    for page, anchor, fname, what, angle in SHOTS:
        s = open(page, encoding='utf-8').read()
        if fill and os.path.exists('images/shots/' + fname) and 'images/shots/' + fname not in s:
            real = ('<figure class="menu-shot wide" data-shot="' + fname + '"><img src="images/shots/' + fname + '" alt="'
                    + html.escape(what) + '（实机截图）" loading="lazy"><figcaption>实机截图：' + html.escape(what) + '</figcaption></figure>')
            s = insert(s, anchor, real)
            open(page, 'w', encoding='utf-8').write(s)
    write_list()
    print(('插实机图（有文件的）' if fill else '只写清单'), len(SHOTS), '条；清单 docs/screenshot-shotlist.md')


if __name__ == '__main__':
    main()
