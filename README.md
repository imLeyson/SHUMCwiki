# SHUMC鼠鼠茶屋 · 新手百科

SHUMC鼠鼠茶屋 Minecraft 服务器的中文新手百科。纯静态网站（HTML + CSS + 少量 JS），**不需要任何构建步骤**，GitHub Pages 直接从 `main` 分支根目录发布。

网址（开启 GitHub Pages 后）：<https://imleyson.github.io/SHUMCwiki/>

## 目录结构

```
index.html          首页 · 前 10 分钟快速上手
newbie.html         新人任务 · 十件小事：学徒手帐三章十件、14 份吃的礼物、学徒毕业（任意 5 件）、补领学徒装备、/yindao 新人引导卡与一键去野外
route.html          新手成长路线：第一天 / 第一周 / 之后、每日每周清单、前期赚钱
signin.html         每月签到日历：每天签到、累计 3 / 7 / 14 / 21 / 28 天大礼、满签主题、连签、补签与补签卡
town.html           主城与新手引导
items-db.html       物品查询：757 件物品一页搜（中文 / 别名 / 拼音 / 首字母），作用、获取方式、用途反查、出售价；数据 assets/items-db.json 由 tools/gen_items.py 生成
explore.html        资源世界探险：结构箱子按主题奖励、原版怪物掉落
economy.html        经济 · 茶屋币
market.html         茶屋行情 /hangqing：每天 0 点调价（60%–145%，一天最多 ±25%）、全服卖压、出货价平衡倍率、热门 / 滞销、所有玩法共用的出货额度（到手 6.5 万内全价 → 递减 → 10 万封顶、没有结转、新人减半）、物产不写价格、鱼只写体型
jobs.html           职业专精与天赋
farming.html        农耕与牧场
homestyle.html      农耕扩容 · 家常菜：4 种做菜料（洋葱 / 番茄搭架 / 水田稻谷 / 卷心菜）、料理台砧板与五档菜刀、13 种切法、稻草 / 麻绳 / 帆布 / 有机堆肥 / 面团、平底煎锅、沃土与蘑菇菌落、安逸、家常菜与家常宴席总览
sifang.html         私房菜 · 私房饮（12-20 上线）：15 件私房厨具与价格解锁、做菜页每格、火候小游戏（蓝 / 黄橙 / 亮绿 / 暗红）、原料大类 / 味型 / 做法 / 点缀、吃了才知道与尝过笔记、吃腻吃撑辣哭相克黑暗料理、毒与解药、变大变小、酿酒蒸馏陈酿与醉意、摆盘投喂、配方本、定制页（起名 / 介绍 / 外观）、配方卡、私房小馆与菜单牌、/sifang 指令
fishing.html        钓鱼、图鉴与捕虫
tools.html          专精工具：鱼竿、捕虫网、锄头、牧场与工坊器具、矿灯、熟练度、传奇工具
seasons.html        四季与庆典（暖冬铃铛节一段指向 xmas.html）· 休闲手感 · 连锁挖矿与连锁砍树
xmas.html           暖冬铃铛节（12-24 – 01-03，兑换到 01-10）：时间表、菜单示意、铃铛来源与日常 / 加班档、11 天日历、每日 / 加班委托、浮宫大雪松 5 档、兑换铺、时装与家具渲染、走失的驯鹿（不写谜底）、礼盒槲寄生贺卡、派对红包雨跨年、圣诞袜、冰湖鱼 / 暖冬厨房 / 雪松苗、装饰评比、趣味道具、折现
crafts.html         工坊 · 料理 · 锻造 · 饰品与饰品升星（每件 星0–星3 数值）
recipes.html        配方与道具图鉴（工作台合成格：麻绳 / 帆布 / 有机堆肥 / 面团 / 菜刀 / 煎锅；家常材料与砧板切法；灶台菜单与 36 道家常菜；工坊 17 配方、随身小吃 7 道、宴席与家常宴席、特产香料、合金、神器、家具速查）
adventure.html      冒险公会
social.html         社交 · 红包与聊天小功能 · 萌宠（含 12-20 起的 3D 整体模型、幼年 / 鹦鹉毛色、宠物照料、坐坐垫与亲密度）· 许愿池
games.html          茶屋游园会：小游戏（家具躲猫猫 / 碎茶盘 / 樱花跑酷 / 幸运之柱（45 样 4 档发放、真伤害、云下平台、随机事件、缩圈））、玩家自己开局 /youxi host、奖励与奖杯、背包安全、指令
tabletop.html       茶屋桌游：鼠鼠骗子酒馆（规则、六杯茶、夜场、押币、第一人称）、鼠鼠爆竹轮盘（真炮 / 哑炮、5 种道具、炮仗鼠老板与连胜称号、玩家间押币）、斗地主 / UNO（押茶屋币档位、每日 ±10 万、旁观看手牌）、狼人杀圆桌（默认板子、屠边 / 屠城、房主改板子、语音隔离）
member.html         茶屋会员：茶友 / 掌柜两档、身形、开通方式、到期规则
bond.html           结茶缘：求缘门槛、同心结、定婚期、喜帖与赴宴传送、仪式、随份子与礼簿、补办、解缘
cozylife.html       茶屋生活：茶屋订单 / 合作订单、茶友送礼与友谊、沃土 / 岩盐、手作台香饵、满堂彩、帮浇水 / 托管收菜、师徒、印章小铺、盛宴评比、锻造厨具、小饭馆、小镇 / 公会订单与厨艺赛
abyss.html          星渊秘境 1–30 层：通用规则（进井、读招、星尘、组队、商人、天象）+ 第一章 6 区、军械、套装刻印、兑换所
abyss2.html         星渊第二章 31–60 层：茶屋四季 6 区怪物与首领、场地道具、渊阶、四季渊器、6 套刻印、渊阶强化、季材保底
arena.html          茶屋刷怪场：亡灵墓地 / 蜘蛛洞 / 烈焰堡 / 史莱姆沼泽、规则（1 滴血、原版掉落、头颅每天 3 个、挂机暂停）
land.html           领地与家：环城庄园、商街旺铺、圈地与合并、中心点、领地名字与传送点、箱子商店、回家
building.html       建筑棒与电梯：茶屋建筑棒（铺面 / 一条线 / 撤销）、茶屋电梯
towns.html          私人领地与小镇：建立 / 加入、身份权限、子领地、规则与飞行、繁荣度、改名、传送点、公开地点 /places
pvp.html            PVP 与安全区：哪里能打、出生区 / 领地安全区、新手保护、同公会免伤、星渊队友保护、伤害系数、打架中限制
guilds.html         公会：建会、经验与等级奖励、周任务、周榜、公会商店、职位权限、银行仓库、传送点、驻扎、公会聊天
helpers.html        领地帮工：四种工作、契约与日薪、熟练度、心情、平衡规则、收益估算
items.html          衣橱与新道具：试衣间衣橱（帽饰 / 套装 / 背饰 / 特效 / 武器皮肤 / 护甲 / 收藏 7 页；特效页含星渊首领拖尾与会员尾迹、拖尾一次一条；界面三档大小）、搭配方案、方块帽、登山大背包与挂失补领、星渊新装备与补给、生活工具、宠物项圈与零食、社交道具
gacha.html          茶屋扭蛋机：怎么开、茶签来源（签到绑定茶签 / 茶屋币 / 盲盒 / 福签）、概率与保底、碎片商店、44 件奖品（16 帽饰 / 10 背饰 / 18 玩偶，玩偶模型渲染图）
toys.html           野外玩具与乐器：咸鱼大棒 / 平底锅 / 竹蜻蜓 / 纸飞机 / 星钩爪 / 加油鞭，木吉他 / 小竖琴（怎么买、怎么弹），能用的地方
cinema.html         放映屏 · 一起看（Dream Displays）：装 mod、黑色混凝土 + 钻石斧建屏、/display create、贴链接、Local / Synced、定时开播、每人 2 块
furniture.html      茶屋家具 · 柚子家具馆：分类与价格、摆放规则、家具联动玩法、免费拿家具
models.html         模型展示：家具与星渊怪物 / 首领的 3D 模型渲染图画廊
commands.html       常用指令速查（只收玩家指令）
faq.html            常见问题、术语表、星级与品质对照
404.html            找不到页面时 GitHub Pages 显示的页面（用 <base href="/SHUMCwiki/">，所以链接都能用）
sitemap.xml         站点地图（新增页面时顺手加一行）
assets/css/site.css 全站样式（2026-12-13 起：茶屋暖木 × Minecraft Wiki 风；先按手机窄屏设计；色值取自材质包菜单底图 menu_*.png）
assets/fonts/       标题像素字（Fusion Pixel 12px 子集，OFL-1.1，许可见 OFL.txt；tools/build_font.py 生成）
assets/search-index.json 站内搜索索引（tools/build_search.py 生成；改了页面内容要重跑）
assets/js/nav.js    页面清单：侧边栏分组和顺序 + 站内搜索的页面范围（由 tools/nav.py 生成，别手改）
tools/nav.py        导航生成器：改里面的 GROUPS / PAGES 后运行 python3 tools/nav.py，同时更新 nav.js 和首页「玩法地图」
assets/js/site.js   侧边栏、页内目录、上一页/下一页、页底导航框、物品格悬停提示、搜索、菜单图灯箱
images/brand/       pack.png（站点 logo 与 favicon）、og-card.png（分享链接时的预览图 1200×630）
images/art/         材质包 resource-pack/menu-art/ 里的菜单插画（侧边栏和卡片图标）
images/items/       材质包 assets/shumc/textures/item/ 里的物品、鱼、作物、昆虫贴图（32×32）
images/models/      3D 模型渲染图（furniture/ 家具（含扭蛋机）、plush/ 扭蛋玩偶、monsters/ 星渊怪物，取自材质包 furniture_preview 与 monsters/preview 的 3/4 视角，webp 透明底；pets/ 19 个萌宠 BetterModel 模型、xmas/ 走失的驯鹿）
images/xmas/        暖冬铃铛节：f_*.webp 家具 / 摆件模型渲染（取自仓库 docs/xmas-2026/preview 的 v10 家具图与 v4 圣诞树图）、outfits.webp 与 head_*.webp 四套时装渲染、menu_home.png 主菜单示意（暖冬菜单底图 + 材质包图标拼的）
images/newbie/      新人任务：学徒手帐 / 补领子页菜单渲染（SHUMC docs/previews/newbie-chain/render.py，用材质包底图和图标）、/yindao wild 落点示意图
images/diagrams/    route / town / land / economy / fishing 五页的自绘示意图（主城方位图按 CozySpawn 坐标、圈地 / 合并 / 箱子商店步骤、出货额度曲线按 market.sell-curve、钓鱼大赛领奖台、成长路线；图标取自材质包；生成脚本不在仓库）
images/cinema/      放映屏示意图（自绘：砌墙、选角、聊天栏、菜单、播放模式、装 mod；不是游戏截图）
images/tabletop/    炸金花 / 国际象棋：牌型表（tools/zjh_hands.py 用材质包扑克贴图拼）、桌子模型渲染、第一人称软件渲染示意（取自 SHUMC 仓库 docs/pending-1.9.183 / 1.9.184 预览）
images/misc/        盘子剩几口、乐器琴板这类不是菜单的小示意
images/mc/          界面小图：星级 / 星尘 / 皇冠 / 爱心 / 钱包、合成箭头、交易箭头、火焰、木板底纹；item/ 原版物品贴图、block/ 原版方块等轴图（Minecraft 26.3 客户端贴图，tools/mc_icons.py 生成）
images/shots/       实机截图（站长在游戏里拍，见 docs/screenshot-shotlist.md；放进来后运行 python3 tools/shot_todo.py --fill）
docs/               审查记录 audit-2026-12-13.md、实机截图拍摄清单 screenshot-shotlist.md
tools/strip_emoji.py  去 emoji / 检查（python3 tools/strip_emoji.py --check，提交前跑一次，应为 0）
tools/mcui.py       把配方 / 兑换表格转成物品格（一次性转换用；item_names*.json 是名字 → 图标对照）
.nojekyll           让 GitHub Pages 原样发布文件
```

