---
name: hermes-plugin-install
description: "Hermes 多技能插件一键安装命令——从 GitHub 仓库批量安装 plugin 包内的所有 skill（官方 hermes skills install 只支持单 skill，此工具补齐批量安装缺口）。触发词：安装插件/装plugin/批量装skill/plugin install/hermes-plugin-install/一键安装技能/从GitHub装skill。"
category: software-development
tags: [hermes, plugin, skill-install, cli, tooling, github]
version: "1.0.0"
author: junagent
license: MIT
allowed-tools:
  - "Read"
  - "Write"
  - "Bash"
  - "terminal"
  - "search_files"
metadata:
  hermes:
    tags: [plugin-installer, cli-tool, ecosystem]
---

# Hermes Plugin Installer

Hermes 插件生态双向工具箱：**一键安装** + **一键发布**。

- `hermes-plugin-install` — 从 GitHub 批量装 plugin 包内所有 skill（官方只支持单 skill）
- `hermes-plugin-publish` — 把本地 skill 一键打包 + 发布到 GitHub（自动密钥扫描、生成标准 plugin 结构）

---

## 安装（用户侧，一次性）

```bash
# 1. 装这个 plugin
hermes skills install junagent/hermes-plugin-installer/hermes-plugin-install --yes

# 2. 把命令加入 PATH（二选一）
ln -s ~/.hermes/skills/hermes-plugin-install/scripts/hermes-plugin-install ~/bin/hermes-plugin-install
ln -s ~/.hermes/skills/hermes-plugin-install/scripts/hermes-plugin-publish ~/bin/hermes-plugin-publish
# 或：export PATH="$HOME/.hermes/skills/hermes-plugin-install/scripts:$PATH"
```

wrapper 基于自身位置自动定位 `.py`，装到标准 Windows 路径（`~/bin` 或 `~/.hermes/skills/`）后任意目录可用。
**注意**：不要在 MSYS 虚拟路径（`/c/...` 临时目录）下直接执行脚本。

## 用法

```bash
# 安装 plugin 包（批量装所有 skill）
hermes-plugin-install junagent/hermes-quant-plugin --yes --force

# 发布本地 skill 到 GitHub
hermes-plugin-publish software-development/windows-python-env --yes
hermes-plugin-publish investment/xueqiu --repo junagent/my-xueqiu
```

`hermes-plugin-publish` 会：扫描密钥 → 生成 plugin.json/marketplace.json/README → git init → `gh repo create` + push。

## 安全说明

官方 `hermes skills install` 会自动 quarantine + 安全扫描。若 skill 的 references 提及
`pip install`/代理/`127.0.0.1:7890` 等字样，可能触发 **BLOCKED** verdict。加 `--force` 知情强装即可。
`hermes-plugin-publish` 发布前会扫描 `references/`/`scripts/` 中的真实密钥（api_key/token/password），
命中占位符（`sk-xxx`/`你的密码` 等）会放行，命中真实凭据会拦截并要求确认。
