#!/usr/bin/env python3
"""Give a pmin program everything it needs to be installed with one command.

    python3 scripts/new-program.py ../myprog --name myprog [--family min|pmin|smin]
                                   [--files "emacs/myprog.el"] [--targets "linux/amd64 ..."] [--force]

--family says whose program it is, and so its repository's name:

  min   shared by Peppermint and Spearmint     min-NAME
  pmin  Peppermint's own (commercial use)      pmin-NAME
  smin  Spearmint's own (personal workflow)    smin-NAME

A smin program gets the GNU GPL v3 licence; the others Apache 2.0.

The command keeps the short name: --name vault --family smin makes the
repository and module smin-vault, with the command vault. Without
--family the repository is called NAME, as before.

For a new program (no go.mod in the folder) it also writes go.mod, a
cmd/NAME/main.go that already answers `install` and `uninstall`, a README
with the standard Install section, a LICENSE, CI and pmin.json (the catalogue entry). For an existing one it
adds what is missing and prints what to add by hand:

  scripts/dist.sh               the shared build script (always kept identical)
  install.sh                    downloads, checks and installs the latest release
  Makefile                      build, test, install, uninstall, dist
  .github/workflows/release.yml a tag builds and publishes a release
  .github/workflows/bump.yml    each day, a pull request for newer pmin libraries
  .github/workflows/ci.yml      the shared CI (new programs only)

It never overwrites a file without --force, except scripts/dist.sh, which
must match the template. Check a program afterwards with
scripts/check-program.py.
"""
import argparse, json, os, re, shutil, stat, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, "..", "templates", "program")
DEFAULT_TARGETS = "linux/amd64 linux/arm64 darwin/amd64 darwin/arm64"

MAIN = '''// Command {name} is {kind}.
package main

import (
	"fmt"
	"os"

	"github.com/CurtisD4q/min-base/selfinstall"
)

// Version is set from the release tag by scripts/dist.sh.
var Version = "0.0.0-dev"

func main() {{
	// `{name} install` puts this program on the PATH; `{name} uninstall` takes it off.
	if ok, code := selfinstall.Handle(selfinstall.Program{{Name: "{name}", Files: {files}}}, os.Args[1:], os.Stdout, os.Stderr); ok {{
		os.Exit(code)
	}}
	fmt.Println("{name}", Version)
}}
'''

CI = '''name: ci
on:
  push:
  pull_request:
jobs:
  go:
    uses: CurtisD4q/pmin/.github/workflows/go.yml@v1
    secrets: inherit
'''


# What each family's programs are, for the comment at the top of main.go.
FAMILIES = {
    "min": "a shared program (min): Peppermint and Spearmint both use it",
    "pmin": "a Peppermint program (pmin)",
    "smin": "a Spearmint program (smin)",
}


def pmin_json(repo, family):
    """The catalogue entry. A new program requires min-base (for install);
    the layering check says what else to list as it imports libraries."""
    meta = {"name": repo, "module": "github.com/CurtisD4q/" + repo}
    if family:
        meta["family"] = family
    meta.update({"tier": "program", "summary": "What it does, in a sentence", "audience": "user", "requires": ["min-base"], "status": "v0"})
    return json.dumps(meta, indent=2) + "\n"


def fill(text, name, files, targets, repo=None):
    # @REPO@ is the repository (family-NAME), @NAME@ the command.
    return text.replace("@REPO@", repo or name).replace("@NAME@", name).replace("@FILES@", files).replace("@TARGETS@", targets)