## 2026-12-30 起：不放菜单图

站长 12-30：游戏里换了带文字的新茶屋手账，百科**不再放任何菜单渲染图 / 菜单格位说明**（「第几格」「第几行」「右下角」都不写）。每页标题下有一条「入口」（`tools/entries.py` 生成：茶屋手账里的页名 › 按钮名 + 指令），玩法步骤用 `ol.picsteps` 图文卡（物品贴图 + 一句话）。`tools/strip_menus.py` 可重复运行，确保没有菜单图混进来。界面里的 Shift 统一写「潜行」（键盘 Shift+F 除外）。

## 排版约定（2026-12-09 起，2026-12-13 改版补充）

- **不用 emoji**（站长 2026-12-13）。星级写 `<i class="g g-star" title="星"></i>`，星尘 `g-dust`，珍品 `g-crown`，颗心 `g-heart`，茶屋币 `g-coin`；按钮写文字（「礼物」「锁」）。提交前跑 `python3 tools/strip_emoji.py --check`。
- **物品格**：`<span class="slot" tabindex="0" data-tip="名字" data-lore="说明（可多行）" data-id="shumc:xxx"><img src="images/items/xxx.png" alt="名字"><b class="ct">2</b></span>`。悬停 / 点一下出现 MC 式紫边提示。
- **合成格**：`<div class="mc-recipe"><div class="mc-gui"><div class="mc-gui-title">工作台 · 有序合成</div><div class="mc-craft"><div class="mc-grid">9 个 .slot（空格用 .slot.empty）</div><i class="mc-arrow"></i><span class="slot big">产物</span></div></div><p class="craft-note">说明</p></div>`。
- **原料列**：`<div class="ing"><span class="slots">物品格…</span><span class="ing-txt">原文（带链接）</span></div>`。
- **兑换表**：`<div class="mc-trades"><div class="t-head">标题</div><div class="trade"><div class="t-row"><span class="t-cost">花费格</span><i class="t-arrow"></i>换到的格</div><div class="t-info"><div class="t-name">名字</div><div class="t-price">价格</div><span class="t-limit">每周 5 次</span><span class="t-req">需首通第 20 层</span><div class="t-note">备注</div></div></div></div>`。
- **信息框**：`<aside class="infobox float">`（标题 `.ib-title`、图 `.ib-img`、`<dl>` 行），电脑上浮在右边，手机上变成横排小卡。
- **实机截图**：没拍到的不放假图，用 `tools/shot_todo.py` 里的占位（「实机截图待补」）。

