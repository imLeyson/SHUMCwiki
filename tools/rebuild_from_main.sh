#!/bin/bash
# 本次改版的整条流水线（从 main c27eb6f 的页面重新生成）。依赖：/tmp/shumc-live（SHUMC 13402e0e 源码）、/tmp/pack（材质包 1.9.129 解包）、/tmp/vanilla（26.3 原版 jar 解包）、/tmp/fp（Fusion Pixel 字体）。以后改页面直接改 HTML，不用再跑这个。
# 注意：之后手写的改动（首页「12-13 晚 百科」更新条目、README）不在流水线里，重跑会覆盖页面，别再跑；以后直接改 HTML。
set -e
cd "$(dirname "$0")/.."
git checkout c27eb6f -- '*.html'
python3 tools/strip_emoji.py
sed -i 's/<li> /<li>/g' *.html
python3 tools/item_names.py
python3 tools/nav.py
python3 tools/mcui.py | tail -3
python3 tools/shot_todo.py
python3 tools/build_search.py
python3 tools/build_font.py /tmp/fp/fusion-pixel-12px-proportional-zh_hans.ttf.woff2
