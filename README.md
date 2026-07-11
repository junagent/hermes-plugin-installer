# Hermes Plugin Installer

Hermes 多技能插件一键安装命令。从 GitHub 仓库批量安装 plugin 包内的所有 skill。

官方 `hermes skills install` 每次只能装**一个** skill（需指定 `owner/repo/skills/name`）。
但一个 plugin 仓库通常打包多个 skill。本工具读仓库的 `marketplace.json`（或扫描 `skills/` 目录），
批量调用官方命令装完全部 skill，**复用官方的安全扫描/quarantine 机制**。

本包同时提供 **`hermes-plugin-publish`**：把本地 skill 一键打包成标准 plugin 结构并发布到 GitHub，
含发布前密钥扫描。二者构成「装/发双向」生态闭环。

---

## 安装（用户侧，一次性）

```bash
# 1. 装这个 plugin
hermes skills install junagent/hermes-plugin-installer/hermes-plugin-install --yes

# 2. 一键软链命令到 ~/bin（免手动 ln）
hermes-plugin-install --self-setup

# 3. 验证
hermes-plugin-install --help
hermes-plugin-publish --help
```

`--self-setup` 会自动把 `hermes-plugin-install` 和 `hermes-plugin-publish` 软链到 `~/bin`（Windows 下若软链权限不足则回退为复制）。
确保 `~/bin` 在 PATH 中（本机已默认包含 `C:\Users\16400\bin`）。

wrapper 基于自身位置自动定位 `.py`，装到标准 Windows 路径（`~/bin` 或 `~/.hermes/skills/`）后任意目录可用。
**注意**：不要在 MSYS 虚拟路径（`/c/...` 临时目录）下直接执行脚本。

## 用法

```bash
# 安装 plugin 包（批量装所有 skill）
hermes-plugin-install junagent/hermes-quant-plugin --yes --force

# 发布本地 skill 到 GitHub
hermes-plugin-publish software-development/windows-python-env --yes

# 给当前用户一键软链命令（装完 installer 后）
hermes-plugin-install --self-setup
```

## 跨平台兼容

本 plugin 是 Agent Skills 开放标准兼容包，可被 Hermes / Claude Code / Cursor / OpenClaw / Stitch 加载。
但 `hermes-plugin-install` 命令本身依赖 `hermes` CLI（仅 Hermes Agent 提供），其他 Agent 装后仅作文档参考。

## License

MIT © junagent