- 每页开头：标题 + 一句「这一页」（这页讲什么、你能做什么），写在 `<p class="lead">`。
- 每个 `<h2>` 和它下面的内容包在一个 `<section class="sec">` 卡片里；`<h2>` 前面的导语放 `<section class="sec sec-top">`。
- 步骤用 `<ol class="steps">`（自动编号圆点）；价格、数值用小表格。
- 4 列及以上的表格加 `class="stack"`，每个 `<td>` 带 `data-label="列名"`：手机上每行变成一张小卡片，电脑上照常是表格。
- 侧边栏和首页「玩法地图」按新人的阅读顺序分组（2026-12-12 起）：新手入门 → 日常玩法 → 经济与专精 → 家园与社交 → 星渊秘境 → 冒险与战斗 → 活动与小游戏 → 装扮 → 速查。新增页面时在 `tools/nav.py` 的 `PAGES` 里加一行再运行它。
- 「最近更新」用 `<div class="updates">`：最新两条展开，旧的折叠在 `<details>` 里。
- 改了页面内容记得运行 `python3 tools/build_search.py`，并把 `site.js` 里的搜索缓存键（`shumc-search-vNN`）加 1。

## 物品查询（items-db.html）：每次插件发版后重新生成

`items-db.html` 是一页能搜的物品数据库（作用 / 获取方式 / 用途反查 / 出售价 / 百科链接），数据全在 `assets/items-db.json`，由脚本从游戏代码和线上配置导出，**不要手改 JSON**。新版本插件上线后按下面重跑：

