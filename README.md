# 3x-ui 中文安装脚本（固定 v3.12.0）

基于官方 3x-ui **v3.12.0** 安装脚本生成的中文固化安装包。交互提示、菜单、关键流程文案已汉化；依赖安装、sha256 校验、systemd/OpenRC 服务写入等核心逻辑保持官方原样。装完的面板是官方原版，登录后把语言切成「简体中文」即可。

## 一键安装

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/18110512616/3x-ui-cn-latest/main/install-cn.sh)
```

## 下载来源（双源兜底）

面板二进制包优先从**本仓库 Release 镜像**下载；镜像不可用（404 / 网络失败）时自动回退官方 `MHSanaei/3x-ui`。校验文件同样双源获取。

| 类别 | 来源 |
|---|---|
| 面板二进制包（amd64 / arm64） | 本仓库 Release 优先，官方回退 |
| 其他架构（386 / armv5 / armv6 / armv7 / s390x） | 官方 Release（本仓库未归档） |
| `x-ui.sh` / `x-ui.rc` / systemd unit 服务文件 | 官方 raw 仓库（与二进制同版本） |

> 已归档到本仓库 Release 的面板包：`x-ui-linux-amd64.tar.gz`、`x-ui-linux-arm64.tar.gz` 及对应 `.sha256`，均经官方 sha256 校验一致。

## 其他用法

```bash
# 只产出固化汉化脚本，不执行安装
CN_ONLY=1 bash install-cn.sh

# 非交互安装（云端 / 脚本化），透传官方环境变量
XUI_NONINTERACTIVE=1 XUI_PANEL_PORT=2053 XUI_DB_TYPE=sqlite bash install-cn.sh
```

## 仓库文件

| 文件 | 说明 |
|---|---|
| `install-cn.sh` | 入口脚本：先取本仓库 Release 固化脚本，失败回退现场拉官方脚本汉化 |
| `install-x-ui-cn.sh` | 固化安装脚本（由生成器产出，已汉化 + 双源下载） |
| `build/localize.py` | 生成器：读官方 `install.sh` + 词表，注入双源逻辑，产出 `install-x-ui-cn.sh` |
| `build/cn-map.tsv` | 汉化词表（TAB 分隔，旧文 → 中文；按长度降序替换） |
| `build/entry-template.sh` | 入口脚本模板，词表注入后生成 `install-cn.sh` |

## 版本说明

- 当前固定 **v3.12.0**（2026-11-29 官方稳定版），**不做** CI 自动跟随官方 latest。
- 升级到新版本时：替换 `build/localize.py` 中的 `FIXED_VERSION`，重新下载官方对应 `install.sh` 跑生成器，补齐新词表，再把新面板包归档到 Release。

## 环境要求

- Linux（Debian/Ubuntu/Armbian、RHEL/CentOS/Rocky/Alma、Fedora、Arch/Manjaro、openSUSE、Alpine）
- root 权限
- 服务器能访问 GitHub

## 装完之后

- 面板本身支持简体中文：登录页右下角切换语言，或 面板设置 → 常规 → 语言 → 简体中文
- 新版本不再使用默认 `admin/admin`，首个面板账号密码为随机生成，会打印在安装日志里
- 命令行管理仍用 `x-ui`（该菜单为官方英文版，未汉化）

## 免责声明

仅供个人学习与通信使用，请遵守所在地区法律法规，勿用于非法用途。
