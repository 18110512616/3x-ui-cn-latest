#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
3x-ui 中文固化安装脚本生成器

输入：官方 install.sh（v3.12.0） + 同目录 cn-map.tsv 汉化词表
输出：仓库根目录 install-x-ui-cn.sh（已汉化、面板包双源：本仓库镜像优先，官方回退）

用法：
    python3 build/localize.py --official ../official-3.12.0.sh
    # 不指定 --official 时，读取 build 目录上一级的 official-3.12.0.sh

说明：
- 词表按 old 长度降序做子串替换，避免短句先命中把长句拆坏。
- 只改交互提示文案与面板包下载/校验来源；依赖安装、服务写入等核心逻辑保持官方原样。
- x-ui.sh / x-ui.rc / systemd unit 等小文件仍从官方 raw 拉取（与二进制同版本）。
"""

import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

FIXED_VERSION = "v3.12.0"
MIRROR_REPO = "18110512616/3x-ui-cn-latest"
UPSTREAM_REPO = "MHSanaei/3x-ui"


def load_map(path):
    pairs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            pairs.append((parts[0], parts[1]))
    # 长句优先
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


# ---- 单源：全部资源仅从本仓库 Release 获取，不回退官方 ----
MIRROR_BLOCK = f'''
# ===== 全部资源仅从本仓库 Release 获取（固定 {FIXED_VERSION}）=====
XUI_FIXED_VERSION="{FIXED_VERSION}"
MIRROR_BASE="https://github.com/{MIRROR_REPO}/releases/download/${{XUI_FIXED_VERSION}}"

# 从本仓库 Release 下载资产；失败直接退出，不回退官方源
# $1=资产文件名  $2=输出路径  $3=保留占位（兼容旧调用，忽略）
download_release_asset() {{
    local asset="$1" out="$2"
    curl -fLR --retry 3 --retry-delay 2 --connect-timeout 15 --speed-limit 1 --speed-time 300 -o "${{out}}" "${{MIRROR_BASE}}/${{asset}}" || {{
        echo -e "${{red}}从本仓库 Release 下载失败：${{asset}}${{plain}}"
        exit 1
    }}
    if [[ ! -s "${{out}}" ]]; then
        echo -e "${{red}}下载的 ${{asset}} 为空${{plain}}"
        exit 1
    fi
    echo -e "${{green}}已从本仓库下载：${{asset}}${{plain}}"
}}
'''

ANCHOR_PLAIN = "plain='\\033[0m'\n"

# ---- 重写校验函数：校验值仅从本仓库 Release 获取 ----
NEW_VERIFY = '''verify_release_checksum() {
    local asset="$1" file="$2" tag="$3" sums="$2.sha256" code expected actual
    rm -f "${sums}"
    code=$(curl -sL --retry 3 --connect-timeout 15 --max-time 60 -o "${sums}" -w '%{http_code}' "${MIRROR_BASE}/${asset}.sha256")
    if [[ "${code}" == "404" ]]; then
        rm -f "${sums}"
        echo -e "${yellow}No checksum published for this release, skipping verification${plain}"
        return 0
    fi
    if [[ "${code}" != "200" ]]; then
        rm -f "${sums}" "${file}"
        echo -e "${red}Failed to download the checksum for $(basename "${file}") (HTTP ${code})${plain}"
        exit 1
    fi
    expected=$(awk 'NR == 1 {print $1}' "${sums}")
    actual=$(sha256sum "${file}" | awk '{print $1}')
    rm -f "${sums}"
    if [[ ! "${expected}" =~ ^[0-9a-f]{64}$ || "${expected}" != "${actual}" ]]; then
        rm -f "${file}"
        echo -e "${red}Checksum mismatch for $(basename "${file}"): expected ${expected:-<none>}, got ${actual}${plain}"
        exit 1
    fi
    echo -e "${green}Checksum verified: ${actual}${plain}"
}'''

OLD_VERIFY_RE = re.compile(
    r"verify_release_checksum\(\) \{.*?\n\}", re.S
)

# 固定版本后 resolve_latest_tag 已无调用，整段删除（避免残留官方 latest 地址）
RESOLVE_FUNC_RE = re.compile(
    r"# resolve_latest_tag prints the latest stable release tag\..*?\n\}\n", re.S
)

# ---- 分支 1 开头：固定版本后移除无意义的 resolve_latest_tag 调用 ----
OLD_RESOLVE = '''        tag_version=$(resolve_latest_tag)
        if [[ ! -n "$tag_version" ]]; then
            echo -e "${red}Failed to fetch x-ui version, it may be due to GitHub API restrictions, please try it later${plain}"
            exit 1
        fi
'''

# ---- 分支 1：无参安装（固定版本，不再 resolve_latest_tag）----
OLD_BRANCH1 = '''        echo -e "Got x-ui latest version: ${tag_version}, beginning the installation..."
        curl -fLR --retry 5 --retry-delay 3 --connect-timeout 15 --speed-limit 1 --speed-time 300 -o ${xui_folder}-linux-$(arch).tar.gz https://github.com/MHSanaei/3x-ui/releases/download/${tag_version}/x-ui-linux-$(arch).tar.gz
        if [[ $? -ne 0 ]]; then
            echo -e "${red}Downloading x-ui failed, please be sure that your server can access GitHub ${plain}"
            exit 1
        fi
        if [[ ! -s ${xui_folder}-linux-$(arch).tar.gz ]]; then
            rm ${xui_folder}-linux-$(arch).tar.gz -f
            echo -e "${red}Downloaded x-ui release archive is empty${plain}"
            exit 1
        fi
        verify_release_checksum "https://github.com/MHSanaei/3x-ui/releases/download/${tag_version}/x-ui-linux-$(arch).tar.gz" "${xui_folder}-linux-$(arch).tar.gz"'''

NEW_BRANCH1 = '''        tag_version="${XUI_FIXED_VERSION}"
        echo -e "Got x-ui version: ${tag_version}, beginning the installation..."
        asset="x-ui-linux-$(arch).tar.gz"
        download_release_asset "${asset}" "${xui_folder}-linux-$(arch).tar.gz" "${tag_version}"
        if [[ $? -ne 0 ]]; then
            echo -e "${red}Downloading x-ui failed, please be sure that your server can access GitHub ${plain}"
            exit 1
        fi
        if [[ ! -s ${xui_folder}-linux-$(arch).tar.gz ]]; then
            rm ${xui_folder}-linux-$(arch).tar.gz -f
            echo -e "${red}Downloaded x-ui release archive is empty${plain}"
            exit 1
        fi
        verify_release_checksum "${asset}" "${xui_folder}-linux-$(arch).tar.gz" "${tag_version}"'''

# ---- 分支 2：指定版本安装 ----
OLD_BRANCH2 = '''        url="https://github.com/MHSanaei/3x-ui/releases/download/${tag_version}/x-ui-linux-$(arch).tar.gz"
        echo -e "Beginning to install x-ui ${tag_version}"
        curl -fLR --retry 5 --retry-delay 3 --connect-timeout 15 --speed-limit 1 --speed-time 300 -o ${xui_folder}-linux-$(arch).tar.gz ${url}'''

NEW_BRANCH2 = '''        asset="x-ui-linux-$(arch).tar.gz"
        echo -e "Beginning to install x-ui ${tag_version}"
        download_release_asset "${asset}" "${xui_folder}-linux-$(arch).tar.gz" "${tag_version}"'''

OLD_BRANCH2_VERIFY = '''        verify_release_checksum "${url}" "${xui_folder}-linux-$(arch).tar.gz"'''
NEW_BRANCH2_VERIFY = '''        verify_release_checksum "${asset}" "${xui_folder}-linux-$(arch).tar.gz" "${tag_version}"'''

# ---- 小文件：x-ui.sh / x-ui.rc / systemd unit 同样只从本仓库 Release 取 ----
SMALL_FILE_REPLACEMENTS = [
    ('"https://raw.githubusercontent.com/MHSanaei/3x-ui/${ref}/${name}"',
     '"${MIRROR_BASE}/${name}"', "probe-url"),
    ('curl -fLRo "${xui_script_temp}" "https://raw.githubusercontent.com/MHSanaei/3x-ui/${script_ref}/x-ui.sh"',
     'curl -fLRo "${xui_script_temp}" "${MIRROR_BASE}/x-ui.sh"', "xui-sh"),
    ('curl -fLRo "${xui_rc_temp}" "https://raw.githubusercontent.com/MHSanaei/3x-ui/${script_ref}/x-ui.rc"',
     'curl -fLRo "${xui_rc_temp}" "${MIRROR_BASE}/x-ui.rc"', "xui-rc"),
    ('service_unit_url="https://raw.githubusercontent.com/MHSanaei/3x-ui/${script_ref}/x-ui.service.debian"',
     'service_unit_url="${MIRROR_BASE}/x-ui.service.debian"', "svc-debian"),
    ('service_unit_url="https://raw.githubusercontent.com/MHSanaei/3x-ui/${script_ref}/x-ui.service.arch"',
     'service_unit_url="${MIRROR_BASE}/x-ui.service.arch"', "svc-arch"),
    ('service_unit_url="https://raw.githubusercontent.com/MHSanaei/3x-ui/${script_ref}/x-ui.service.rhel"',
     'service_unit_url="${MIRROR_BASE}/x-ui.service.rhel"', "svc-rhel"),
]


def must_replace(text, old, new, label):
    if old not in text:
        sys.stderr.write(f"[ERR] 锚点未命中：{label}\n")
        sys.exit(2)
    return text.replace(old, new, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--official", default=os.path.join(ROOT, "official-3.12.0.sh"))
    ap.add_argument("--map", default=os.path.join(HERE, "cn-map.tsv"))
    ap.add_argument("--out", default=os.path.join(ROOT, "install-x-ui-cn.sh"))
    args = ap.parse_args()

    with open(args.official, encoding="utf-8") as f:
        text = f.read()

    # 先做结构改造（双源常量/函数、校验函数、两处下载），锚点按官方原文匹配，
    # 避免后面词表汉化破坏代码块。

    # 注入双源常量/函数
    text = must_replace(text, ANCHOR_PLAIN, ANCHOR_PLAIN + MIRROR_BLOCK, "mirror-block")

    # 重写校验函数
    if not OLD_VERIFY_RE.search(text):
        sys.stderr.write("[ERR] verify_release_checksum 函数未定位\n")
        sys.exit(2)
    text = OLD_VERIFY_RE.sub(NEW_VERIFY, text, count=1)

    # 删除无调用的 resolve_latest_tag 死函数
    text = RESOLVE_FUNC_RE.sub("", text, count=1)

    # 两处下载改造
    text = must_replace(text, OLD_RESOLVE, "", "resolve-block")
    text = must_replace(text, OLD_BRANCH1, NEW_BRANCH1, "branch1")
    text = must_replace(text, OLD_BRANCH2, NEW_BRANCH2, "branch2")
    text = must_replace(text, OLD_BRANCH2_VERIFY, NEW_BRANCH2_VERIFY, "branch2-verify")

    # 小文件下载/探测地址改为本仓库 Release
    for old, new, label in SMALL_FILE_REPLACEMENTS:
        text = must_replace(text, old, new, label)

    # 最后跑汉化词表
    pairs = load_map(args.map)
    text, hit, miss = apply_map(text, pairs)
    print(f"[MAP] 命中 {hit}/{len(pairs)}，未命中 {len(miss)}")
    for m in miss:
        print("  未命中:", m)

    # 头部说明注释
    header = f"""#!/bin/bash
# ============================================================
#  3x-ui {FIXED_VERSION} 中文固化安装脚本（由 build/localize.py 生成）
#  - 全部资源（面板包 / 校验文件 / x-ui.sh / x-ui.rc / 服务文件）仅从
#    本仓库 Release 获取，不回退官方 MHSanaei/3x-ui
#  - 交互提示已汉化；依赖安装、服务写入等核心逻辑保持官方原样
# ============================================================
"""
    text = re.sub(r"^#!\/bin\/bash\n", "", text, count=1)
    text = header + text

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(args.out, 0o755)
    print(f"[OK] 已生成：{args.out}")


if __name__ == "__main__":
    main()