1. **导出物品**（要 JDK 25 和一个装了线上同版本 Cozy* JAR 的本地 Paper 测试服）：
   `bash tools/item_dump/run.sh <测试服目录> <JDK 目录>` → 写 `tools/items-dump.json`（每件真物品的名字、说明、模型、PDC 和行情底价）和 `tools/registries-dump.json`（各插件的枚举和静态表：配方、商店价、鱼区、家具价……）。插件新加了物品表就在 `tools/item_dump/src` 里补一行导出。
2. **拷线上配置**（只读，不改服务器）：`python3 tools/fetch_live_config.py <SSH 私钥>`（连接信息见游戏仓库 `ops/接管服务器.md`）→ `tools/live-config/`。这个目录在 `.gitignore` 里，**不要提交**。没有它脚本照样能跑，只是价格 / 限购按代码缺省、也不会标「尚未开放」。
3. **生成数据**：`python3 tools/gen_items.py /path/to/SHUMC` → `assets/items-db.json`，缺的图标自动补进 `images/items/`（平面贴图直接拷材质包；3D 模型用 `tools/model_icon.py` 渲成 `images/items/3d/*.png`）。看最后几行输出：
   - `没图标 / 没来源 / 没作用` 都应该是 0；不是 0 就在 `tools/items_extra.json` 的 `patch` 里补（文字里可以写 `{cfg:配置路径=缺省}`，会换成线上值）。
   - `线上配置 … 和代码缺省不同 N 项` 列出站长在线上改过的价格 / 限购，页面上用的是线上值。
   - `尚未开放` 列出线上没开的功能带的物品（`loop.moon-bait`、`loop.abyss-kitchen` 等开关），页面上照样能搜到，但标「尚未开放」。新功能开关在 `gen_items.py` 的 `NOT_OPEN` 那段加。
