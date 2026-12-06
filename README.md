# 3x-ui 中文安装脚本（固定 v3.12.0）

基于官方 3x-ui **v3.12.0** 安装脚本生成的中文固化安装包。交互提示、菜单、关键流程文案已汉化；依赖安装、sha256 校验、systemd/OpenRC 服务写入等核心逻辑保持官方原样。装完的面板是官方原版，登录后把语言切成「简体中文」即可。

## 一键安装

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/18110512616/3x-ui-cn-latest/main/install-cn.sh)
```

## 下载来源（仅本仓库 Release）

**全部资源只从本仓库 Release 获取，不回退官方 `MHSanaei/3x-ui`。** 安装过程中需要的面板二进制包、校验文件、`x-ui.sh`、`x-ui.rc`、systemd/OpenRC 服务文件，均从本仓库对应版本的 Release 下载；任一资源取不到即中止安装。

| 类别 | 来源 |
|---|---|
| 面板二进制包（已归档 amd64 / arm64） | 本仓库 Release |
| 校验文件 `.sha256` | 本仓库 Release |
| `x-ui.sh` / `x-ui.rc` / 各系统 service 服务文件 | 本仓库 Release |

> 已归档到本仓库 Release 的资产：`install-x-ui-cn.sh`、`x-ui-linux-amd64.tar.gz`、`x-ui-linux-arm64.tar.gz` 及对应 `.sha256`，另含 `x-ui.sh`、`x-ui.rc`、`x-ui.service.debian`、`x-ui.service.arch`、`x-ui.service.rhel`。面板包均经官方 sha256 校验一致。
>
> 注意：本仓库**仅归档 amd64 / arm64** 面板包；其他架构（386 / armv5 / armv6 / armv7 / s390x）未归档，且不会回退官方，此类架构无法通过本脚本安装。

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
| `install-cn.sh` | 入口脚本：从本仓库 Release 取固化脚本并执行；取不到即报错退出 |
| `install-x-ui-cn.sh` | 固化安装脚本（由生成器产出，已汉化；全部资源单走本仓库 Release） |
| `build/localize.py` | 生成器：读官方 `install.sh` + 词表，注入单源下载逻辑，产出 `install-x-ui-cn.sh` |
| `build/cn-map.tsv` | 汉化词表（TAB 分隔，旧文 → 中文；按长度降序替换） |
| `build/localize-cli.py` | CLI 生成器：读官方 `x-ui.sh`，复用通用词表 + CLI 专属词表，产出汉化版 `x-ui.sh` |
| `build/cli-map.tsv` | CLI 命令行菜单专属汉化词表（TAB 分隔） |
| `build/entry-template.sh` | 入口脚本模板 |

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
- 命令行管理 `x-ui` 的主菜单、各子菜单与提示文案已一并汉化；命令、路径、包名、DSN、系统配置项等保持官方原样

## 免责声明

仅供个人学习与通信使用，请遵守所在地区法律法规，勿用于非法用途。
