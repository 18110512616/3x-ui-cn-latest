#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
x-ui.sh 命令行菜单汉化生成器

输入：官方 v3.12.0 x-ui.sh + install 通用词表 cn-map.tsv + CLI 专属词表 cli-map.tsv
输出：Release 归档用的汉化版 x-ui.sh（替换到 /usr/bin/x-ui）

说明：
- 只汉化展示文案（菜单 / 提示 / 询问 / 错误），不改判断逻辑、命令、路径、DSN。
- installed_script_url 改为指向本仓库 Release 的 x-ui.sh，避免“更新菜单”把汉化版覆盖回官方英文。
- 面板二进制在线更新（update / update_dev 拉官方 update.sh）不属于菜单范畴，保持原样。
"""

import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

FIXED_VERSION = "v3.12.0"
MIRROR_REPO = "18110512616/3x-ui-cn-latest"

# 主菜单整段替换（避免短词在别处被误伤）
OLD_MENU = '''╔────────────────────────────────────────────────╗
│  ${green}3X-UI Panel Management Script${plain}                │
│  ${green}0.${plain} Exit Script                               │
│────────────────────────────────────────────────│
│  ${green}1.${plain} Install                                   │
│  ${green}2.${plain} Update                                    │
│  ${green}3.${plain} Update to Dev Channel (latest commit)     │
│  ${green}4.${plain} Update Menu                               │
│  ${green}5.${plain} Legacy Version                            │
│  ${green}6.${plain} Uninstall                                 │
│────────────────────────────────────────────────│
│  ${green}7.${plain} Reset Username & Password                 │
│  ${green}8.${plain} Reset Web Base Path                       │
│  ${green}9.${plain} Reset Settings                            │
│  ${green}10.${plain} Change Port                              │
│  ${green}11.${plain} View Current Settings                    │
│────────────────────────────────────────────────│
│  ${green}12.${plain} Start                                    │
│  ${green}13.${plain} Stop                                     │
│  ${green}14.${plain} Restart                                  │
|  ${green}15.${plain} Restart Xray                             │
│  ${green}16.${plain} Check Status                             │
│  ${green}17.${plain} Logs Management                          │
│────────────────────────────────────────────────│
│  ${green}18.${plain} Enable Autostart                         │
│  ${green}19.${plain} Disable Autostart                        │
│────────────────────────────────────────────────│
│  ${green}20.${plain} SSL Certificate Management               │
│  ${green}21.${plain} Cloudflare SSL Certificate               │
│  ${green}22.${plain} IP Limit Management                      │
│  ${green}23.${plain} Firewall Management                      │
│  ${green}24.${plain} SSH Port Forwarding Management           │
│  ${green}25.${plain} PostgreSQL Management                    │
│────────────────────────────────────────────────│
│  ${green}26.${plain} Enable BBR                               │
│  ${green}27.${plain} Update Geo Files                         │
│  ${green}28.${plain} Speedtest by Ookla                       │
╚────────────────────────────────────────────────╝'''

NEW_MENU = '''╔────────────────────────────────────────────────╗
│  ${green}3X-UI 面板管理脚本${plain}                      │
│  ${green}0.${plain} 退出脚本                                 │
│────────────────────────────────────────────────│
│  ${green}1.${plain} 安装                                     │
│  ${green}2.${plain} 更新                                     │
│  ${green}3.${plain} 更新到开发通道（最新提交）               │
│  ${green}4.${plain} 更新菜单                                 │
│  ${green}5.${plain} 旧版本                                    │
│  ${green}6.${plain} 卸载                                     │
│────────────────────────────────────────────────│
│  ${green}7.${plain} 重置用户名和密码                       │
│  ${green}8.${plain} 重置访问路径（Web Base Path）          │
│  ${green}9.${plain} 重置设置                                 │
│  ${green}10.${plain} 修改端口                                │
│  ${green}11.${plain} 查看当前设置                            │
│────────────────────────────────────────────────│
│  ${green}12.${plain} 启动                                    │
│  ${green}13.${plain} 停止                                    │
│  ${green}14.${plain} 重启                                    │
│  ${green}15.${plain} 重启 Xray                               │
│  ${green}16.${plain} 检查状态                                │
│  ${green}17.${plain} 日志管理                                │
│────────────────────────────────────────────────│
│  ${green}18.${plain} 开启开机自启                           │
│  ${green}19.${plain} 关闭开机自启                           │
│────────────────────────────────────────────────│
│  ${green}20.${plain} SSL 证书管理                           │
│  ${green}21.${plain} Cloudflare SSL 证书                    │
│  ${green}22.${plain} IP 限制管理                            │
│  ${green}23.${plain} 防火墙管理                             │
│  ${green}24.${plain} SSH 端口转发管理                       │
│  ${green}25.${plain} PostgreSQL 管理                        │
│────────────────────────────────────────────────│
│  ${green}26.${plain} 开启 BBR                               │
│  ${green}27.${plain} 更新 Geo 文件                          │
│  ${green}28.${plain} Ookla 网速测试                         │
╚────────────────────────────────────────────────╝'''

# 顶部注入本仓库镜像常量
MIRROR_LINE = f'MIRROR_BASE="https://github.com/{MIRROR_REPO}/releases/download/${{XUI_FIXED_VERSION}}"\nXUI_FIXED_VERSION="{FIXED_VERSION}"\n'
ANCHOR_PLAIN = "plain='\\033[0m'\n"

# installed_script_url：改指向本仓库镜像，避免更新菜单覆盖汉化版
OLD_SCRIPT_URL = '''installed_script_url() {
    local ver
    ver=$("${xui_folder}/x-ui" -v 2> /dev/null | tr -d '[:space:]')
    if [[ "$ver" =~ ^[0-9]+\\.[0-9]+\\.[0-9]+$ ]] && curl -fsIL -o /dev/null "https://raw.githubusercontent.com/MHSanaei/3x-ui/v${ver}/x-ui.sh"; then
        echo "https://raw.githubusercontent.com/MHSanaei/3x-ui/v${ver}/x-ui.sh"
    else
        echo -e "${yellow}No x-ui.sh published for the installed version (${ver:-unknown}), using main${plain}" >&2
        echo "https://raw.githubusercontent.com/MHSanaei/3x-ui/main/x-ui.sh"
    fi
}'''

NEW_SCRIPT_URL = '''installed_script_url() {
    echo "${MIRROR_BASE}/x-ui.sh"
}'''


def load_map(path):
    pairs = []
    if not os.path.exists(path):
        return pairs
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            pairs.append((parts[0], parts[1]))
    pairs.sort(key=lambda p: len(p[0]), reverse=True)
    return pairs


def apply_map(text, pairs):
    hit = 0
    miss = []
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new)
            hit += 1
        else:
            miss.append(old)
    return text, hit, miss


def must_replace(text, old, new, label):
    if old not in text:
        sys.stderr.write(f"[ERR] 锚点未命中：{label}\n")
        sys.exit(2)
    return text.replace(old, new, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--official", default=os.path.join(ROOT, "assets-v3.12.0", "scripts", "x-ui.sh"))
    ap.add_argument("--cn-map", default=os.path.join(HERE, "cn-map.tsv"))
    ap.add_argument("--cli-map", default=os.path.join(HERE, "cli-map.tsv"))
    ap.add_argument("--out", default=os.path.join(ROOT, "release-assets", FIXED_VERSION, "x-ui.sh"))
    args = ap.parse_args()

    with open(args.official, encoding="utf-8") as f:
        text = f.read()

    # 主菜单整段替换
    text = must_replace(text, OLD_MENU, NEW_MENU, "main-menu")

    # 注入镜像常量
    text = must_replace(text, ANCHOR_PLAIN, ANCHOR_PLAIN + MIRROR_LINE, "mirror-line")

    # 菜单脚本下载源改本仓库
    text = must_replace(text, OLD_SCRIPT_URL, NEW_SCRIPT_URL, "script-url")

    # 合并通用词表 + CLI 专属词表做子串汉化
    pairs = load_map(args.cn_map) + load_map(args.cli_map)
    pairs.sort(key=lambda p: len(p[0]), reverse=True)
    text, hit, miss = apply_map(text, pairs)
    print(f"[MAP] 命中 {hit}/{len(pairs)}，未命中 {len(miss)}")
    for m in miss:
        print("  未命中:", m)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(args.out, 0o755)
    print(f"[OK] 已生成：{args.out}")


if __name__ == "__main__":
    main()