4. **全站搜索**：`python3 tools/build_search.py`（搜索索引带上每件物品，链到 `items-db.html#物品id`）。
5. 把 `site.js` 的 `shumc-search-vN` 和 `items-db.js` 的 `shumc-items-vN` 一起 +1，跑 `python3 tools/strip_emoji.py --check`，本地打开 `items-db.html` 搜几样东西（如 茶签、cq、活虫）看一眼再提交。

页面链接：`items-db.html#物品id` 直接打开某件物品的详情，`items-db.html?q=关键词` 打开时带上搜索词。

## 本地预览

搜索功能会用 `fetch` 读取 `assets/search-index.json`（读不到时再抓各页面），所以请用本地服务器打开（直接双击 html 也能看，只是搜索不可用）：

```bash
python3 -m http.server 8000
# 然后访问 http://localhost:8000/
```

## 修改已有页面

直接编辑对应的 `.html` 文件里 `<main class="content">` 的内容即可，页头、侧边栏、页脚每页都一样，不用动。

- `<h2>` 是大章节，会自动出现在侧边栏的页内目录里；`<h2>`、`<h3>` 都会被搜索索引，并自动生成锚点 id（规则：标题文字里的空格和标点换成 `-`）。要固定锚点，可以手写 `id`。
- 常用写法（样式都在 `site.css` 里）：

```html
<code class="cmd">/sell</code>                     指令
<kbd>Shift</kbd>                                  按键
<div class="table-wrap"><table>…</table></div>    表格（窄屏可横向滚动；列尽量 ≤4，手机好读）

<div class="callout tip">                         提示框：tip / warn / info
  <img class="px" src="images/items/mochi_coin.png" alt="">
  <div><p class="c-title">标题</p><p>正文</p></div>
</div>

<div class="item-grid">                           物品格子
  <div class="item"><img src="images/items/fish_koi.png" alt="">
    <div><div class="i-name">樱花锦鲤</div><div class="i-sub">40–140 cm</div></div></div>
</div>                                            （加 class="item legend" 是金框，"item oddity" 是虚线框）

<p class="entry">…</p>                         入口条（tools/entries.py 生成，别手写）
<ol class="picsteps"><li><img src="images/items/xx.png" alt=""><div><strong>步骤名</strong>一句话</div></li></ol>   图文步骤卡
<figure class="art"><img src="images/tabletop/zjh_hands.png" alt="…"><figcaption>…</figcaption></figure>       插图（不放菜单图）
```

- 像素图请加 `class="px"`（或放在上面这些组件里），浏览器会用 `image-rendering: pixelated` 放大，不会糊。

## 新增页面

1. 复制任意一个页面（例如 `land.html`）改名，比如 `events.html`；
2. 改 `<title>`、页头的图标 / 标题 / 简介，以及 `<main>` 里的内容；
3. 在 `tools/nav.py` 的 `PAGES` 里加一行（写上分组），运行 `python3 tools/nav.py`（侧边栏、首页玩法地图一起更新），图标可以用 `images/art/` 里任意一张：

```python
("events.html", "活动日历", "images/art/lantern.png", "一句话简介", "活动与小游戏"),
```

侧边栏、上一页/下一页和搜索都会自动包含新页面。

4. `<head>` 里 `<!-- meta:start -->` 到 `<!-- meta:end -->` 之间是分享预览（Open Graph）和 canonical 标签，复制页面后把里面的标题、简介和网址改成新页面的；再在 `sitemap.xml` 加一行。
5. 改了页面清单或大改标题后，把 `assets/js/site.js` 里搜索缓存的 `shumc-search-vN` 版本号 +1（现在是 v39；`assets/js/items-db.js` 里的 `shumc-items-vN` 跟着一起改），老访客的搜索才会立刻用上新内容。

## 图片从哪来

- **原版物品 / 方块**（2026-12-13 起）：`images/mc/item/` 是 Minecraft 26.3 客户端 jar 里的原版贴图原样复制；`images/mc/block/` 是 `tools/mc_icons.py` 按原版方块模型 JSON 把顶 / 左 / 右三面画成的等轴小图。合成格、原料格里的原版材料（小麦、铁锭、泥土……）用这些。
- **木板底纹**：`images/mc/bg_planks.png`（云杉木板）、`bar_planks.png`（深色橡木板）、`cherry.png`（樱花木板），原版贴图调暗 / 调色。
- **专精特产**（晨露茶芽 / 鲜润鱼露 / 茶具星砂）在游戏里就是原版杜鹃树叶 / 海晶砂粒 / 紫水晶碎片的样子（CozyLife `ProfessionManager.SpecialtyItem`），所以用原版图。