def write(path, text, force, mode=0o644, note=None):
    if os.path.exists(path) and not force:
        print(f"kept      {path}" + (f"  ({note})" if note else ""))
        return False
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, mode)
    print(f"wrote     {path}")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("dir")
    ap.add_argument("--name", required=True, help="the command's name")
    ap.add_argument("--family", choices=sorted(FAMILIES), help="whose program it is: min (shared), pmin (Peppermint) or smin (Spearmint)")
    ap.add_argument("--files", default="", help="files to ship and install beside the program")
    ap.add_argument("--targets", default="", help="GOOS/GOARCH pairs; default Linux and macOS on amd64 and arm64")
    ap.add_argument("--force", action="store_true", help="replace files that are already there")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z][a-z0-9-]*", a.name):
        sys.exit("the name must be lower-case letters, digits and -")
    # The repository is family-NAME; the command is NAME without the prefix.
    repo = a.name
    if a.family:
        prefix = a.family + "-"
        a.name = a.name[len(prefix):] if a.name.startswith(prefix) else a.name
        repo = prefix + a.name
        if not a.name:
            sys.exit("give the program a name after the family prefix")
    d = a.dir
    tpl = lambda f: open(os.path.join(TPL, f)).read()
    new = not os.path.exists(os.path.join(d, "go.mod"))
    os.makedirs(d, exist_ok=True)

    dist = os.path.join(d, "scripts", "dist.sh")
    os.makedirs(os.path.dirname(dist), exist_ok=True)
    shutil.copyfile(os.path.join(TPL, "dist.sh"), dist)
    os.chmod(dist, 0o755)
    print(f"wrote     {dist}")
    write(os.path.join(d, "install.sh"), fill(tpl("install.sh"), a.name, a.files, a.targets, repo), True, 0o755)
    targets_line = a.targets or DEFAULT_TARGETS
    mk = fill(tpl("Makefile"), a.name, a.files, a.targets).replace(
        "TARGETS ?= " + DEFAULT_TARGETS, "TARGETS ?= " + targets_line)
    if not write(os.path.join(d, "Makefile"), mk, a.force, note="add build, test, install, uninstall and dist from templates/program/Makefile"):
        pass
    write(os.path.join(d, ".github", "workflows", "release.yml"), fill(tpl("release.yml"), a.name, a.files, a.targets), a.force)
    write(os.path.join(d, ".github", "workflows", "bump.yml"), tpl("bump.yml"), a.force)

    readme = fill(tpl("README-install.md"), a.name, a.files, a.targets, repo)
    if new:
        files_go = "nil" if not a.files else "[]string{" + ", ".join(f'"{f}"' for f in a.files.split()) + "}"
        write(os.path.join(d, "go.mod"), f"module github.com/CurtisD4q/{repo}\n\ngo 1.21\n", a.force)
        write(os.path.join(d, "cmd", a.name, "main.go"), MAIN.format(name=a.name, files=files_go, kind=FAMILIES.get(a.family, "a Mint program")), a.force)
        write(os.path.join(d, "README.md"), f"# {repo}\n\nWhat {a.name} does, in a sentence.\n\n{readme}", a.force)
        write(os.path.join(d, "pmin.json"), pmin_json(repo, a.family), a.force)
        # Spearmint's programs are GNU GPL v3; the others Apache 2.0, as pmin.
        lic = os.path.join(TPL, "LICENSE-GPL-3.0") if a.family == "smin" else os.path.join(HERE, "..", "LICENSE")
        write(os.path.join(d, "LICENSE"), open(lic).read(), a.force)
        write(os.path.join(d, ".github", "workflows", "ci.yml"), CI, a.force)
        print(f"\nNext: cd {d} && GOPRIVATE='github.com/CurtisD4q/*' go mod tidy && make install")
        if a.family == "smin":
            print("A Spearmint program uses the shared min- libraries and Spearmint's own smin- ones, never Peppermint's pmin-.")
        elif a.family == "min":
            print("A shared program uses only min- libraries; each family plugs its own parts in from outside (see pmin-apps).")
    else:
        print("\nBy hand, if not done already:")
        print(f"  1. In cmd/{a.name}/main.go, first thing in main():")
        print(f'       if ok, code := selfinstall.Handle(selfinstall.Program{{Name: "{a.name}", Files: ...}}, os.Args[1:], os.Stdout, os.Stderr); ok {{ os.Exit(code) }}')
        print("  2. Put this Install section in README.md (from templates/program/README-install.md):\n")
        print("     " + readme.replace("\n", "\n     "))
    print("Then: python3 scripts/check-program.py", d)


if __name__ == "__main__":
    main()
