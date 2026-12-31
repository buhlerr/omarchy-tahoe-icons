<p align="center"><img src="docs/images/banner.png" alt="Tahoe Icons for Omarchy"></p>

# omarchy-tahoe-icons

A macOS Tahoe-inspired icon set for [Omarchy](https://omarchy.org), using Omarchy's native icon sets.
82 icons for Omarchy's apps, web apps, assistants, developer tools, LibreOffice and system launchers. Plain SVG files, no daemon, nothing else to install.

[![Checks](https://github.com/buhlerr/omarchy-tahoe-icons/actions/workflows/check.yml/badge.svg)](https://github.com/buhlerr/omarchy-tahoe-icons/actions/workflows/check.yml)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)

**English** · [Português (Brasil)](README.pt-BR.md)

```bash
omarchy icons install https://github.com/buhlerr/omarchy-tahoe-icons.git
```

That clones the repository into `~/.config/omarchy/icons/tahoe` and selects the set. Nothing in the repository is executed.

> An independent project, not affiliated with Apple, Omarchy, the Omacom Foundation or any application shown. Logos belong to their owners and only identify the apps.

## Preview

![Featured icons](docs/images/hero.png)

## Before and after

![Omarchy's default icon set compared with Tahoe](docs/images/before-after.png)

## Gallery

![Every icon in the set](docs/images/gallery.png)

<details><summary>Dock and launcher (illustrations), light and dark backgrounds</summary>

![Dock illustration](docs/images/dock.png)
![Launcher illustration](docs/images/launcher.png)
![On a dark background](docs/images/preview-dark.png)
![On a light background](docs/images/preview-light.png)

</details>

## Features

- A native Omarchy icon set: shows up in the Omarchy launcher, and switches with `omarchy icons set`.
- One look: 26 icons from [MacTahoe](https://github.com/vinceliuice/MacTahoe-icon-theme) and 56 drawn on the same grid.
- Self-contained SVG files. You do not need MacTahoe installed.
- Per-file [provenance and license](provenance.toml).
- Optional tools for coverage audits, extra icons, local overrides and rollback.

## Compatibility

| | |
| --- | --- |
| Omarchy | Tested with 4.6.3. Needs a release that has `omarchy icons`. |
| Launchers | Anything that reads the `hicolor` theme, where Omarchy links the set. An active GTK or Qt icon theme with the same icon name takes precedence there. |
| Optional tools | Python 3.11+. `rsvg-convert` and ImageMagick to tile other apps' icons. systemd for the watcher. [MacTahoe](https://github.com/vinceliuice/MacTahoe-icon-theme) is optional. |

Apps the pack does not draw keep their own icon.

## Basic or complete

| | Basic | Complete |
| --- | --- | --- |
| Install | `omarchy icons install` | Basic, plus `tahoe-icons sync --set` |
| Needs | Omarchy | Python 3.11+, `rsvg-convert`, ImageMagick |
| The 82 icons | Yes | Yes |
| Your other apps | Keep their own icon | Their own icon on a Tahoe tile |
| 13 names such as browser, calculator, maps and printer | This project's drawings | MacTahoe's, if you installed that theme |

The pack draws those 13 itself because MacTahoe's versions follow Apple's artwork. See [the list](THIRD_PARTY.md#stand-ins-for-apple-style-artwork-13-names).

## Manual install

```bash
git clone https://github.com/buhlerr/omarchy-tahoe-icons.git
cd omarchy-tahoe-icons
./install.sh --dry-run
./install.sh --set
```

No sudo. It refuses to replace a set it did not write and keeps files you changed.

## Optional tools

The pack needs none of this. To get the `tahoe-icons` command from a native install:

```bash
~/.config/omarchy/icons/tahoe/bin/tahoe-icons install --with-tools
```

| Command | What it does |
| --- | --- |
| `tahoe-icons audit` | Lists your launchers and how each icon resolves |
| `tahoe-icons sync --set` | Builds and selects `tahoe-local`: the pack, your overrides and icons for your other apps |
| `tahoe-icons watch enable` | Runs `sync` when apps are installed (off by default) |
| `tahoe-icons rollback` | Undoes the last change |
| `tahoe-icons preview` | Draws a contact sheet |
| `tahoe-icons theme` | Publishes `tahoe-local` as a Freedesktop theme (changes no setting) |
| `tahoe-icons launchers list` | Shows launchers whose `Icon=` is a file path. `apply <id>` changes one, on request only |

Every command that writes has `--dry-run`; `--help` lists the rest.

`sync` puts the icon of each uncovered app on a Tahoe tile, and links 13 names to a MacTahoe theme if you installed one. Both happen only on your computer. Turn them off with `--no-adapt` and `--no-mactahoe`.

## Update

```bash
omarchy icons update
```

If you use the tools, run `tahoe-icons sync` afterwards. For a manual install, `git pull` and run `./install.sh` again.

## Customize

Keep changes outside the clone, so updates keep working:

- `~/.config/omarchy-tahoe-icons/overrides/<Icon name>.svg` replaces one icon.
- `~/.config/omarchy-tahoe-icons/map.toml` chooses a source per name:

```toml
[icons]
"myapp" = "file:~/Pictures/myapp.svg"
"firefox" = "mactahoe:firefox"
"foot" = "original"   # leave the app's own icon
```

Then run `tahoe-icons sync --set`.

## Request an icon

Open an [icon request](.github/ISSUE_TEMPLATE/icon_request.yml) with the app name, its `Icon=` value and a link to the project and its license.
To find the value:

```bash
grep -r '^Icon=' /usr/share/applications ~/.local/share/applications
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and, for coding agents, [AGENTS.md](AGENTS.md).

## Create icons with your AI agent

Clone the repository, open it in any coding agent and paste one of these.

**One icon**
```text
Read AGENTS.md. Create a Tahoe icon for the app whose desktop entry is <path or name>.
Find its Icon= value, check the license of its logo, draw it in tools/build_icons.py,
add its provenance.toml entry, run the checks and show me a render at 32 and 128 px.
If the logo's license does not clearly allow redistribution, stop and tell me.
```

**Apps without coverage**
```text
Read AGENTS.md. Run `bin/tahoe-icons audit --json` and list launchers this set does not cover.
Group them into: can be shared, local only (say which license or term prevents sharing), not worth it.
Change nothing until I choose.
```

**A collection**
```text
Read AGENTS.md. Draw icons for these apps: <list>. Verify each logo license first and skip the
ones that do not allow redistribution. Keep one visual family and distinct silhouettes.
Show a contact sheet before finishing.
```

**Consistency audit**
```text
Read AGENTS.md. Render every SVG at 24, 32 and 128 px on light and dark backgrounds.
Report problems with corner geometry, optical padding, weight, contrast, small-size legibility
and look-alike pairs. Propose fixes, and leave good icons alone.
```

**Prepare a contribution**
```text
Read AGENTS.md and CONTRIBUTING.md. Review my changes, run the checks, make sure there is no
personal path or name in any file, and write the pull request description. Do not push.
```

## Troubleshooting

| Problem | Fix |
| --- | --- |
| Icons did not change | `omarchy icons current`; then `omarchy icons set tahoe` |
| An app still shows its old icon | Run `tahoe-icons audit`. Look for an absolute `Icon=` path, a file in `~/.icons`, or a file of your own in `~/.local/share/icons/hicolor` |
| `icon set 'tahoe' already exists and was not installed from git` | Move or remove the old folder in `~/.config/omarchy/icons` |
| `has local changes` on reinstall | Keep changes in the config folder above, not in the clone |
| A launcher or dock keeps the old art | Restart it; some cache icons in memory |

## Uninstall

```bash
tahoe-icons uninstall        # only if you used the tools or install.sh
omarchy icons remove tahoe   # for a native install
```

Run them in that order. Only files these tools wrote are removed.

## Known limitations

- Some brand owners ask for approval before their logo is used, and none has approved these icons. See [Brands shown](THIRD_PARTY.md#brands-shown).
- Icons have fixed colors and do not follow the Omarchy theme.
- Launchers with an absolute `Icon=` path cannot be themed by any icon set.
- Dock and launcher images are illustrations. Third-party launchers and docks have not all been tested with this package.

## Credits and licenses

By Vitor Rau. The project is [GPL-3.0](LICENSE). Drawings based on MIT, Apache 2.0 and CC BY-SA 4.0 work keep those licenses: see [NOTICE](NOTICE) and [THIRD_PARTY.md](THIRD_PARTY.md).
Many compositions follow [Omarchy](https://github.com/omacom/omarchy)'s Papercraft set (MIT). 26 icons are unmodified copies from [MacTahoe](https://github.com/vinceliuice/MacTahoe-icon-theme) by Vince Liuice (GPL-3.0).