- **物品 / 鱼 / 作物 / 昆虫贴图**：复制自 SHUMC 仓库 `resource-pack/assets/shumc/textures/item/`，文件名和 `shumc:` 模型 id 一致（例如 `fish_koi.png`）。要加新图标，从那里复制到 `images/items/` 即可。
- **衣橱背饰模型图**：`images/models/wardrobe/wings_*.webp` 裁自 SHUMC 仓库 `插件指令与玩法文档/img/wardrobe/wings_preview.png`（`resource-pack/wardrobe_v5/preview_wings.py` 的模型渲染）。
- **菜单插画**：复制自 `resource-pack/menu-art/`。
- **萌宠模型图**：`images/models/pets/*.webp` 裁自 SHUMC 仓库 `docs/previews/pet-models/overview.png`（`resource-pack/pets/render_pets.py` 的模型渲染，3/4 视角戴项圈 + 坐下），抠掉底色。
- **驯鹿模型图**：`images/models/xmas/lost_deer.webp` 裁自 `docs/xmas-2026/preview/v10/v10_xmas_lost_deer.png`。
- **放映屏示意图**：`images/cinema/*.png` 是自己画的示意（脚本思路：224 宽小画布 + zpix 像素字，×3 放大），没有用原版贴图，也不是游戏截图；Dream Displays 的菜单是 mod 自带界面，图里只画了大概布局。
- **星渊怪物模型图**：`images/models/monsters/*.webp` 取自 SHUMC 仓库 `resource-pack/monsters/preview/<id>_combat.gif` 的第一帧（待机姿势），抠掉背景和地面阴影后裁边（2026-12-12 按当前 60 层模型全部重做，73 个）。
- **（12-30 起停用，图已删）菜单底图预览**：`images/menus/tg_*.png` 复制自 SHUMC 仓库 `resource-pack/towns_guilds_preview/`（小镇 / 公会 / 公开地点 / 主菜单新布局的底图 4 倍预览，图里的名字只是示例，没有悬停说明）。
- **（12-30 起停用，图已删）菜单渲染图**：用 SHUMC 仓库的 `plugin-src/tools/menu-preview`（本地 Paper 26.3 测试服 + 4 个插件 + MenuHarness 导出 `/tmp/menus.json`，再用 `render_menus.py` 画成 PNG）生成。渲染时的测试玩家是虚拟存档，所以图里的余额、等级、进度只是示例。插件菜单改版后，重新跑一遍工具，把对应 PNG 覆盖到 `images/menus/full/`；`images/menus/` 里的是裁掉右侧说明栏和下方空背包后的版本（宽 672 像素）。

只提交页面里真正用到的图片，没用到的可以删掉。

## 内容原则

- 只写**服务器上已经上线**的玩法；设计稿、路线图和未上线的内容不写。
- 数值以插件代码 / 游戏内菜单为准；插件改版后请同步更新对应页面。
- 只收玩家能用的指令，不写管理员指令和服务器运维信息。
- 服务器名称统一写「SHUMC鼠鼠茶屋」。
- **写法简单直白**（2026-12-02 全站精简后的统一风格）：每个功能按「一句话说是什么 → 怎么用（指令 / 入口）→ 关键数值表」写；能用表格就用表格，段落一两句；不写铺垫、套话、重复说明（别的页写过的放链接）。常见问题用 `<ul class="qa"><li><strong>问题？</strong> 答案</li></ul>`。

## 开启 GitHub Pages

仓库 Settings → Pages → Build and deployment：Source 选 **Deploy from a branch**，Branch 选 **main** / **/(root)**，保存。几分钟后访问 <https://imleyson.github.io/SHUMCwiki/>。

## 改版记录

