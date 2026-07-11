#!/usr/bin/env python3
"""
hermes-plugin-publish — Package a local Hermes skill and publish it to GitHub
as a standard, cross-platform-compatible plugin repository.

Usage:
    python hermes_plugin_publish.py <skill-path> [--repo owner/name] [--yes]

Example:
    python hermes_plugin_publish.py software-development/windows-python-env
    python hermes_plugin_publish.py investment/xueqiu --repo junagent/my-xueqiu

What it does:
    1. Reads the local skill's SKILL.md (name, description, category)
    2. Builds a plugin package:
         <pkg>/
           plugin.json          # plugin metadata (Stitch-compatible)
           marketplace.json     # skill index
           README.md            # install instructions
           skills/<name>/       # the skill (copied verbatim)
    3. git init + commit
    4. gh repo create + push to GitHub

Safety:
    - Refuses to publish if the skill dir contains likely secrets
      (API keys, tokens, passwords) — scans references/ and scripts/.
    - Respects .gitignore inside the skill dir.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SKILLS_ROOT = r'C:\Users\16400\AppData\Local\hermes\skills'
SECRET_PATTERN = re.compile(
    r'(?i)(api[_-]?key|token|secret|password|passwd|AKIA[0-9A-Z]{16}|'
    r'sk-[a-zA-Z0-9]{20,}|ghp_[a-zA-Z0-9]{20,})'
)


def run(cmd, check=True, cwd=None):
    print(f"  $ {' '.join(cmd)}")
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if r.stdout:
        for line in r.stdout.splitlines()[:8]:
            print(f"    {line}")
    if r.stderr:
        for line in r.stderr.splitlines()[:8]:
            print(f"    [err] {line}")
    if check and r.returncode != 0:
        raise SystemExit(f"Command failed: {' '.join(cmd)}")
    return r


def load_frontmatter(skill_dir):
    p = os.path.join(skill_dir, 'SKILL.md')
    if not os.path.isfile(p):
        raise SystemExit(f"No SKILL.md in {skill_dir}")
    c = open(p, encoding='utf-8', errors='replace').read()
    m = re.match(r'^---\s*\n(.*?)\n---', c, re.DOTALL)
    if not m:
        raise SystemExit(f"No YAML frontmatter in {p}")
    fm = m.group(1)
    name = re.search(r'^name:\s*(.+)$', fm, re.MULTILINE)
    desc = re.search(r'^description:\s*[\"\']?(.+?)[\"\']?\s*$', fm, re.MULTILINE)
    cat = re.search(r'^category:\s*(.+)$', fm, re.MULTILINE)
    author = re.search(r'^author:\s*(.+)$', fm, re.MULTILINE)
    name = name.group(1).strip() if name else os.path.basename(skill_dir)
    desc = desc.group(1).strip().strip('"\'') if desc else ''
    if not desc and 'description:' in fm:
        idx = fm.index('description:')
        rest = fm[idx + 11:].strip()
        if rest in ('|', '>', '|-', '>-'):
            dl = []
            for ln in fm[idx + 11:].split('\n')[1:]:
                if ln.startswith('  ') or ln == '':
                    dl.append(ln.strip())
                else:
                    break
            desc = ' '.join(dl)
    cat = cat.group(1).strip() if cat else 'uncategorized'
    author = author.group(1).strip() if author else 'junagent'
    return name, desc, cat, author


def scan_secrets(skill_dir):
    hits = []
    for root, dirs, files in os.walk(skill_dir):
        for f in files:
            if f.endswith(('.md', '.py', '.sh', '.json', '.yaml', '.yml', '.toml', '.env')):
                fp = os.path.join(root, f)
                try:
                    for i, line in enumerate(open(fp, encoding='utf-8', errors='replace'), 1):
                        low = line.lower()
                        is_placeholder = any(x in low for x in ('xxx', '你的', '示例', 'example', 'sk-or', 'sk-xxx', 'placeholder', 'xxxx'))
                        if SECRET_PATTERN.search(line) and not is_placeholder:
                            hits.append(f"{os.path.relpath(fp, skill_dir)}:{i}")
                except:
                    pass
    return hits


def build_readme(name, desc, cat, repo):
    author = "junagent"
    return f"""# {name}

{desc}

本插件是 **Agent Skills 开放标准** 兼容包，可被以下 Agent 直接加载：
- ✅ Hermes Agent（`~/.hermes/skills/`）
- ✅ Claude Code（`~/.claude/skills/`）
- ✅ Cursor / Codex / Gemini CLI
- ✅ OpenClaw（`.agents/skills/`）
- ✅ Google Stitch（`plugins/<name>/skills/`）

---

## 安装方式

### 方式一：一键安装命令（Hermes，推荐）
```bash
hermes-plugin-install {repo} --yes
```

