# Instructions for coding agents

This repository is an Omarchy icon set. Omarchy reads the `*.svg` files at its top level; everything else is documentation or optional tooling.

## Layout

| Path | Content |
| --- | --- |
| `*.svg` | The pack. Generated: edit `tools/`, never these files. Exception: `class = "mactahoe"` in `provenance.toml` marks unmodified copies |
| `tools/build_icons.py` | Draws the icons; shape helpers (`tile`, `rect`, `card`, `lines`, `glyph`) |
| `tools/originals.py` | Generic icons, including the stand-ins for Apple-style artwork |
| `tools/glyphs.py`, `tools/vendor/` | Third-party outlines and SVGs, each recorded in `provenance.toml` |
| `tools/previews.py` | `preview.png` and `docs/images/` |
| `tools/tahoe_icons.py` | Optional user tools (`bin/tahoe-icons`) |
| `tools/third_party.py` | Writes `THIRD_PARTY.md` from `provenance.toml` |
| `tools/mactahoe.toml` | The 13 stand-ins that `sync` swaps for a user-installed MacTahoe |
| `provenance.toml` | Class, license and source of every icon |
| `tests/` | `check.py` (repository) and `test_tools.py` (installer and tools) |

## Names

A file is named exactly as the `Icon=` value of the desktop entry, case included: `<Icon>.svg`. Not the app name, not the desktop file id.

```bash
grep -m1 '^Icon=' /usr/share/applications/<id>.desktop
```

Check `~/.local/share/applications` and `/var/lib/flatpak/exports/share/applications` too; the first file of an id wins. Read `[Desktop Entry]` only. An absolute `Icon=` path cannot be themed: do not edit other apps' launchers to work around it. Skip `-symbolic` names.

## Design rules

- `viewBox="0 0 64 64"`; tile 56×56 at 4,4, radius 13 (use `tile()`).
- Vertical gradient background, a hairline rim and a soft contact shadow, all from `tile()`.
- Optical padding: glyphs occupy about 32–44 units; round shapes may be slightly larger than square ones.
- Must read at 24 px: one idea per icon, strokes of 1.8 units or more for essential parts.
- Keep the app's identity (color and main shape). Related apps must differ in silhouette, not only color.
- QtSvg draws these. In icons drawn here: no `clip-path`, filters, CSS, `<text>` or scripts. Use `mask`.
- No external references, local paths, embedded rasters or editor metadata.
- Do not redraw an icon that already works without saying why.

## Licensing, before drawing

1. Find the license of the drawing you will use, in its upstream repository. A code license does not always cover artwork. No license found: stop and say so.
2. Accepted: GPL-3.0, MIT, Apache-2.0, CC BY-SA 4.0 and other licenses compatible with GPL-3.0. Copyleft and attribution are not reasons to reject a drawing.
3. A trademark is a separate question. An icon may show a brand to identify its app; record the owner and its published terms in `mark`. Never imply approval.
4. No Apple logo, and no drawing that follows Apple's own icons, even from a GPL theme.
5. From MacTahoe: copy the file unmodified, with `class = "mactahoe"`, its URL at a fixed commit and its `sha256`. If you must change it, record what and when.
6. Record source, author, revision, license and changes in `provenance.toml`. Add upstream notices to `LICENSES/`, and a line in `NOTICE` for a license other than GPL-3.0 or MIT.

## Steps for a new icon

1. Find the `Icon=` value and check the license.
2. Add a `tile("<Icon>", ...)` call to `tools/build_icons.py` (or `originals.py` for a generic system icon).
3. Add the `provenance.toml` entry.
4. `python3 tools/build_icons.py && python3 tools/third_party.py`
5. `python3 tests/check.py && python3 -m unittest discover -s tests`
6. `python3 tools/previews.py`, then look at the render at 32 and 128 px.
7. Update the icon count in both READMEs and add a line to `CHANGELOG.md`.

A user's own choices go in `~/.config/omarchy-tahoe-icons/`, not in this repository.

## Safety and privacy

- Test with a temporary `HOME` (`tests/test_tools.py` shows how). Do not run install, sync or uninstall against a real home without being asked.
- Never use sudo, change desktop settings or enable services on the user's behalf.
- Never commit home paths, user or host names, inventories, logs, screenshots or wallpapers.
- Do not push, tag or publish without the maintainer's explicit request.
