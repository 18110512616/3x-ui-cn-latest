#!/usr/bin/env bash
# ============================================================
#  3x-ui 中文安装脚本 · 入口（固定 v3.12.0）
#
#  全部资源（面板包 / 校验文件 / x-ui.sh / x-ui.rc / 服务文件）
#  仅从本仓库 Release 获取，不回退官方 MHSanaei/3x-ui。
#
#  用法：
#    bash install-cn.sh                 # 安装/升级 v3.12.0（中文提示）
#    CN_ONLY=1 bash install-cn.sh        # 只产出固化脚本，不执行
#
#  非交互安装透传官方环境变量：
#    XUI_NONINTERACTIVE=1 XUI_PANEL_PORT=2053 XUI_DB_TYPE=sqlite bash install-cn.sh
# ============================================================

set -uo pipefail

red='\033[0;31m'
green='\033[0;32m'
yellow='\033[0;33m'
blue='\033[0;34m'
plain='\033[0m'

XUI_VERSION="${XUI_VERSION:-v3.12.0}"
CN_ONLY="${CN_ONLY:-0}"
SELF_REPO="18110512616/3x-ui-cn-latest"

while [[ $# -gt 0 ]]; do
    case "$1" in
        -h | --help)
            sed -n '3,18p' "$0" | sed 's/^#\{1,\}\s*//'
            exit 0
            ;;
        *)
            echo -e "${yellow}未知参数：$1${plain}"
            exit 1
            ;;
    esac
done

if [[ "${CN_ONLY}" != "1" && ${EUID} -ne 0 ]]; then
    echo -e "${red}错误：${plain} 请使用 root 权限运行本脚本（sudo -i 后重试）"
    exit 1
fi

TMP_PINNED="$(mktemp -t xui-pinned-XXXXXX.sh)"
cleanup() { rm -f "${TMP_PINNED}"; }
trap cleanup EXIT

echo -e "${green}== 3x-ui 中文安装脚本 ==${plain}"
echo -e "目标版本：${yellow}${XUI_VERSION}${plain}"

PINNED_URL="https://github.com/${SELF_REPO}/releases/download/${XUI_VERSION}/install-x-ui-cn.sh"
echo -e "正在从本仓库 Release 获取固化安装脚本..."
if ! curl -fsSL --connect-timeout 20 "${PINNED_URL}" -o "${TMP_PINNED}" || [[ ! -s "${TMP_PINNED}" ]]; then
    echo -e "${red}下载本仓库 Release 固化脚本失败${plain}"
    echo -e "${yellow}请检查网络能否访问 github.com，或确认该版本 Release 已归档 install-x-ui-cn.sh。${plain}"
    exit 1
fi

if ! bash -n "${TMP_PINNED}"; then
    echo -e "${red}固化脚本语法检查未通过，已停止。${plain}"
    exit 1
fi

if [[ "${CN_ONLY}" == "1" ]]; then
    OUT="${XUI_CN_OUT:-./install-x-ui-cn.sh}"
    cp "${TMP_PINNED}" "${OUT}"; chmod 755 "${OUT}"
    echo -e "${green}已生成固化脚本：${OUT}${plain}"
    exit 0
fi

echo -e "${green}开始安装（以下交互提示均为中文）...${plain}"
echo ""
bash "${TMP_PINNED}"
