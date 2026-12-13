# 实机截图清单（2026-12-13，polish-2 更新）

**站长 2026-12-13 20:40：「我就不拍了」。** 所以页面上不再放「实机截图待补」占位：5 处换成用我们自己素材做的图（图注写明「模型渲染」或「菜单示意」，不当成实机截图），其余 13 处直接去掉。

这份清单留着备用：以后有人拍到实机截图，按「文件名」放到 `images/shots/`，运行 `python3 tools/shot_todo.py --fill`，会插到对应小标题下（图注「实机截图」）。拍法：Java 版 26.3、正式服材质包、GUI 缩放 2 或 3、1920×1080 或 1280×720、PNG；风景按 F1，菜单不按。

| # | 页面 | 位置（小标题） | 文件名 | 拍什么 | 角度 / 设置 | 现在页面上 |
|---|---|---|---|---|---|---|
| 1 | index.html | #前-10-分钟 | `images/shots/spawn_teahouse.png` | 出生点茶屋镇全景：茶屋、樱花树、商业街入口 | 白天晴天，出生点往茶屋方向退后约 15 格，稍俯视；F1 隐藏界面 | （占位已去掉） |
| 2 | town.html | #茶屋镇 | `images/shots/town_overview.png` | 茶屋镇主街：NPC、商业街专柜、传送点 | 白天，站在主街中间平视，能看到 2–3 个 NPC 头顶名字；F1 | （占位已去掉） |
| 3 | town.html | #主城-NPC | `images/shots/town_npc.png` | 对着一个主城 NPC 右键后打开的菜单（真实界面） | 不按 F1，保留菜单；GUI 缩放 2–3 | （占位已去掉） |
| 4 | farming.html | #温室 | `images/shots/farm_greenhouse.png` | 温室里种满特色作物、带洒水器 | 傍晚暖光，温室门口往里看；F1 | images/renders/crop_field.webp（作物模型渲染） |
| 5 | homestyle.html | #四种做菜料 | `images/shots/home_tomato_trellis.png` | 番茄搭架（麻绳右键番茄苗）和水田稻谷长成 | 白天，蹲下近景能看清架子和稻穗；F1 | （占位已去掉） |
| 6 | homestyle.html | #砧板 | `images/shots/home_cutting_board.png` | 料理台砧板上放着食材、手拿菜刀准备切 | 第一人称，对准料理台；保留手持物品，F1 关掉准星以外的 HUD 可选 | images/models/furniture/kitchen_counter.webp（料理台模型渲染） |
| 7 | fishing.html | #怎么钓 | `images/shots/fish_bite.png` | 钓区里抛竿、浮漂下沉上钩的瞬间 | 第一人称，黄昏水面；保留 HUD 能看到动作栏提示 | （占位已去掉） |
| 8 | crafts.html | #灶台怎么用 | `images/shots/brew_station_cooking.png` | 茶屋酿造台打开灶台菜单、3 个灶位在做菜 | 先拍家具外观（F1），再拍打开的灶台界面（不按 F1） | images/renders/brew_station_menu.png（灶台菜单示意） |
| 9 | furniture.html | #怎么摆 | `images/shots/furniture_room.png` | 一间摆好茶屋家具的屋子（茶桌、坐垫、灯） | 室内，晚上开灯更好看；F1 | images/renders/furniture_room.webp（家具模型渲染） |
| 10 | abyss.html | #怎么进去 | `images/shots/abyss_well.png` | 星渊井入口和井旁的起点茶炉 | 站在井边稍俯视，能看到井口特效；F1 | （占位已去掉） |
| 11 | abyss.html | #战斗操作 | `images/shots/abyss_fight.png` | 星渊房间里和怪物交战、读招颜色提示亮起 | 第三人称背后（F5），保留 HUD 和 Boss 血条 | （占位已去掉） |
| 12 | abyss2.html | #区域一览 | `images/shots/abyss2_zone.png` | 第二章任一区域（如花信渡口）的场景 | 刚进层时的远景；F1 | （占位已去掉） |
| 13 | gacha.html | #怎么开 | `images/shots/gacha_machine.png` | 茶屋扭蛋机本体和抽奖动画 | 注意：要等材质包 1.9.129a 热修上线后才看得见机器本体；平视近景，F1 | （占位已去掉） |
| 14 | tabletop.html | #骗子酒馆 | `images/shots/liar_tavern_table.png` | 鼠鼠骗子酒馆一局：3×3 桌、几位玩家落座 | 俯视 45° 能看到桌面和茶杯；F1 | images/renders/liar_table.webp + liar_menu.png（模型渲染 + 菜单示意） |
| 15 | games.html | #三个小游戏 | `images/shots/lucky_pillar.png` | 幸运之柱开局：一圈石柱上站着玩家、云海 | 旁观视角从高处斜拍整圈石柱；F1 | （占位已去掉） |
| 16 | bond.html | #喜宴 | `images/shots/bond_feast.png` | 结茶缘喜宴现场：宴席、浮字、宾客 | 宴席旁平视；F1 | （占位已去掉） |
| 17 | building.html | #电梯 | `images/shots/elevator.png` | 茶屋电梯：动作栏写「上楼」时的样子 | 第一人称站在电梯方块上，保留 HUD 动作栏 | （占位已去掉） |
| 18 | land.html | #环城庄园-/dipi | `images/shots/manor_plot.png` | 环城庄园一块地：边界粒子 / 告示牌 | 空中俯视整块地；F1 | （占位已去掉） |
