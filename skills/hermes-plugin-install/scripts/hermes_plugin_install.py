#!/usr/bin/env python3
"""
hermes-plugin-install — Install a multi-skill plugin repository into Hermes Agent.

Usage:
    python hermes_plugin_install.py <owner/repo> [--yes]

Reads the repo's marketplace.json (or scans skills/ directory) and installs
every skill via the official `hermes skills install` command, which handles
quarantine + security scan automatically.

This fills the gap that `hermes skills install` only installs ONE skill at a
time — a plugin repo bundles many skills and needs batch install.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile


def run(cmd, check=True):
    print(f"  $ {' '.join(cmd)}")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.stdout:
        for line in r.stdout.splitlines():
            print(f"    {line}")
    if r.stderr:
        for line in r.stderr.splitlines():
            print(f"    [err] {line}")
    if check and r.returncode != 0:
        raise SystemExit(f"Command failed: {' '.join(cmd)}")
    return r


def clone_repo(repo: str, dest: str):
    url = f"https://github.com/{repo}.git"
    print(f"[*] Cloning {url}")
    run(["git", "clone", "--depth", "1", url, dest], check=False)
    if not os.path.isdir(os.path.join(dest, ".git")):
        raise SystemExit(f"Failed to clone {url}")


def discover_skills(repo_dir: str):
    """Return list of skill paths relative to repo root."""
    skills = []
    # 1. marketplace.json with explicit skills list
    mp = os.path.join(repo_dir, "marketplace.json")
    if os.path.isfile(mp):
        try:
            data = json.load(open(mp, encoding="utf-8"))
            for sk in data.get("skills", []):
                # skills may be listed by name; resolve to path
                p = os.path.join(repo_dir, "skills", sk)
                if os.path.isdir(p):
                    skills.append(os.path.relpath(p, repo_dir).replace("\\", "/"))
            if skills:
                return skills
        except Exception as e:
            print(f"    [warn] parse marketplace.json failed: {e}")
    # 2. scan skills/ directory for SKILL.md
    skills_dir = os.path.join(repo_dir, "skills")
    if os.path.isdir(skills_dir):
        for name in sorted(os.listdir(skills_dir)):
            p = os.path.join(skills_dir, name)
            if os.path.isdir(p) and os.path.isfile(os.path.join(p, "SKILL.md")):
                skills.append(f"skills/{name}")
    return skills


def main():
    ap = argparse.ArgumentParser(description="Install a multi-skill Hermes plugin from GitHub")
    ap.add_argument("repo", help="owner/repo (e.g. junagent/hermes-quant-plugin)")
    ap.add_argument("--yes", "-y", action="store_true", help="Skip confirmation")
    ap.add_argument("--force", action="store_true",
                    help="Install despite blocked security scan verdict")
    args = ap.parse_args()

    repo = args.repo
    if repo.startswith("http"):
        # extract owner/repo from URL
        repo = repo.rstrip("/").split("github.com/")[-1].replace(".git", "")

    tmp = tempfile.mkdtemp(prefix="hermes-plugin-")
    try:
        clone_repo(repo, tmp)
        skills = discover_skills(tmp)
        if not skills:
            raise SystemExit(f"No skills found in {repo}")
        print(f"\n[*] Found {len(skills)} skill(s) in {repo}:")
        for s in skills:
            print(f"    - {s}")

        if not args.yes:
            ans = input(f"\nInstall all {len(skills)} skills? [y/N] ").strip().lower()
            if ans not in ("y", "yes"):
                print("Aborted.")
                return

        print(f"\n[*] Installing {len(skills)} skill(s) via `hermes skills install`...\n")
        ok, fail = 0, 0
        for s in skills:
            identifier = f"{repo}/{s}"
            print(f"[>] {identifier}")
            cmd = ["hermes", "skills", "install", identifier, "--yes"]
            if args.force:
                cmd.append("--force")
            r = run(cmd, check=False)
            if r.returncode == 0:
                ok += 1
            else:
                fail += 1
                print(f"    [FAIL] {identifier}")

        print(f"\n[✓] Done. Installed: {ok}, Failed: {fail}")
        if fail:
            sys.exit(1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
