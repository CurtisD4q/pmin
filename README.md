# pmin (peppermint)

Peppermint builds terminal programs that make expert system work safe and understandable: every action is explained in plain words, previewed, agreed to and recorded, in one self-contained program, on Linux. This is the work enterprise GUI software is bought for, done where the work already happens.

A pmin program is one that:

- **explains itself**: each choice in plain words, with the exact command it will run on screen;
- **makes mistakes hard**: a change is previewed, agreed to and recorded before it runs, and what must not be touched is refused;
- **carries the context**: what one step finds goes to the next, without retyping;
- **needs nothing around it**: one program, no daemon, no database, one command to install.

Windows, tabs, the mouse and pictures are means to that, not the aim: they are added where they make the work clearer. The screens library has them now: pages that stay open like tabs, a pane zoomed or floating, the mouse, work carrying on in the background, a second program opened beside the first, charts, Markdown text, and the open pages remembered between runs ([min-kit](https://github.com/CurtisD4q/min-kit)).

This repository holds no library code. It holds the map: which repository does what, and how to add to them.

## See it

Two programs built from these libraries. Both install with one command and are public.

**[cairn](https://github.com/CurtisD4q/cairn): a workbench for security testing.** A case says what may be tested. A scan aimed outside that scope is refused before anything is sent, and the case's log keeps the refusal beside the runs that were allowed.

| Refused: the address is outside the case's scope | The record: the refusal, a run in scope, three read-only checks |
| --- | --- |
| ![A port scan at an address outside the scope is refused before nmap starts](https://raw.githubusercontent.com/CurtisD4q/cairn/main/screenshots/refused.png) | ![The audit log lists the refused run, a run in scope and three checks, each with its time and result](https://raw.githubusercontent.com/CurtisD4q/cairn/main/screenshots/auditlog.png) |

**[susynth](https://github.com/CurtisD4q/susynth): an instrument for live-coding music.** Nothing like an administration tool, and built on the same screens: an editor, tracks, a piano roll and a mixing desk, redrawn as the music plays.

![susynth playing: the editor, the tracks and the transport](https://raw.githubusercontent.com/CurtisD4q/susynth/main/screenshots/play.png)

[jobwatch](https://github.com/CurtisD4q/jobwatch), which watches backup and sync jobs, is the third.

## Where it runs

- **Linux is the target.** Everything is written for it and tested on it, including under WSL.
- **macOS is untested.** The programs are built for it and CI checks that they still compile, but nothing is run there. The parts that read the system or drive it (processes, services, packages, the firewall) use Linux's own tools and files, so expect those to do little on a Mac.
- **Windows** is reached through WSL.

## What the guardrails cover

Every change a pmin program makes goes through one executor: it is described in plain words, previewed when it can be, agreed to by the person, run without a shell, and recorded. A change that cannot be recorded is refused, and the record is written before the change runs. An industry framework can add rules to that, and can never loosen one.

That makes a pmin program the safe, recorded way to do the work. It does not make it the only way:

- **A shell beside the program is not covered.** The guardrails stop mistakes made inside pmin. They do not stop a person who opens a terminal and types the command. An organisation that needs that closed uses its own controls for it (sudo rules, restricted shells, system auditing), with pmin as the tool people are given.
- **The record covers what was done through pmin**, not everything done on the machine. It is a file the person can read and, with enough access, change. It is tamper-evident: each line carries the hash of the line before it, so a changed or removed line is found and named (`prog audit verify`), and the record can be exported as CSV or syslog lines. The chain cannot by itself show the newest lines being cut off or the whole file being rewritten; keeping the last hash somewhere else (`prog audit head`) closes that.
- **Rules are compiled in.** A framework is Go code in `pmin-industries`, so its rules hold for the programs built with it. A person's own additions today are the variables a framework defines.

Names say who a repository is for. `min-` is the core foundation, and anything Peppermint uses now that Spearmint could use later: the foundation, the function modules, the engines, wrap, and the shared programs `min-hub` and `min-diskmap`. `pmin-` is only what makes sense solely for commercial and enterprise use: this map, `pmin-industries` (the twelve frameworks) and `pmin-apps` (Peppermint's builds of the shared programs, `pmin-hub` and `pmin-dm`, with those frameworks plugged in). `smin-` is only what makes sense solely for Spearmint. A `min-` repository never requires a `pmin-` or `smin-` one: the shared programs know no family's frameworks, and each family plugs its own in. The names people see moved to min too: the hub's command is `min-hub`, the disk map's `min-dm`, settings are `MIN_*` variables and folders such as `~/.config/min-interfaces` and `~/.config/min-scan`. Nothing set up before the rename breaks: a `MIN_*` variable that is not set falls back to its `MINT_*` name, and an old folder (`mint-interfaces`, `mint-scan`, `mint-hub`) is used while it is the only one. Nothing is moved.

## How it is organised

Two axes, weighted 70 / 30:

- **Function modules (70, the primary axis).** One repository for each of the 15 core functions below. Every repository, README, catalogue entry and CI check is keyed by function first. Logic that two industries need goes into the function module.
- **Industry frameworks (30, the secondary axis).** Add-ons to the function modules, one per industry, kept in `pmin-industries`. A framework holds specifications, conditions, contexts, rules and variables for its industry. It runs nothing itself: everything still goes through the modules' one executor, with its previews, agreement and audit record.

Under both sits the foundation, in five layers: `min-base` (plain helpers), `min-sys` (reading the system), `min-kit` (screens), `min-tools` (doing things safely) and `min-contracts` (the shapes modules share). Modules use only the foundation, so none depends on another; programs such as `min-hub` connect them.

- [CATALOGUE.md](CATALOGUE.md): every repository, by tier, with what it requires
- [MATRIX.md](MATRIX.md): the 15 functions by the 12 industries, filled only where a framework has content. A ● says a cell has content, not how much: many hold one rule or one check
- [LAYERING.md](LAYERING.md): the modules that still use another module, until they have all moved to using only the foundation
- [CONTRIBUTING.md](CONTRIBUTING.md): where a change goes

Both generated files come from each repository's `pmin.json` and from `data/`; run `python3 scripts/sync-catalogue.py` with the repositories cloned side by side to refresh them.

## The 15 core functions

| # | Function | Module |
| --- | --- | --- |
| | **Work with files and text** | |
| 1 | Navigate and manage files. Move, copy, rename, delete, find, and compress files and directories. | min-atlas |
| 2 | Search and read text and data. View, filter, and summarize files and logs, from a short config to a multi-gigabyte dataset. | min-lens |
| 3 | Edit text and config. Change code, config files, and scripts without leaving the terminal. | min-quill |
| | **Compose and automate** | |
| 4 | Combine tools with pipes and redirection. Chain small commands so the output of one becomes the input of the next. | min-conduit |
| 5 | Automate with scripts and schedules. Save repeatable work as shell scripts and run it on a timer or trigger. | min-loom |
| | **Run and build** | |
| 6 | Write, build, and run code. Compile, test, and debug programs, and run scripts and jobs. | min-forge |
| 7 | Manage processes and resources. Start, background, pause, and kill programs, and check CPU, memory, and disk use. | min-pulse |
| 8 | Run services and containers. Start servers, databases, and containers, and manage how they run. | min-engine |
| | **Manage the system** | |
| 9 | Install and manage software. Add, update, and remove packages and libraries, and pin versions. | min-depot |
| 10 | Manage users, permissions, and security. Control who can access what, and configure firewalls and network settings. | min-warden |
| 11 | Monitor and troubleshoot. Read logs, diagnose faults, and test networks and system health. | min-lookout |
| | **Reach out and collaborate** | |
| 12 | Connect to other machines. Log in to remote servers, clusters, and devices over SSH or serial. | min-bridge |
| 13 | Transfer and fetch data. Download, upload, and sync files between machines and from the web. | min-courier |
| 14 | Track and share code. Version your work and collaborate with Git. | min-ledger |
| | **Learn and customize** | |
| 15 | Get help and tailor your environment. Use man pages and --help, and set up aliases, prompts, and shell config. | min-hearth |

## What a framework can add to each module

Every function module has an `Extension` type (in its `ext.go`) and a way to use it that adds and never replaces or loosens.

| # | Module | A framework can add |
| --- | --- | --- |
| 1 | min-atlas | paths never to move, trash or delete |
| 2 | min-lens | ready-made searches |
| 3 | min-quill | settings that must not change, by file and key |
| 4 | min-conduit | filters and source programs |
| 5 | min-loom | recipe templates |
| 6 | min-forge | kinds of project |
| 7 | min-pulse | programs never to stop, end or reprioritise |
| 8 | min-engine | sources of services and jobs |
| 9 | min-depot | packages never to remove |
| 10 | min-warden | an ssh hardening baseline |
| 11 | min-lookout | checks and symptoms |
| 12 | min-bridge | serial console presets |
| 13 | min-courier | places never to mirror into |
| 14 | min-ledger | branches never to delete, force-push or hard reset |
| 15 | min-hearth | prompts (text only, never commands) |

min-scan, the disk engine under Function 7, takes a framework's known places as a places file.

## The 12 target industries

| # | Industry | Slug |
| --- | --- | --- |
| 1 | Cloud Computing/DevOps/IT Infrastructure | devops |
| 2 | Software Engineering/Web Development | webdev |
| 3 | Cybersecurity/Penetration Testing | cyber |
| 4 | Data Science/AI/Machine Learning | datasci |
| 5 | Banking/FinTech/Stock Exchanges | fintech |
| 6 | Film/Animation/VFX | vfx |
| 7 | Scientific Research/Bioinformatics | science |
| 8 | Telecommunications/IoT/Embedded Systems | telecom |
| 9 | Retail/Logistics/E-Commerce | retail |
| 10 | Automotive/Aerospace | auto |
| 11 | Healthcare/Medical Imaging | health |
| 12 | Energy/Utilities | energy |

Slugs are short codes for folder names and ids (a cell is written `health.lookout`); the names above are the industries.

## Making a program easy to install

Every program built on pmin installs the same way: one command downloads its latest release, checks it, and runs `prog install`, which puts the program in `~/.local/bin` (or `/usr/local` with `--system`). The download or clone can then be deleted, and `prog uninstall` takes it off again. The pieces:

| Piece | Where | Does |
|---|---|---|
| `selfinstall` | [min-base](https://github.com/CurtisD4q/min-base) | `prog install` and `prog uninstall`, one line in `main` |
| `dist.sh`, `install.sh`, `Makefile`, `release.yml`, `bump.yml`, README section | `templates/program/` | build the archives; download, check and install; `make install`; a tag publishes a release |
| shared release | `.github/workflows/release.yml` | what a program's release.yml calls |
| shared bump | `.github/workflows/bump.yml` | what a program's bump.yml calls: each day it moves the program's min-, pmin- and smin- libraries to their latest main, checks it, and opens a pull request if anything changed |
| `scripts/new-program.py DIR --name NAME [--family min\|pmin\|smin]` | here | starts a new program with all of the above and its `pmin.json`, or adds what an existing one lacks. `--family` names the repository `min-`, `pmin-` or `smin-NAME`; the command stays `NAME`. An `smin` program gets the GNU GPL v3 licence, the others Apache 2.0 |
| `scripts/check-program.py DIR...` | here | fails if a program is missing any of it |

Programs call the shared workflows at `@v1`, not `@main`, so a release runs the workflow as it was when `v1` was set, and a change on `main` reaches them only when `v1` is moved to it: `git tag -f v1 <commit> && git push -f origin v1`, after CI has passed on that commit. Every action inside the workflows is pinned to an exact commit.

## Built with pmin

- [cairn](https://github.com/CurtisD4q/cairn): a workbench for security testing, with a case, a scope and a log. Its pages stay open as tabs, and a program can open beside it.
- [jobwatch](https://github.com/CurtisD4q/jobwatch): whether backup and sync jobs are working, and whether they will keep working, with each job's run lengths as a chart.
- [susynth](https://github.com/CurtisD4q/susynth): an instrument for live-coding music. It is built on the screens (min-kit) and shows their range; it is not an administration tool and does not use the executor. Any of its pages can open in a window of its own or in a pane beside it.
- [susynth-glicol](https://github.com/CurtisD4q/susynth-glicol): susynth for the Glicol language. Glicol's own engine, compiled to WebAssembly, runs inside the program; each of its chains is a track on susynth's mixing desk.
- [min-hub](https://github.com/CurtisD4q/min-hub): one program that opens every function module.
- [min-diskmap](https://github.com/CurtisD4q/min-diskmap): `min-dm`, a map of what is filling a disk.
- [pmin-apps](https://github.com/CurtisD4q/pmin-apps): `pmin-hub` and `pmin-dm`, the two above with Peppermint's industry frameworks plugged in.

All of them are on the current libraries. A daily workflow in each program's repository opens a pull request when a library moves.

## Spearmint

`smin-` is reserved for spearmint, a future family for tinkerers and experiments, built on the same `min-*` libraries. Nothing is built there yet.

## Licence

Apache 2.0.