- **2026-12-13 MC 百科风改版**（分支 `restyle-mcwiki`，站长 12-13 19:42「不要有 emoji，更贴合 mcwiki 的感觉，合成表、兑换内容、图片做好看」）：全站去 emoji（3,551 → 0）；新样式（木板底、茶屋菜单纸色面板、像素标题字、表格 wikitable 式）；6 个工作台合成格改成 MC 3×3 物品格；灶台菜 / 家常菜 / 宴席 / 工坊 / 军械 / 渊器 / 刻印 161 个原料格换成物品格；星辉兑换所（两章）和特产兑换改成村民交易式；配方图鉴 7 个信息框；物品格紫边悬停提示（带游戏内说明）；页底导航框；预生成搜索索引（搜物品名带图）；18 处「实机截图待补」占位 + 拍摄清单。审查见 `docs/audit-2026-12-13.md`。
- **2026-12-13 夜 二次打磨**（分支 `polish-2`，站长 12-13 20:40「你自由发挥，按照合理的来」）：撤掉 18 个「实机截图待补」占位（5 处换成模型渲染 / 菜单示意，13 处去掉，`tools/shot_todo.py --fill` 仍可插真图）；剩下 12 张商店 / 商人表约 110 行改成村民交易式并逐行对代码（`tools/shops_p2.py`）；25 个 MC 百科式信息框（`tools/infobox_p3.py`：特色作物、洒水器、做菜料、钓区与昆虫、传奇工具、玩法家具、星渊第二章首领、扭蛋机）；去 emoji 后的空格 / 断句约 40 句；电脑上表格首列带物品格时给够宽度；全站链接复核（2,995 个站内链接 / 图片 / 锚点 0 坏，外链只有本站 canonical，全部 200）。
- **2026-12-17 同步 rel-1141**（站长要求同步百科；数值依据 SHUMC aa0f73a2：CozyLife 1.9.141 / CozyGames 0.2.3 / CozyAbyss 0.12.4）：补 12-14 rel-1132 / rel-1133 与 12-17 rel-1141 已上线的内容——茶屋行情（出货额度 6.5 万→10 万封顶、无结转、波动 60%–145% / ±25%、全服卖压、出货价平衡倍率，经济 / 农耕 / 工坊 / 配方 / 常见问题 / 成长路线同步）、桌游新增鼠鼠爆竹轮盘、狼人杀默认板子与屠边 / 屠城 / 语音隔离、幸运之柱重做 + 第二轮、额度满交小镇 / 公会订单、子领地翻页与 /town plot give、繁荣度奖励 30 天防重复、衣橱特效页（首领拖尾 / 会员尾迹 / 拖尾一次一条 / 界面三档）、主世界不再自然刷怪；页脚版本号、首页最近更新、搜索索引 v28。小镇扶持、暖冬铃铛节开关关着，没写。
- **2026-12-20 百科整理**（站长「你按照合理的来，把百科全书梳理一下」）：新页 xmas.html（暖冬铃铛节整页，日期按线上 config：config 里没写 xmas.start/end，用代码缺省 12-24 → 01-03、兑换到 01-10、预热 12-20）；seasons.html 驯鹿段并进 xmas.html；补上线内容：商街税起征线（线上 free-max 19）、问卷 A 组（磁吸吸晶洞、盲盒连开 10、紫水晶块、整块涂蜡铜、出货提示一天一次）、右键木桶 / 营火不再开灶台、出货价第二版（market / farming / recipes / crafts / economy 的平衡倍率改成 v2）；新菜单示意 images/menus/pet_care.png（两个可见性开关）、images/xmas/menu_home.png；指令速查补 /xmas、/fuli、/trash；FAQ 补商街税、暖冬、隐藏宠物；搜索缓存 v32。
- **2026-12-20 同步 rel-1149**（站长「更新一下百科全书」「重点是图文的形式去展示，像 mcwiki 的感觉」；数值依据 SHUMC b87543ef：CozyLife 1.9.149 / CozySpawn 1.1.17 / 材质包 1.9.146 / Dream Displays 1.10.12 config）：私房菜页去掉「即将上线」改为已上线（家具页、指令页、导航同步）；新页 `newbie.html` 新人任务 · 十件小事（三章十件、14 份礼物逐项对 config `newbie-guide.quest.rewards`、学徒毕业 5 件、补领 100 币、/yindao 与一键野外 1500–6000 / 150 格 / 首次免费后 100 币 / 5 分钟 / 每天 3 次）；新页 `cinema.html` 放映屏（每人 2 块、只放支持的平台、广播和自定义链接只有 OP、Local / Synced、指令）；社交页萌宠加 3D 模型画廊（9 只 + 5 种鹦鹉毛色 + 6 只幼年 + 3 个坐姿）和两个可见性开关；四季页加暖冬铃铛节「走失的驯鹿」（只写玩法，不写谜底）；首页最近更新、本次更新卡片、前 10 分钟；页脚版本号；sitemap；搜索索引 v31。
- **2026-12-20 下午 五页图文化**（站长「可以」）：route / town / land / economy / fishing 改成 MC 百科式图文——信息框、物品格、交易卡、7 张自绘示意图（images/diagrams/），文字一条不少；顺手按代码 / 线上 config 改数：钓鱼大赛奖励（成长路线写的前三 200 / 120 / 80 → CozyFish 前 5 名 1,000 / 600 / 400 / 200 / 200 + 参与奖 150）、晶洞币 15–140 → 17–154（GeodeManager ×1.10）、转职卡每周 1 张 → 不限购（线上 job-change-card.weekly-limit: 0；jobs 页同步）、鱼 / 昆虫卖价改按出货价第二版、homestyle / recipes 卷心菜 6–12 → 9–18（PriceTableV2 ×1.5）与做菜料保底价、家常作物行情 0.7–1.3 → 0.6–1.45；搜索缓存 v33。
- **2026-12-20 傍晚 卖价按出货价第二版**（站长同意；数值依据 SHUMC b87543ef：`econ/PriceTableV2` + `MarketManager.computeBalance` 保底，对照 `docs/prices-before-after-v2.txt`，线上 CozyLife 1.9.149 config 无 `market.price-mult` 覆盖、`price-balance.rules` 用缺省 v2）：farming 12 种特色作物 / 原版作物 / 牧场加工品、recipes 灶台 34 道 / 家常菜 36 道 / 老 17 道 / 宴席一份 / 做菜料、crafts 茶饮、homestyle 做菜料与「家常菜是赚钱菜」，全部写成出货底价（星级 / 体型、行情前；作物写普通 ~ 珍品并附行情 0.6–1.45 后的范围，工坊行情 0.7–1.35）；建材百货 town「615 种」/ economy「600 多种」统一成线上开服日志的 687 种商品；cinema 加「屏幕是红色进度条？」FFmpeg 排查、mod 1.10.12 或更新

