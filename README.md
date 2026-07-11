# Hermes Plugin Installer

Hermes 多技能插件一键安装命令。从 GitHub 仓库批量安装 plugin 包内的所有 skill。

官方 `hermes skills install` 每次只能装**一个** skill（需指定 `owner/repo/skills/name`）。
但一个 plugin 仓库通常打包多个 skill。本工具读仓库的 `marketplace.json`（或扫描 `skills/` 目录），
批量调用官方命令装完全部 skill，**复用官方的安全扫描/quarantine 机制**。

---

## 安装（用户侧，一次性）

```bash
# 1. 装这个 plugin（会装到 ~/.hermes/skills/hermes-plugin-install/）
hermes skills install junagent/hermes-plugin-installer/hermes-plugin-install --yes

# 2. 把命令加入 PATH（二选一）
# 方式 A：软链
ln -s ~/.hermes/skills/hermes-plugin-install/scripts/hermes-plugin-install ~/bin/hermes-plugin-install
# 方式 B：把 scripts 目录加进 PATH
export PATH="$HOME/.hermes/skills/hermes-plugin-install/scripts:$PATH"
```

wrapper 基于自身位置自动定位 `.py`，装到标准 Windows 路径（`~/bin` 或 `~/.hermes/skills/`）后任意目录可用。
**注意**：不要在 MSYS 虚拟路径（`/c/...` 临时目录）下直接执行脚本——请在装到 PATH 后从任意普通目录调用。

## 用法

```bash
hermes-plugin-install junagent/hermes-quant-plugin            # 交互确认
hermes-plugin-install junagent/hermes-quant-plugin --yes     # 跳过确认
hermes-plugin-install junagent/hermes-quant-plugin --force   # 安全扫描 BLOCKED 时强装
```

## 跨平台兼容

本 plugin 是 Agent Skills 开放标准兼容包，可被 Hermes / Claude Code / Cursor / OpenClaw / Stitch 加载。
但 `hermes-plugin-install` 命令本身依赖 `hermes` CLI（仅 Hermes Agent 提供），其他 Agent 装后仅作文档参考。

## License

MIT © junagent
