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

# Hermes Plugin Install — 多技能插件一键安装

## 这是什么

官方 `hermes skills install` 每次只能装**一个** skill（需指定 `owner/repo/skills/name` 路径）。
但一个 plugin 仓库通常打包**多个** skill。本工具读仓库的 `marketplace.json`（或扫描 `skills/` 目录），批量调用官方命令装完全部 skill，**复用官方的安全扫描/quarantine 机制**。

## 安装步骤（用户侧，一次性）

工具文件位于本 skill 的 `scripts/` 目录：

```
skills/hermes-plugin-install/scripts/
├── hermes-plugin-install        # bash wrapper（相对定位，任意路径可用）
└── hermes_plugin_install.py     # 主逻辑
```

把它软链或复制到你的 PATH（如 `~/bin`）：

```bash
# 假设本 skill 装在 ~/.hermes/skills/hermes-plugin-install/
ln -s ~/.hermes/skills/hermes-plugin-install/scripts/hermes-plugin-install ~/bin/hermes-plugin-install
chmod +x ~/.hermes/skills/hermes-plugin-install/scripts/hermes-plugin-install
```

或将 scripts 目录加入 PATH。wrapper 基于自身位置自动定位 `.py`，装到标准 Windows 路径
（`~/bin` 或 `~/.hermes/skills/`）后任意目录可用。
**注意**：不要在 MSYS 虚拟路径（`/c/...` 临时目录）下直接执行脚本。

## 用法

```bash
hermes-plugin-install junagent/hermes-quant-plugin            # 交互确认
hermes-plugin-install junagent/hermes-quant-plugin --yes     # 跳过确认
hermes-plugin-install junagent/hermes-quant-plugin --force   # 安全扫描 BLOCKED 时强装
hermes-plugin-install https://github.com/junagent/hermes-quant-plugin.git
```

## 工作原理

1. `git clone --depth 1` 仓库到临时目录
2. 读 `marketplace.json` 的 `skills[]`（或扫描 `skills/` 目录）发现所有 skill
3. 循环调用官方 `hermes skills install <owner/repo/skills/name> --yes [--force]`
4. 汇总结果（成功/失败数）

## 安全说明

官方 `hermes skills install` 会自动 quarantine + 安全扫描。若 skill 的 references 提及
`pip install`/代理/`127.0.0.1:7890` 等字样，可能触发 **BLOCKED** verdict。
这是安全机制正常工作——加 `--force` 知情强装即可。

## 示例

```bash
# 安装量化全家桶（9 个 skill 一次到位）
hermes-plugin-install junagent/hermes-quant-plugin --yes --force
```
