#!/usr/bin/env python3
"""百科导航生成器：改这里的 PAGES / GROUPS，然后运行 `python3 tools/nav.py`。

会写两个地方：
  1. assets/js/nav.js       侧边栏分组和顺序、上一页 / 下一页、站内搜索的页面范围
  2. index.html 里 <!-- map:start --> 到 <!-- map:end --> 之间的「玩法地图」卡片
旧网址都不变（只改分组和顺序）。
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 分组顺序 = 新人从上往下读的顺序：先入门，再日常玩法，再赚钱，再星渊和冒险，最后速查
GROUPS = [
    # (分组名, 一句话, 首页卡片的 class, 分组小图标——材质包贴图，不用 emoji)
    ("新手入门", "刚进服先看这里", "g-start", "images/art/signpost.png"),
    ("日常玩法", "种田、钓鱼、做菜、过日子", "g-life", "images/art/harvest.png"),
    ("经济与专精", "茶屋币怎么赚怎么花", "g-money", "images/art/purse.png"),
    ("家园与社交", "安家、建镇、交朋友", "g-home", "images/art/cottage.png"),
    ("星渊秘境", "60 层副本，读招打怪", "g-abyss", "images/art/abyss_well.png"),
    ("冒险与战斗", "悬赏、刷怪、探险", "g-fight", "images/art/wanted.png"),
    ("活动与小游戏", "庆典、游园会、桌游、玩具", "g-fun", "images/art/wreath.png"),
    ("装扮", "衣橱、帽饰、扭蛋机", "g-look", "images/art/ringbox.png"),
    ("速查", "指令和常见问题", "g-ref", "images/art/scrolls.png"),
]

PAGES = [
    ("index.html", "首页 · 快速上手", "images/art/teahouse.png", "前 10 分钟、玩法在哪找、最近更新", "新手入门"),
    ("newbie.html", "新人任务 · 十件小事", "images/items/apprentice_journal.png", "学徒手帐三章十件、吃的礼物、学徒毕业、一键去野外", "新手入门"),
    ("route.html", "新手成长路线", "images/art/signpost.png", "第一天、第一周做什么，每日每周清单", "新手入门"),
    ("town.html", "主城与新手引导", "images/art/torii.png", "茶屋镇、商业街、NPC、资源世界", "新手入门"),
    ("signin.html", "每月签到日历", "images/items/signin_day_done.png", "累计签到大礼、连签、补签卡", "新手入门"),
    ("farming.html", "农耕与牧场", "images/art/harvest.png", "17 种作物、温室、肥料、牧场", "日常玩法"),
    ("homestyle.html", "农耕扩容 · 家常菜", "images/items/home_onion_diced.png", "做菜料、砧板菜刀、稻草帆布堆肥、36 道家常菜", "日常玩法"),
    ("sifang.html", "私房菜 · 私房饮", "images/items/pd_stove_icon.png", "自己配菜酿酒、起名换样子、配方卡、私房小馆", "日常玩法"),
    ("fishing.html", "钓鱼、图鉴与捕虫", "images/art/creel.png", "75 种鱼、十大钓区、诱饵、昆虫", "日常玩法"),
    ("crafts.html", "工坊 · 料理 · 锻造", "images/art/kettle.png", "酿造台做菜酿酒、宴席、锻造坊大厅、升星、符文、饰品匣", "日常玩法"),
    ("recipes.html", "配方与道具图鉴", "images/art/journal.png", "工作台合成格、灶台菜单、家常菜、小吃、宴席、神器", "日常玩法"),
    ("cozylife.html", "茶屋生活", "images/items/ui_tea_orders.png", "茶屋订单、茶友、师徒、小饭馆、厨艺赛", "日常玩法"),
    ("tools.html", "专精工具", "images/items/net_galaxy.png", "专精鱼竿、捕虫网、锄头、传奇工具", "日常玩法"),
    ("helpers.html", "领地帮工", "images/items/ui_helper.png", "四种帮工、职介所、收益估算", "日常玩法"),
    ("economy.html", "经济 · 茶屋币", "images/art/purse.png", "怎么赚怎么花、每天上限、商店、建材百货 844 种", "经济与专精"),
    ("market.html", "茶屋行情", "images/items/ui_market_stats.png", "每天浮动的收购价、卖压、所有玩法共用的出货额度", "经济与专精"),
    ("jobs.html", "职业专精与天赋", "images/art/strawhat.png", "四种专精、天赋、技能、转职卡", "经济与专精"),
    ("member.html", "茶屋会员", "images/items/ui_mui_sponsor.png", "茶友 / 掌柜两档、怎么开通", "经济与专精"),
    ("land.html", "领地与家", "images/art/cottage.png", "庄园、商铺、圈地、多个家、箱子商店", "家园与社交"),
    ("building.html", "建筑棒与电梯", "images/items/build_wand.png", "茶屋建筑棒、茶屋电梯", "家园与社交"),
    ("furniture.html", "茶屋家具 · 家具馆", "images/art/housekey.png", "家具价格、怎么摆、能玩的家具", "家园与社交"),
    ("towns.html", "私人领地与小镇", "images/art/townhall.png", "建镇、权限、子领地、繁荣度", "家园与社交"),
    ("guilds.html", "公会", "images/art/guildcrest.png", "公会等级、周任务、商店、银行仓库", "家园与社交"),
    ("social.html", "社交 · 萌宠 · 许愿池", "images/art/mice.png", "搭子、红包、聊天、头颅、地图画、萌宠", "家园与社交"),
    ("bond.html", "结茶缘", "images/items/ui_bond_home.png", "求缘、定婚期、喜宴、随份子、礼簿", "家园与社交"),
    ("voice.html", "游戏内语音", "images/art/cheers.png", "附近语音、小队频道、mod 安装", "家园与社交"),
    ("cinema.html", "放映屏 · 一起看", "images/items/ui_pd_preview.png", "自己做屏幕放 B 站视频，大家同步看", "家园与社交"),
    ("abyss.html", "星渊秘境 1–30 层", "images/art/abyss_well.png", "怎么进、怎么打、第一章 6 区、军械、兑换所", "星渊秘境"),
    ("abyss2.html", "星渊第二章 31–60 层", "images/items/ui_abyss_chapter.png", "四季 6 区怪物与首领、渊阶、渊器、刻印", "星渊秘境"),
    ("models.html", "模型展示", "images/art/crate.png", "家具与星渊 60 层怪物、首领的 3D 模型", "星渊秘境"),
    ("adventure.html", "冒险公会", "images/art/wanted.png", "讨伐悬赏、试炼 Boss、公会军需", "冒险与战斗"),
    ("arena.html", "茶屋刷怪场", "images/items/ui_guild_sword.png", "四块刷怪地、史莱姆沼泽、凋零骷髅头", "冒险与战斗"),
    ("explore.html", "资源世界探险", "images/art/map.png", "结构箱子、原版怪多掉", "冒险与战斗"),
    ("pvp.html", "PVP 与安全区", "images/items/galaxy_sword.png", "哪里能打、安全区、新手保护", "冒险与战斗"),
    ("seasons.html", "四季与庆典", "images/art/wreath.png", "换季、庆典、疯狂星期四、连锁挖矿", "活动与小游戏"),
    ("xmas.html", "暖冬铃铛节", "images/items/xmas/xmas_icon_bell.png", "12-24 – 01-03：铃铛、日历、委托、大雪松、兑换铺、驯鹿、派对", "活动与小游戏"),
    ("games.html", "茶屋游园会", "images/items/ui_game_prophunt.png", "躲猫猫、碎茶盘、跑酷、幸运之柱，自己开局", "活动与小游戏"),
    ("tabletop.html", "茶屋桌游", "images/items/wolf/wolf.png", "斗地主、UNO、骗子酒馆、爆竹轮盘、炸金花、国际象棋、狼人杀", "活动与小游戏"),
    ("toys.html", "野外玩具与乐器", "images/items/ins_guitar.png", "咸鱼大棒、竹蜻蜓、星钩爪、乐器", "活动与小游戏"),
    ("items.html", "衣橱与新道具", "images/art/ringbox.png", "试衣间、特效与拖尾、搭配、方块帽、背饰、背包挂失", "装扮"),
    ("gacha.html", "茶屋扭蛋机", "images/items/gacha_key.png", "茶签、概率保底、44 件帽饰背饰玩偶", "装扮"),
    ("items-db.html", "物品查询", "images/items/crystal_lens.png", "搜任意物品：作用、获取方式、用途反查、出售价", "速查"),
    ("commands.html", "常用指令速查", "images/art/scrolls.png", "玩家能用的指令和别名", "速查"),
    ("faq.html", "常见问题与术语", "images/art/corkboard.png", "常见问题、术语表、星级对照", "速查"),
]


def main():
    order = [g[0] for g in GROUPS]
    gicon = {g[0]: g[3] for g in GROUPS}
    pages = sorted(PAGES, key=lambda p: order.index(p[4]))
    nav = [dict(href=h, title=t, icon=i, desc=d, group=g) for h, t, i, d, g in pages]
    js = "/* 侧边栏导航 + 站内搜索的页面清单（由 tools/nav.py 生成，按分组排序；要改请改 nav.py 再运行）。 */\nwindow.SHUMC_NAV = [\n"
    js += ",\n".join("  " + json.dumps(n, ensure_ascii=False) for n in nav) + "\n];\n"
    js += "window.SHUMC_GROUPS = " + json.dumps([dict(name=g[0], sub=g[1], icon=g[3]) for g in GROUPS], ensure_ascii=False) + ";\n"
    open(os.path.join(ROOT, "assets/js/nav.js"), "w", encoding="utf-8").write(js)

    out = ['<!-- map:start -->']
    for g, sub, cls, gi in GROUPS:
        items = [p for p in pages if p[4] == g and p[0] != "index.html"]
        if not items:
            continue
        out.append(f'<div class="nav-group {cls}"><h3 class="ng-title"><img class="px" src="{gi}" alt="">{g}<small>{sub}</small></h3><div class="card-grid">')
        for h, t, i, d, _ in items:
            out.append(f'<a class="card" href="{h}"><img class="px" src="{i}" alt=""><div><div class="card-title">{t}</div><div class="card-desc">{d}</div></div></a>')
        out.append('</div></div>')
    out.append('<!-- map:end -->')
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    s, n = re.subn(r'<!-- map:start -->.*?<!-- map:end -->', "\n".join(out), s, flags=re.S)
    if n != 1:
        raise SystemExit("index.html 里没找到 <!-- map:start --> / <!-- map:end -->")
    open(p, "w", encoding="utf-8").write(s)
    print(f"nav.js：{len(nav)} 页；首页玩法地图已更新")


if __name__ == "__main__":
    main()