- **2026-12-22 同步 rel1160**（站长 23:08「可以，补充好」；线上 2026-12-22 19:27 起 CozyLife 1.9.160 / CozyFish 1.5.17 / CozyAbyss 0.12.6，代码依据 SHUMC 49d12ac8，数值按线上 config）：pvp 新增「切磋」（/qiecuo、/guild duel、公会成员页；12 格 / 30 秒 / 3 秒倒数 / 场地 24 格 / 180 秒平局 / 2 颗心算输；只在两人之间解开同公会免伤与新手保护）；member 新增「掌柜飞行」（主世界含野外与领地，交手后 10 秒不给、自动缓降免摔，切磋中不给）；towns 新增「小镇领地额度」（quota-v3：基础 2 万、活跃居民 1 万 / 其他居民 1 千、近 4 周最好一周、新镇 30 天起步期、捐格 / 买格 20 / 30 / 50 / 80 币每格、每镇最多买 20 万格、休眠 30 天、80% / 95% 提醒、迁移保底），繁荣度表补 Lv6–Lv10，建镇费按小镇扶持改 3,000（land / faq 同步）；items 背饰补 3D 重挂与「着色器背饰」/yichu shader；fishing / cozylife 鱼饵按 CozyFish 1.5.17（+5%、对口 +4%、权重 ×2 / ×3、单独封顶 15% / 活虫 22%、咬钩快 15%、香饵共 +8%）；abyss「只用弓」挑战房 0.12.6；social 萌宠动作预览 6 张；sifang 已退役一栏；commands / guilds 补指令；首页最近更新与本次更新卡片；页脚版本号；搜索缓存 v36。
- **2026-12-23 会员特权写清楚 + 查方块记录（待上线，分支 wiki/member-perks-1223）**（站长 14:23「会员增加 /co i」、14:25「把特权都写清楚」；代码依据 SHUMC CozyLife 1.9.167）：member 两档表补私房配方本（菜 / 饮各 10 / 16 道，普通 6 道，漆木食盒 / 琉璃盏）、掌柜免费帽饰写明 25 顶、新行「查方块记录 /co i」；新段「查方块记录」（左键谁放 / 谁挖、右键邻格和门按钮、/co l 2 翻页、别人领地没权限的箱子不查、不能回滚 / 搜索、到期收回）；入口写 /huiyuan tequan；到期段补飞行和查方块收回；搜索缓存 v39（v38 留给 wiki/daixin-1223）。上线后再合 main。
