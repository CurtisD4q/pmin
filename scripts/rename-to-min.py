#!/usr/bin/env python3
"""Rename the shared libraries from pmin-* to min-*.

The foundation, the function modules, the engines and pmin-wrap are shared
by Peppermint and Spearmint, so they move to the min- prefix. Peppermint's
own repositories (pmin, pmin-hub, pmin-diskmap, pmin-industries) keep
their names, and only their imports change.

Run from the folder holding the clones. In every repository it:

- changes github.com/CurtisD4q/pmin-<name> to github.com/CurtisD4q/min-<name>
  in every text file (go.mod module lines, imports, links, workflows), the
  vendored copies included;
- moves vendor/github.com/CurtisD4q/pmin-<name> to .../min-<name>;
- drops go.sum lines for the renamed modules: their hashes cover the old
  path, so the next "go get" or bump writes fresh ones;
- changes the bare name pmin-<name> to min-<name> where it is a name: in
  Markdown, JSON, YAML, Python, shell, Emacs Lisp and Go comments.

It leaves Go string literals alone apart from module paths. The names people
see (MINT_* variables, folders such as ~/.config/mint-interfaces, commands
such as mint-hub) are changed by hand in their own commits, each with a
fallback to the old name. It never touches mint-clock, mint-since,
mint-strata, mint-wrap-legacy or the earlier rename-modules.py, and it does
not commit.

usage: python3 pmin/scripts/rename-to-min.py [--root DIR] [--dry-run]
"""
import argparse
import os
import re
import shutil

NAMES = ["base", "sys", "kit", "tools", "contracts",
         "atlas", "lens", "quill", "conduit", "loom", "forge", "pulse", "engine",
         "depot", "warden", "lookout", "bridge", "courier", "ledger", "hearth",
         "formats", "help", "jobhealth", "media", "netfilter", "scan", "serial",
         "wrap"]
KEEP = ["pmin", "pmin-hub", "pmin-diskmap", "pmin-industries", "cairn", "jobwatch", "susynth"]
REPOS = ["pmin-" + n for n in NAMES] + KEEP
TEXT = {".go", ".mod", ".md", ".yml", ".yaml", ".el", ".py", ".sh", ".json", ".txt",
        ".toml", ".ps1", ".tmpl", ".conf"}
TEXT_NAMES = {"Makefile", ".gitignore", "modules.txt"}
SKIP = {"rename-modules.py", "rename-to-min.py"}
ALT = "|".join(sorted(NAMES, key=len, reverse=True))

# github.com/CurtisD4q/pmin-kit, not pmin-hub or pmin-industries.
MODULE = re.compile(r"(github\.com/CurtisD4q/)pmin-(" + ALT + r")(?![\w-])")
# A bare name: not after / . ~ or a word, not before / - or a word.
BARE = re.compile(r"(?<![\w/.~-])pmin-(" + ALT + r")(?![\w/-])")
# /path/to/pmin-kit in setup instructions is a clone, so it is renamed too.
CLONE = re.compile(r"(/path/to/)pmin-(" + ALT + r")(?![\w-])")
SUM = re.compile(r"^github\.com/CurtisD4q/pmin-(" + ALT + r")(/v\d+)? ")
COMMENT = re.compile(r"^(\s*//.*)$", re.M)


def folder(root, repo):
    """A repository's clone: under its new name if renamed, else the old."""
    new = os.path.join(root, repo.replace("pmin-", "min-", 1)) if repo[5:] in NAMES else None
    return new if new and os.path.isdir(new) else os.path.join(root, repo)


def rename_text(path, text):
    base = os.path.basename(path)
    if base == "go.sum":
        return "".join(l for l in text.splitlines(True) if not SUM.match(l))
    out = MODULE.sub(r"\1min-\2", text)
    ext = os.path.splitext(path)[1]
    if os.sep + "vendor" + os.sep in path:
        return out
    if ext == ".go":
        return COMMENT.sub(lambda m: BARE.sub(r"min-\1", m.group(1)), out)
    if ext in {".md", ".json", ".yml", ".yaml", ".py", ".sh", ".el", ".txt", ".toml"} or base == "Makefile":
        out = CLONE.sub(r"\1min-\2", out)
        out = BARE.sub(r"min-\1", out)
    return out


def move_vendor(top, dry):
    vd = os.path.join(top, "vendor", "github.com", "CurtisD4q")
    if not os.path.isdir(vd):
        return
    for name in sorted(os.listdir(vd)):
        if name.startswith("pmin-") and name[5:] in NAMES:
            print(f"  vendor: {name} -> min-{name[5:]}")
            if not dry:
                shutil.move(os.path.join(vd, name), os.path.join(vd, "min-" + name[5:]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    total = 0
    for repo in REPOS:
        top = folder(a.root, repo)
        if not os.path.isdir(top):
            print("missing:", repo)
            continue
        changed = 0
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            for f in filenames:
                if f in SKIP:
                    continue
                if os.path.splitext(f)[1] not in TEXT and f not in TEXT_NAMES and f != "go.sum":
                    continue
                p = os.path.join(dirpath, f)
                try:
                    text = open(p, encoding="utf-8").read()
                except UnicodeDecodeError:
                    continue
                new = rename_text(p, text)
                if new != text:
                    changed += 1
                    if not a.dry_run:
                        with open(p, "w", encoding="utf-8") as w:
                            w.write(new)
        move_vendor(top, a.dry_run)
        total += changed
        print(f"{repo}: {changed} files")
    print("total:", total, "(dry run)" if a.dry_run else "")


if __name__ == "__main__":
    main()
