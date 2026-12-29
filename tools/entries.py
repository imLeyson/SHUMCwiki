#!/usr/bin/env python3
"""每页标题下的「入口」条：茶屋手账（Shift+F）里的文字路径 + 指令。
路径按 CozyLife MenuHub（1.9.200 起的新茶屋手账）里写着的页名 / 按钮名。改完运行 python3 tools/entries.py（可重复跑）。"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = {
 "newbie.html":   (["我的>新手指南>学徒手账", "今日>新手指南（新人前 7 天）"], ["/yindao renwu"]),
 "route.html":    (["今日"], ["/yindao"]),
 "town.html":     (["传送>回主城", "传送>主城导览"], ["/spawn"]),
 "signin.html":   (["今日>每日签到"], ["/qiandao"]),
 "farming.html":  (["生活>星露农耕", "生活>星露牧场"], ["/farm", "/ranch"]),
 "homestyle.html":(["厨房>家常菜"], []),
 "sifang.html":   (["厨房>私房菜"], ["/sifang"]),
 "fishing.html":  (["生活>钓鱼", "生活>捕虫"], ["/fish", "/bug"]),
 "crafts.html":   (["厨房>茶屋工坊 / 茶屋酿造台 / 宴席灶台", "成长>星露锻造坊 / 饰品匣"], ["/brew", "/feast", "/forge"]),
 "recipes.html":  (["厨房>美食食谱", "我的>图鉴总览>道具图鉴"], ["/kitchen", "/cozyitem"]),
 "cozylife.html": (["今日（订单、委托）", "社交>茶友"], ["/order tea", "/chayou"]),
 "tools.html":    (["商城>商业街>专精工具铺"], ["/npcshop tools"]),
 "helpers.html":  (["家园>领地帮工 / 茶屋职介所"], ["/bangong"]),
 "economy.html":  (["我的>茶屋钱包", "商城", "生活>出货"], ["/money", "/sell"]),
 "market.html":   (["生活>出货>茶屋行情"], ["/hangqing"]),
 "jobs.html":     (["成长>生活专精 / 专精天赋"], ["/job"]),
 "member.html":   (["赞助"], ["/huiyuan"]),
 "land.html":     (["家园>我的领地 / 环城庄园 / 商业街铺位"], ["/lingdi", "/dipi", "/playershop"]),
 "building.html": (["家园>茶屋建筑棒"], ["/jianzhu"]),
 "furniture.html":(["商城>商业街>柚子家具馆"], ["/npcshop furniture"]),
 "towns.html":    (["家园>私人领地 / 小镇"], ["/town"]),
 "guilds.html":   (["社交>公会"], ["/guild"]),
 "social.html":   (["社交", "成长>萌宠乐园", "玩乐>锦鲤许愿池"], ["/partner", "/pet", "/pool"]),
 "bond.html":     (["社交>结茶缘"], ["/chayuan"]),
 "abyss.html":    (["成长>星渊秘境"], ["/xy"]),
 "abyss2.html":   (["成长>星渊秘境>翻到第二章"], ["/xy"]),
 "adventure.html":(["成长>讨伐所"], ["/adventure"]),
 "arena.html":    (["传送>固定刷怪场"], ["/shuaguai"]),
 "explore.html":  (["传送>资源世界 / 随机野外"], ["/ziyuan", "/rtp"]),
 "pvp.html":      (["社交>切磋"], ["/qiecuo 玩家"]),
 "seasons.html":  (["今日>四季物语", "今日>限时活动"], ["/season", "/kfc"]),
 "xmas.html":     (["今日>限时活动>暖冬铃铛节"], ["/xmas"]),
 "games.html":    (["玩乐>茶屋游园会"], ["/youxi"]),
 "tabletop.html": (["玩乐>牌桌（买桌子）"], ["坐下就能玩"]),
 "toys.html":     (["商城>商业街>茶屋杂货铺 / 茶屋乐器行"], ["/yueqi"]),
 "items.html":    (["我的>衣橱"], ["/yichu"]),
 "gacha.html":    (["商城>兑换所>扭蛋"], ["/niudan"]),
}
def html(paths, cmds):
    ps = []
    for p in paths:
        parts = [x.strip() for x in p.split(">")]
        ps.append('<span class="path"><b>茶屋手账</b><i>›</i>' + '<i>›</i>'.join(f'<b>{x}</b>' for x in parts) + '</span>')
    out = '<p class="entry"><span class="en-k">入口</span>Shift+F ' + '<span class="or">；</span>'.join(ps)
    if cmds:
        out += '<span class="or">或</span>' + ' '.join(f'<code class="cmd">{c}</code>' if c.startswith("/") else c for c in cmds)
    return out + '</p>'
for f, (paths, cmds) in E.items():
    fp = os.path.join(ROOT, f); s = open(fp, encoding="utf-8").read()
    s = re.sub(r'<!-- entry:start -->.*?<!-- entry:end -->\n?', '', s, flags=re.S)
    block = '<!-- entry:start -->' + html(paths, cmds) + '<!-- entry:end -->\n'
    m = re.search(r'<header class="page-head">.*?</header>\n?', s, flags=re.S)
    if not m: print("no head", f); continue
    s = s[:m.end()] + block + s[m.end():]
    open(fp, "w", encoding="utf-8").write(s)
print("ok", len(E))