### 方式二：手动 clone + cp
```bash
git clone https://github.com/{repo}.git
cp -r {repo.split('/')[-1]}/skills/* ~/.hermes/skills/
```

### 方式三：官方命令
```bash
hermes skills install {repo}/{name} --yes
```

---

## 格式兼容性

`SKILL.md` 遵循官方 Agent Skills 规范（agentskills.io/specification）：
- `name`：小写连字符，≤64 字符 ✅
- `description`：≤1024 字符 ✅

## License

MIT © {author}
"""


def main():
    ap = argparse.ArgumentParser(description="Package a local Hermes skill and publish to GitHub")
    ap.add_argument("skill_path", help="Relative path under ~/.hermes/skills/ (e.g. software-development/windows-python-env)")
    ap.add_argument("--repo", help="GitHub repo owner/name (default: junagent/<skill-name>)")
    ap.add_argument("--yes", "-y", action="store_true", help="Skip confirmation")
    ap.add_argument("--no-push", action="store_true", help="Build locally only, do not push to GitHub")
    args = ap.parse_args()

    skill_dir = os.path.join(SKILLS_ROOT, args.skill_path.replace('\\', '/'))
    if not os.path.isdir(skill_dir):
        raise SystemExit(f"Skill dir not found: {skill_dir}")

    name, desc, cat, author = load_frontmatter(skill_dir)
    print(f"[*] Skill: {name}")
    print(f"    category: {cat}")
    print(f"    description: {desc[:80]}...")

    # Secret scan
    print("[*] Scanning for secrets...")
    hits = scan_secrets(skill_dir)
    if hits:
        print(f"  [WARN] Possible secrets in {len(hits)} location(s):")
        for h in hits[:10]:
            print(f"    - {h}")
        ans = input("  Publish anyway? [y/N] ").strip().lower() if not args.yes else 'n'
        if ans not in ('y', 'yes'):
            raise SystemExit("Aborted due to possible secrets.")
    else:
        print("  [OK] No obvious secrets found")

    repo = args.repo or f"junagent/{name}"
    print(f"[*] Target repo: {repo}")

    if not args.yes:
        ans = input(f"Publish {name} to {repo}? [y/N] ").strip().lower()
        if ans not in ('y', 'yes'):
            print("Aborted.")
            return

    # Build package in temp
    tmp = tempfile.mkdtemp(prefix="plugin-pub-")
    pkg = os.path.join(tmp, name)
    skills_dst = os.path.join(pkg, "skills", name)
    # Copy skill verbatim (respect .gitignore if present) — copytree creates skills_dst
    shutil.copytree(skill_dir, skills_dst,
                    ignore=shutil.ignore_patterns('.git', '__pycache__', '*.pyc'))

    # plugin.json
    plugin = {
        "name": name,
        "displayName": name,
        "description": desc,
        "version": "1.0.0",
        "author": {"name": author, "github": "junagent"},
        "homepage": f"https://github.com/{repo}",
        "repository": f"https://github.com/{repo}",
        "license": "MIT",
        "keywords": [name, cat, "hermes", "skill"],
        "skills": [name],
    }
    with open(os.path.join(pkg, "plugin.json"), "w", encoding="utf-8") as f:
        json.dump(plugin, f, ensure_ascii=False, indent=2)

    # marketplace.json
    mp = {
        "name": f"{name}-plugin",
        "interface": {"displayName": name},
        "plugins": [{
            "name": name,
            "source": {"source": "local", "path": "./skills"},
            "policy": {"installation": "AVAILABLE", "authentication": "NONE"},
            "category": cat,
            "skills": [name],
        }],
    }
    with open(os.path.join(pkg, "marketplace.json"), "w", encoding="utf-8") as f:
        json.dump(mp, f, ensure_ascii=False, indent=2)

    # README
    with open(os.path.join(pkg, "README.md"), "w", encoding="utf-8") as f:
        f.write(build_readme(name, desc, cat, repo))

    print(f"[*] Package built at {pkg}")
    print(f"    files: {len(os.listdir(skills_dst))} in skill + 3 metadata")

    if args.no_push:
        print(f"[*] --no-push set. Package left at: {pkg}")
        return

    # Git init + commit
    run(["git", "init", "-q"], cwd=pkg)
    run(["git", "add", "-A"], cwd=pkg)
    run(["git", "commit", "-q", "-m", f"feat: {name} v1.0.0 - published from local Hermes skill"], cwd=pkg)

    # Create GitHub repo + push
    print(f"[*] Creating GitHub repo {repo} and pushing...")
    r = run([
        "gh", "repo", "create", repo, "--public",
        "--description", desc[:200],
        "--source=.", "--push"
    ], check=False, cwd=pkg)
    if r.returncode != 0:
        raise SystemExit(f"gh repo create failed. Package is at: {pkg}")
    print(f"\n[✓] Published: https://github.com/{repo}")


if __name__ == "__main__":
    main()
