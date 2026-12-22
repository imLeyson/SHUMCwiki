#!/bin/bash
# 物品导出：编译 ItemDump 插件 → 装进本地 Paper 26.3 测试服（装好线上同版本的 Cozy* JAR）→ 开服导出 → 自动关服。
# 用法：bash tools/item_dump/run.sh <测试服目录> <JDK 目录>    输出 tools/items-dump.json
set -euo pipefail
SRV=$1; JDK=$2
HERE="$(cd "$(dirname "$0")" && pwd)"
CP=$(find "$SRV/libraries" -name '*.jar' | paste -sd ':'):$(ls $SRV/versions/*/paper-*.jar)
B=$(mktemp -d); mkdir -p "$B/c"
"$JDK/bin/javac" --release 25 -encoding UTF-8 -proc:none -nowarn -cp "$CP" -d "$B/c" $(find "$HERE/src" -name '*.java')
cp "$HERE/res/plugin.yml" "$B/c/"
"$JDK/bin/jar" cf "$SRV/plugins/ItemDump.jar" -C "$B/c" .
cd "$SRV"
rm -rf world world_nether world_the_end
# CozySpawn 首次开服会自动盖茶屋镇（很慢），标记成已建好
mkdir -p plugins/CozySpawn && [ -f plugins/CozySpawn/spawn.yml ] || echo "built: true" > plugins/CozySpawn/spawn.yml
timeout ${ITEMDUMP_TIMEOUT:-600} "$JDK/bin/java" -Xshare:off -Xmx2G -Ditemdump.dir="$HERE/.." -Ditemdump.calls="$HERE/calls.txt" -jar paper.jar nogui < /dev/null > itemdump.log 2>&1 || true
rm -f "$SRV/plugins/ItemDump.jar"
grep "ITEMDUMP DONE" itemdump.log || { tail -40 itemdump.log; exit 1; }
