#!/usr/bin/env bash
# ============================================================
#  3x-ui 中文安装脚本 · 入口（固定 v3.12.0）
#
#  下载优先级：
#    1) 本仓库 Release 归档的固化汉化脚本 install-x-ui-cn.sh
#       （面板包双源：本仓库镜像优先，官方 MHSanaei/3x-ui 回退）
#    2) 兜底：现场拉取官方 install.sh，用内置词表汉化后执行
#
#  用法：
#    bash install-cn.sh                 # 安装/升级 v3.12.0（中文提示）
#    CN_ONLY=1 bash install-cn.sh       # 只产出汉化脚本，不执行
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
TMP_ORIG="$(mktemp -t xui-install-orig-XXXXXX.sh)"
TMP_CN="$(mktemp -t xui-install-cn-XXXXXX.sh)"
TMP_MAP="$(mktemp -t xui-cn-map-XXXXXX.txt)"
cleanup() { rm -f "${TMP_PINNED}" "${TMP_ORIG}" "${TMP_CN}" "${TMP_MAP}"; }
trap cleanup EXIT

echo -e "${green}== 3x-ui 中文安装脚本 ==${plain}"
echo -e "目标版本：${yellow}${XUI_VERSION}${plain}"

# ---------- 1) 优先：本仓库 Release 固化脚本 ----------
PINNED_URL="https://github.com/${SELF_REPO}/releases/download/${XUI_VERSION}/install-x-ui-cn.sh"
if curl -fsSL --connect-timeout 20 "${PINNED_URL}" -o "${TMP_PINNED}" && [[ -s "${TMP_PINNED}" ]]; then
    echo -e "${green}已从本仓库 Release 获取固化安装脚本${plain}"
    if bash -n "${TMP_PINNED}"; then
        if [[ "${CN_ONLY}" == "1" ]]; then
            OUT="${XUI_CN_OUT:-./install-x-ui-cn.sh}"
            cp "${TMP_PINNED}" "${OUT}"; chmod 755 "${OUT}"
            echo -e "${green}已生成固化脚本：${OUT}${plain}"
            exit 0
        fi
        echo -e "${green}开始安装（以下交互提示均为中文）...${plain}"
        echo ""
        bash "${TMP_PINNED}"
        exit $?
    else
        echo -e "${yellow}固化脚本语法异常，回退官方现场汉化流程${plain}"
    fi
else
    echo -e "${yellow}本仓库 Release 暂无固化脚本，回退官方现场汉化流程${plain}"
fi

# ---------- 2) 兜底：现场拉官方 install.sh 并汉化 ----------
if [[ "${XUI_VERSION}" == "latest" || "${XUI_VERSION}" == "master" ]]; then
    SCRIPT_URL="https://raw.githubusercontent.com/mhsanaei/3x-ui/master/install.sh"
    VERSION_LABEL="最新版(master)"
else
    SCRIPT_URL="https://raw.githubusercontent.com/mhsanaei/3x-ui/${XUI_VERSION}/install.sh"
    VERSION_LABEL="${XUI_VERSION}"
fi

echo -e "正在下载官方安装脚本..."
if ! curl -fsSL --connect-timeout 20 "${SCRIPT_URL}" -o "${TMP_ORIG}" || [[ ! -s "${TMP_ORIG}" ]]; then
    echo -e "${red}下载官方安装脚本失败${plain}"
    echo -e "${yellow}请确认服务器能访问 GitHub（raw.githubusercontent.com），必要时给 curl 配置代理后重试。${plain}"
    exit 1
fi

echo -e "${green}下载完成，正在汉化交互提示...${plain}"
content="$(cat "${TMP_ORIG}")"
hit=0; miss=0; miss_list=""

cat >"${TMP_MAP}" <<'MAP'
@@MAP@@
MAP

# 按长度降序应用替换：长句先处理，避免短句先命中把长句拆坏
while IFS=$'\t' read -r old new; do
    [[ -z "${old:-}" ]] && continue
    [[ "${old}" == \#* ]] && continue
    before="${content}"
    content="${content//"${old}"/"${new}"}"
    if [[ "${content}" != "${before}" ]]; then
        hit=$((hit + 1))
    else
        miss=$((miss + 1))
        miss_list="${miss_list}
  - ${old}"
    fi
done < <(awk -F'\t' 'NF>1 {print length($0) "\t" $0}' "${TMP_MAP}" | sort -rn | cut -f2-)

printf '%s\n' "${content}" >"${TMP_CN}"

echo -e "${green}汉化替换：成功 ${hit} 条，未命中 ${miss} 条${plain}"
if [[ "${miss}" -gt 0 ]]; then
    echo -e "${yellow}以下原文未在脚本中找到（官方改版后可能出现，不影响安装）：${miss_list}${plain}"
fi

if ! bash -n "${TMP_CN}"; then
    echo -e "${red}汉化后的脚本语法检查未通过，已停止。${plain}"
    echo -e "${yellow}为了安全，请改用官方原版脚本安装。${plain}"
    exit 1
fi

echo -e "${green}语法检查通过${plain}"

if [[ "${CN_ONLY}" == "1" ]]; then
    OUT="${XUI_CN_OUT:-./install-cn-localized.sh}"
    cp "${TMP_CN}" "${OUT}"; chmod 755 "${OUT}"
    echo -e "${green}已生成汉化脚本：${OUT}${plain}"
    exit 0
fi

echo -e "${green}开始安装（以下交互提示均为中文）...${plain}"
echo ""
bash "${TMP_CN}"
