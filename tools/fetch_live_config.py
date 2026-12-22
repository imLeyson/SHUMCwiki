#!/usr/bin/env python3
"""把线上服的插件配置（只读）拷到 tools/live-config/（已在 .gitignore 里，别提交：里面有站长的开关和预留密钥位）。

用法：python3 tools/fetch_live_config.py <SSH 私钥路径>
  连接信息见游戏仓库 ops/接管服务器.md；只执行 `sudo -n cat`，不改线上任何东西。
gen_items.py 读到这些文件时，用线上值覆盖代码里的缺省价格 / 限购 / 开关（没有这个目录就全按代码缺省）。
"""
import os
import sys

import paramiko

FILES = ['CozyLife/config.yml', 'CozyAbyss/config.yml', 'CozyGames/config.yml']
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live-config')

key = paramiko.Ed25519Key.from_private_key_file(sys.argv[1])
c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('mc73.starmc.cn', 15562, 'shumcai', pkey=key, look_for_keys=False, allow_agent=False, timeout=30)
for f in FILES:
    _, o, e = c.exec_command(f"sudo -n cat '/srv/shumc/plugins/{f}'")
    data = o.read()
    if not data:
        print('读不到', f, e.read().decode(errors='replace'))
        continue
    os.makedirs(os.path.dirname(os.path.join(OUT, f)), exist_ok=True)
    open(os.path.join(OUT, f), 'wb').write(data)
    print(f, len(data), '字节')
c.close()
