#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Optional tools for the Tahoe icon set.

The pack itself is the *.svg files at the top of the repository and needs none of
this. These commands never edit a git clone of the pack: what is specific to one
computer goes into a second set, ~/.config/omarchy/icons/tahoe-local.
"""
import argparse
import base64
import colorsys
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import tomllib
from pathlib import Path

sys.dont_write_bytecode = True

NAME = "omarchy-tahoe-icons"
ROOT = Path(__file__).resolve().parent.parent
HOME = Path.home()


def xdg(var, fallback):
    value = os.environ.get(var, "")
    return Path(value) if value.startswith("/") else HOME / fallback


CONFIG = xdg("XDG_CONFIG_HOME", ".config") / NAME
DATA = xdg("XDG_DATA_HOME", ".local/share")
STATE = xdg("XDG_STATE_HOME", ".local/state") / NAME
CACHE = xdg("XDG_CACHE_HOME", ".cache") / NAME
UNITS = xdg("XDG_CONFIG_HOME", ".config") / "systemd/user"
# Omarchy's own commands read these two places under $HOME whatever XDG says.
SETS = HOME / ".config/omarchy/icons"
CURRENT = HOME / ".local/state/omarchy/current"
PACK_SET, LOCAL_SET = SETS / "tahoe", SETS / "tahoe-local"
THEME = DATA / "icons/omarchy-tahoe"
MANIFEST = STATE / "manifest.json"


class Fail(Exception):
    pass


def run(*cmd, **kw):
    try:
        return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    except FileNotFoundError as e:
        return subprocess.CompletedProcess(cmd, 127, "", str(e))


def say(text=""):
    print(text.replace(str(HOME), "~"))


def confirm(question, args):
    if args.yes:
        return True
    if not sys.stdin.isatty():
        raise Fail("not a terminal: pass --yes to run without questions")
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")


def active_set():
    try:
        return (CURRENT / "icons.name").read_text().strip() or "papercraft"
    except OSError:
        return "papercraft"


def use_set(name):
    if not shutil.which("omarchy-icons-set"):
        say(f"  omarchy-icons-set not found; select the set yourself: {name}")
        return
    r = run("omarchy-icons-set", name)
    if r.returncode:
        raise Fail(f"omarchy icons set {name} failed: {(r.stderr or r.stdout).strip()}")


def try_set(name):
    try:
        use_set(name)
    except Fail as e:
        say(f"  {e}")


def set_before():
    """The set that was selected before these tools first changed anything."""
    base = STATE / "backups"
    for folder in sorted(base.iterdir()) if base.is_dir() else []:
        name = json.loads((folder / "state.json").read_text())["set"]
        if name not in ("tahoe", "tahoe-local"):
            return name
    return "papercraft"


def redraw():
    if shutil.which("omarchy-theme-set-icons"):
        run("omarchy-theme-set-icons")


def pack_icons():
    return {p.stem: p for p in sorted(ROOT.glob("*.svg"))}


def fingerprint(path):
    if path.is_symlink():
        return "link:" + os.readlink(path)
    if path.is_dir():
        return "directory"
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest():
    try:
        return json.loads(MANIFEST.read_text())
    except (OSError, ValueError):
        return {}


def save_manifest(data):
    STATE.mkdir(parents=True, exist_ok=True)
    tmp = MANIFEST.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1, sort_keys=True))
    tmp.replace(MANIFEST)


def put(dst, src, link=False):
    """Replace one file in a single rename."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(f".{dst.name}.tmp")
    tmp.unlink(missing_ok=True)
    if link:
        tmp.symlink_to(src)
    else:
        shutil.copyfile(src, tmp)
    try:
        tmp.replace(dst)
    finally:
        tmp.unlink(missing_ok=True)


def plan_dir(folder, wanted, owned):
    """wanted: file name -> (source, is_link). owned: file name -> fingerprint we wrote.
    A file we did not write, or that changed since, is the user's and stays."""
    write, remove, kept = [], [], []
    for name, (src, link) in wanted.items():
        dst = folder / name
        want = f"link:{src}" if link else fingerprint(src)
        if os.path.lexists(dst):
            now = fingerprint(dst)
            if now == want:
                owned[name] = want
                continue
            if now != owned.get(name):
                kept.append(name)
                continue
        write.append((name, src, link, want))
    for name, old in list(owned.items()):
        if name in wanted:
            continue
        dst = folder / name
        if os.path.lexists(dst) and fingerprint(dst) == old:
            remove.append(name)
        else:
            owned.pop(name)
    return write, remove, kept


def apply_plan(folder, write, remove, owned, manifest, key):
    manifest[key] = owned
    for name, src, link, want in write:
        put(folder / name, src, link)
        owned[name] = want
        save_manifest(manifest)  # after each file, so a failure halfway leaves nothing untracked
    for name in remove:
        (folder / name).unlink(missing_ok=True)
        owned.pop(name, None)
    save_manifest(manifest)


def show_plan(write, remove, kept):
    for name, src, *_ in write:
        say(f"  + {name}  <- {src}")
    for name in remove:
        say(f"  - {name}")
    for name in kept:
        say(f"  = {name}  changed by you or not ours, kept")


# ---------------------------------------------------------------- backups

BACKED_UP = {"pack": PACK_SET, "local": LOCAL_SET, "theme": THEME}


def backup(reason):
    base = STATE / "backups"
    stamp = time.strftime("%Y%m%d-%H%M%S")
    folder, n = base / stamp, 1
    while folder.exists():
        n += 1
        folder = base / f"{stamp}-{n:02}"
    folder.mkdir(parents=True)
    saved = []
    with tarfile.open(folder / "files.tar.gz", "w:gz") as tar:
        for key, path in BACKED_UP.items():
            # A clone or a linked working copy belongs to git, not to us.
            if path.is_dir() and not path.is_symlink() and not (path / ".git").exists():
                tar.add(path, arcname=key)
                saved.append(key)
    (folder / "state.json").write_text(json.dumps({
        "reason": reason, "set": active_set(), "saved": saved, "manifest": load_manifest()}, indent=1))
    for old in sorted(base.iterdir())[1:-10]:  # the first one is the way back to before
        shutil.rmtree(old)
    return folder


def cmd_rollback(args):
    base = STATE / "backups"
    ids = sorted(p.name for p in base.iterdir()) if base.is_dir() else []
    if not ids:
        say("No backups.")
        return 1
    if args.list:
        for i in ids:
            s = json.loads((base / i / "state.json").read_text())
            say(f"{i}  before: {s['reason']}  (set {s['set']})")
        return 0
    id_ = args.to or ids[-1]
    if id_ not in ids:
        raise Fail(f"unknown backup: {id_}")
    state = json.loads((base / id_ / "state.json").read_text())
    say(f"Restoring {id_} (taken before: {state['reason']}), set {state['set']}")
    if args.dry_run:
        return 0
    backup("rollback")
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(base / id_ / "files.tar.gz") as tar:
            tar.extractall(tmp, filter="tar")
        for key, path in BACKED_UP.items():
            if path.is_symlink() or (path / ".git").exists():
                continue
            # Only files we wrote are taken away; anything else in the folder stays.
            for name, old in load_manifest().get(key, {}).items():
                target = path / name
                if os.path.lexists(target) and fingerprint(target) == old:
                    target.unlink()
            if key in state["saved"]:
                # Whatever is still there was changed by you since: it stays.
                saved = Path(tmp) / key
                for old in sorted(saved.rglob("*")):
                    target = path / old.relative_to(saved)
                    if (old.is_symlink() or old.is_file()) and not os.path.lexists(target):
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(old, target, follow_symlinks=False)
            elif path.is_dir() and not any(path.iterdir()):
                path.rmdir()
    save_manifest(state["manifest"])
    try_set(state["set"])
    say("Done.")
    return 0


# ------------------------------------------------------------ install / uninstall

def cmd_install(args):
    if PACK_SET.is_symlink() or (PACK_SET / ".git").exists():
        if PACK_SET.resolve() != ROOT:
            raise Fail(f"{PACK_SET} is a git clone or a link. Update it with `omarchy icons update`.")
        say("The pack is already installed as a git clone.")
    else:
        manifest = load_manifest()
        owned = manifest.get("pack", {})
        if PACK_SET.exists() and not owned and any(PACK_SET.iterdir()):
            raise Fail(f"{PACK_SET} already exists and was not installed by this tool. Move it first.")
        wanted = {p.name: (p, False) for p in [*pack_icons().values(), ROOT / "preview.png"] if p.exists()}
        if not wanted:
            raise Fail(f"no icons found in {ROOT}")
        write, remove, kept = plan_dir(PACK_SET, wanted, owned)
        show_plan(write, remove, kept)
        if args.dry_run:
            say(f"Dry run: {len(write)} to write, {len(remove)} to remove.")
        else:
            if write or remove:
                backup("install")
                apply_plan(PACK_SET, write, remove, owned, manifest, "pack")
            say(f"Pack installed in {PACK_SET} ({len(write)} written, {len(remove)} removed).")
    if args.with_tools:
        link = HOME / ".local/bin/tahoe-icons"
        target = ROOT / "bin/tahoe-icons"
        if os.path.lexists(link) and not (link.is_symlink() and link.resolve() == target.resolve()):
            raise Fail(f"{link} exists and is not ours")
        say(f"  command: {link} -> {target}")
        if not args.dry_run and not os.path.lexists(link):
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(target)
            manifest = load_manifest()
            manifest["command"] = str(target)
            save_manifest(manifest)
    if args.set:
        say("  select the set: tahoe")
        if not args.dry_run:
            use_set("tahoe")
    elif not args.dry_run:
        say("Select it with: omarchy icons set tahoe")
    return 0


def cmd_uninstall(args):
    manifest = load_manifest()
    say("This removes only what these tools wrote. Files you added or changed stay.")
    for key, path in BACKED_UP.items():
        if manifest.get(key):
            say(f"  {path}: {len(manifest[key])} files")
    if args.dry_run:
        return 0
    if not confirm("Uninstall?", args):
        return 1
    backup("uninstall")
    watch_disable()
    launchers_restore(False)
    manifest = load_manifest()
    for key, path in BACKED_UP.items():
        if path.is_symlink() or (path / ".git").exists():
            continue
        for name, old in manifest.pop(key, {}).items():
            target = path / name
            if os.path.lexists(target) and fingerprint(target) == old:
                target.unlink()
        for d in (path / "apps/scalable", path / "apps", path):
            if d.is_dir() and not any(d.iterdir()):
                d.rmdir()
    link = HOME / ".local/bin/tahoe-icons"
    if manifest.pop("command", None) and link.is_symlink():
        link.unlink()
    save_manifest(manifest)
    current = active_set()
    if current in ("tahoe", "tahoe-local") and not (SETS / current).is_dir():
        try_set(set_before())
    else:
        redraw()
    if (PACK_SET / ".git").exists():
        say("The pack itself is a git clone; remove it with: omarchy icons remove tahoe")
    say(f"Done. Backups stay in {STATE / 'backups'}.")
    return 0


# -------------------------------------------------------------- inventory

def data_dirs():
    dirs = [DATA] + [Path(d) for d in (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":") if d]
    # A systemd unit can start without the session's XDG_DATA_DIRS.
    dirs += [DATA / "flatpak/exports/share", Path("/var/lib/flatpak/exports/share"), Path("/usr/share")]
    return list(dict.fromkeys(dirs))


def read_entry(path):
    """The keys of [Desktop Entry] alone; Desktop Action sections have Icon= too."""
    keys, inside = {}, False
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if line.startswith("["):
            inside = line == "[Desktop Entry]"
        elif inside and "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            keys.setdefault(k.strip(), v.strip())
    return keys


def inventory():
    """The launchers in effect: the first file of each desktop id wins."""
    apps = {}
    for base in data_dirs():
        folder = base / "applications"
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*.desktop")):
            id_ = str(path.relative_to(folder))[:-8].replace("/", "-")
            if id_ in apps:
                continue
            try:
                keys = read_entry(path)
            except OSError:
                continue
            apps[id_] = {
                "id": id_, "name": keys.get("Name", id_), "icon": keys.get("Icon", ""), "path": path,
                "shown": keys.get("Type", "Application") == "Application" and
                         "true" not in (keys.get("Hidden", "").lower(), keys.get("NoDisplay", "").lower()),
            }
    return [a for a in apps.values() if a["shown"]]


def safe_name(name):
    """An Icon= value that can be a file name inside a set."""
    return bool(name) and "/" not in name and not name.startswith(".") and not name.endswith("-symbolic")


def official_icon(name):
    """The art the app itself ships, never a set's drawing of it."""
    ours = (str(CURRENT), str(SETS), str(THEME), str(ROOT))
    best = None
    for base in [d / "icons/hicolor" for d in data_dirs()]:
        for p in base.glob(f"*/apps/{name}.*"):
            if p.suffix not in (".svg", ".png") or not p.exists() or str(p.resolve()).startswith(ours):
                continue
            m = re.match(r"(\d+)", p.parent.parent.name)
            size = 10000 if p.suffix == ".svg" else int(m.group(1)) if m else 0
            if best is None or size > best[0]:
                best = (size, p)
    if best:
        return best[1]
    for d in data_dirs():
        for ext in ("svg", "png"):
            p = d / f"pixmaps/{name}.{ext}"
            if p.exists():
                return p
    return None


def pixels(path, size=32):
    """RGBA pixels, or None when the file cannot be drawn."""
    if str(path).endswith(".svg"):
        png = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "--keep-aspect-ratio", str(path)], capture_output=True)
        if png.returncode:
            return None
        cmd, data = ["magick", "png:-"], png.stdout
    else:
        cmd, data = ["magick", str(path)], None
    raw = subprocess.run(cmd + ["-resize", f"{size}x{size}", "-background", "none", "-gravity", "center",
                                "-extent", f"{size}x{size}", "-depth", "8", "rgba:-"], input=data, capture_output=True).stdout
    return [tuple(raw[i:i + 4]) for i in range(0, len(raw), 4)] if len(raw) == size * size * 4 else None


def hues(px):
    bins, colored, solid = [0.0] * 12, 0, 0
    for r, g, b, a in px:
        if a < 128:
            continue
        solid += 1
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s * v > .25:
            colored += 1
            bins[int(h * 12) % 12] += s * v
    return bins, colored / max(solid, 1)


def adapt(art):
    """The app's own art on a Tahoe tile, made on this computer and never shipped."""
    px = pixels(art, 64)
    if not px:
        return None
    solid = [(i % 64, i // 64) for i, p in enumerate(px) if p[3] > 128]
    if not solid:
        return None
    w = max(p[0] for p in solid) - min(p[0] for p in solid) + 1
    h = max(p[1] for p in solid) - min(p[1] for p in solid) + 1
    is_tile = abs(w - h) <= 3 and len(solid) / (w * h) > .92

    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "a.png"
        if str(art).endswith(".svg"):
            r = run("rsvg-convert", "-w", 256, "-h", 256, "--keep-aspect-ratio", art, "-o", png)
            r = r if r.returncode else run("magick", png, "-trim", "+repage", png)
        else:
            r = run("magick", art, "-trim", "+repage", "-resize", "256x256>", png)
        if r.returncode:
            return None
        iw, ih = map(int, run("magick", "identify", "-format", "%w %h", png).stdout.split())
        data = base64.b64encode(png.read_bytes()).decode()

    s = (56 if is_tile else 38) / max(iw, ih)
    image = (f'<image x="{32 - iw * s / 2:.2f}" y="{32 - ih * s / 2:.2f}" width="{iw * s:.2f}" height="{ih * s:.2f}" '
             f'xlink:href="data:image/png;base64,{data}"/>')
    mask, top, bottom = "", "#8a8f9c", "#8a8f9c"
    if is_tile:
        mask = '<mask id="m"><rect x="4" y="4" width="56" height="56" rx="13" fill="#fff"/></mask>'
        image = f'<g mask="url(#m)">{image}</g>'
    else:
        shown = [p for p in px if p[3] > 128]
        light = sum(.3 * r + .59 * g + .11 * b for r, g, b, _ in shown) / len(shown)
        bins, colored = hues(px)
        hue = bins.index(max(bins)) / 12 + 1 / 24
        sat = .1 if colored > .05 else .01

        def shade(s_, v):
            return "#%02x%02x%02x" % tuple(round(c * 255) for c in colorsys.hsv_to_rgb(hue, s_, v))
        top, bottom = (shade(sat * 4, .34), shade(sat * 5, .13)) if light > 165 else (shade(sat * .5, 1), shade(sat * 1.8, .9))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="64" height="64" viewBox="0 0 64 64">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>{mask}</defs>'
        '<rect x="3.2" y="4.2" width="57.6" height="57.2" rx="13.8" fill="#000" opacity=".12"/>'
        f'<rect x="4" y="4" width="56" height="56" rx="13" fill="url(#g)"/>{image}'
        '<rect x="4.4" y="4.4" width="55.2" height="55.2" rx="12.6" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width=".8"/></svg>\n')


def mactahoe_dir():
    for base in [d / "icons" for d in data_dirs()] + [HOME / ".icons"]:
        for theme in ("MacTahoe", "MacTahoe-dark", "MacTahoe-light"):
            if (base / theme / "apps/scalable").is_dir():
                return base / theme / "apps/scalable"
    return None


def toml_icons(path):
    try:
        return tomllib.loads(path.read_text()).get("icons", {})
    except OSError:
        return {}
    except tomllib.TOMLDecodeError as e:
        raise Fail(f"{path}: {e}")


def compose(use_mactahoe, use_adapt):
    """File name -> (source, is_link) for tahoe-local, and why apps were left out."""
    user = toml_icons(CONFIG / "map.toml")
    mactahoe = mactahoe_dir() if use_mactahoe else None
    defaults = toml_icons(ROOT / "tools/mactahoe.toml")
    tools = shutil.which("rsvg-convert") and shutil.which("magick")
    pack = pack_icons()
    wanted = {f"{n}.svg": (p, False) for n, p in pack.items()}
    skipped = {}
    apps = sorted({a["icon"] for a in inventory()})
    overrides = {p.stem for p in (CONFIG / "overrides").glob("*.svg")}
    for name in sorted(set(apps) | set(user) | overrides | set(defaults)):
        if not safe_name(name):
            continue
        file = f"{name}.svg"
        override = CONFIG / "overrides" / file
        spec = user.get(name, "")
        if override.is_file():
            wanted[file] = (override, False)
        elif spec == "original":
            wanted.pop(file, None)
        elif spec.startswith("file:"):
            src = Path(spec[5:]).expanduser()
            if src.is_file():
                wanted[file] = (src, False)
            else:
                skipped[name] = f"missing file in map.toml: {src}"
        elif spec.startswith("mactahoe:"):
            src = mactahoe / f"{spec[9:]}.svg" if mactahoe else None
            if src and src.is_file():
                wanted[file] = (src, True)
            else:
                skipped[name] = "map.toml asks for MacTahoe, which has no such icon here"
        elif spec:
            skipped[name] = f"unknown entry in map.toml: {spec}"
        elif name in defaults and mactahoe and (mactahoe / f"{defaults[name]}.svg").is_file():
            # The pack ships a stand-in for these; with MacTahoe installed, use its drawing.
            wanted[file] = (mactahoe / f"{defaults[name]}.svg", True)
        elif name not in pack:
            art = official_icon(name) if use_adapt and tools else None
            svg = adapt(art) if art else None
            if svg:
                out = CACHE / "adapted" / file
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(svg)
                wanted[file] = (out, False)
            else:
                skipped[name] = "the app keeps its own icon"
    return wanted, skipped


def cmd_sync(args):
    if args.auto and active_set() != "tahoe-local":
        return 0
    if LOCAL_SET.is_symlink() or (LOCAL_SET / ".git").exists():
        raise Fail(f"{LOCAL_SET} is a link or a git clone; this tool only writes a plain folder of its own")
    manifest = load_manifest()
    owned = manifest.get("local", {})
    wanted, skipped = compose(not args.no_mactahoe, not args.no_adapt)
    write, remove, kept = plan_dir(LOCAL_SET, wanted, owned)
    show_plan(write, remove, kept)
    for name, why in sorted(skipped.items()):
        say(f"  ? {name}: {why}")
    switch = args.set and active_set() != "tahoe-local"
    if args.dry_run:
        say(f"Dry run: {len(write)} to write, {len(remove)} to remove.")
        return 0
    if write or remove or switch:
        say(f"Backup: {backup('sync')}")
        apply_plan(LOCAL_SET, write, remove, owned, manifest, "local")
        if THEME.is_dir():
            write_theme()
        if switch:
            use_set("tahoe-local")
        elif active_set() == "tahoe-local":
            redraw()
    say(f"{len(wanted)} icons in tahoe-local, {len(write)} written, {len(remove)} removed, {len(skipped)} left as they were.")
    if active_set() != "tahoe-local":
        say("Not selected yet. Use: tahoe-icons sync --set")
    return 0


def cmd_audit(args):
    folder = SETS / active_set()
    drawn = {p.stem for p in folder.glob("*.svg")} if folder.is_dir() else set()
    pack = pack_icons()
    rows = []
    for a in inventory():
        icon = a["icon"]
        if not icon:
            status = "no Icon= line"
        elif "/" in icon:
            status = "absolute path (no icon set can change it)"
        elif icon.endswith("-symbolic"):
            status = "symbolic"
        elif icon in drawn:
            status = "covered"
        elif icon in pack:
            status = "in the pack, set not selected"
        elif official_icon(icon):
            status = "own icon"
        else:
            status = "no icon found in hicolor or pixmaps"
        rows.append({"id": a["id"], "name": a["name"], "icon": icon.replace(str(HOME), "~"), "status": status})
    broken = [p.name for p in folder.glob("*.svg") if not p.exists()] if folder.is_dir() else []
    shadow = sorted({p.stem for p in (HOME / ".icons").glob("**/apps/**/*.svg") if p.stem in drawn})
    if args.json:
        print(json.dumps({"set": active_set(), "apps": rows, "broken": broken, "shadowed_by_dot_icons": shadow}, indent=1))
    else:
        say(f"Selected set: {active_set()}   {len(rows)} visible launchers")
        for status in sorted({r["status"] for r in rows}):
            found = [r for r in rows if r["status"] == status]
            say(f"\n{status}: {len(found)}")
            if status != "covered":
                for r in found:
                    say(f"  {r['name']}  (id {r['id']}, Icon={r['icon']})")
        for name in broken:
            say(f"  broken link in the set: {name}")
        if shadow:
            say(f"\n~/.icons overrides {len(shadow)} of these icons; the shell reads it first: {', '.join(shadow[:8])}")
    return 1 if broken else 0


def cmd_preview(args):
    folder = Path(args.folder) if args.folder else SETS / active_set()
    if not folder.is_dir():
        folder = ROOT
    out = Path(args.output) if args.output else CACHE / "preview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    if shutil.which("omarchy-icons-preview"):
        r = run("omarchy-icons-preview", folder, out)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            pngs = []
            for p in sorted(folder.glob("*.svg")):
                png = Path(tmp) / f"{p.stem}.png"
                if not run("rsvg-convert", "-w", 128, "-h", 128, p, "-o", png).returncode:
                    pngs.append(png)
            r = run("magick", "montage", *pngs, "-background", "#1a1b26", "-geometry", "+12+12", "-tile", "9x", out)
    if r.returncode:
        raise Fail(f"preview failed: {r.stderr.strip()}")
    say(str(out))
    return 0


# ------------------------------------------------------------ opt-in extras

def write_theme():
    """A Freedesktop theme of links into tahoe-local, for launchers that follow GTK or Qt."""
    manifest = load_manifest()
    owned = manifest.get("theme", {})
    names = sorted(p.name for p in LOCAL_SET.glob("*.svg"))
    index = CACHE / "index.theme"
    index.parent.mkdir(parents=True, exist_ok=True)
    index.write_text("[Icon Theme]\nName=Omarchy Tahoe\nComment=Tahoe icons for Omarchy\nInherits=hicolor\n"
                     "Directories=apps/scalable\n\n[apps/scalable]\nContext=Applications\nType=Scalable\n"
                     "Size=64\nMinSize=8\nMaxSize=1024\n")
    wanted = {"index.theme": (index, False)}
    wanted.update({f"apps/scalable/{n}": (Path(os.path.relpath(LOCAL_SET / n, THEME / "apps/scalable")), True) for n in names})
    write, remove, kept = plan_dir(THEME, wanted, owned)
    apply_plan(THEME, write, remove, owned, manifest, "theme")
    os.utime(THEME)


def cmd_theme(args):
    if not LOCAL_SET.is_dir():
        raise Fail("run `tahoe-icons sync` first")
    if args.dry_run:
        say(f"Would write {THEME}. No desktop setting is changed.")
        return 0
    backup("theme")
    write_theme()
    say(f"Theme written to {THEME}. Choose 'Omarchy Tahoe' in the app or settings that need it.")
    return 0


UNIT_NAMES = ("omarchy-tahoe-icons.path", "omarchy-tahoe-icons.service")


def watch_disable():
    if not (UNITS / UNIT_NAMES[0]).exists():
        return
    run("systemctl", "--user", "disable", "--now", UNIT_NAMES[0])
    for unit in UNIT_NAMES:
        (UNITS / unit).unlink(missing_ok=True)
    run("systemctl", "--user", "daemon-reload")


def unit_quote(path):
    return str(path).replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%")


def cmd_watch(args):
    if args.action == "disable":
        say("Disabling the watch")
        if not args.dry_run:
            watch_disable()
        return 0
    folders = [DATA / "applications", Path("/usr/share/applications"), Path("/usr/local/share/applications"),
               DATA / "flatpak/exports/share/applications", Path("/var/lib/flatpak/exports/share/applications")]
    path_unit = ("[Unit]\nDescription=Watch for new apps (Tahoe icons)\n\n[Path]\n"
                 + "".join(f"PathChanged={str(f).replace('%', '%%')}\n" for f in folders if f.is_dir())
                 + "\n[Install]\nWantedBy=default.target\n")
    service = ("[Unit]\nDescription=Cover new apps with Tahoe icons\n\n[Service]\nType=oneshot\n"
               "ExecStartPre=/usr/bin/sleep 8\n"
               f'ExecStart=/usr/bin/python3 -B "{unit_quote(ROOT / "tools/tahoe_icons.py")}" sync --auto\n'
               "Nice=15\nIOSchedulingClass=idle\n")
    say(f"Will write {UNITS}/{UNIT_NAMES[0]} and .service, and enable the path unit.")
    if args.dry_run:
        return 0
    UNITS.mkdir(parents=True, exist_ok=True)
    (UNITS / UNIT_NAMES[0]).write_text(path_unit)
    (UNITS / UNIT_NAMES[1]).write_text(service)
    run("systemctl", "--user", "daemon-reload")
    r = run("systemctl", "--user", "enable", "--now", UNIT_NAMES[0])
    if r.returncode:
        raise Fail(f"systemd: {r.stderr.strip()}")
    return 0


def set_icon_line(path, value):
    lines, inside, out = path.read_text().splitlines(keepends=True), False, []
    for line in lines:
        if line.startswith("["):
            inside = line.strip() == "[Desktop Entry]"
        if inside and line.startswith("Icon="):
            line = f"Icon={value}\n"
        out.append(line)
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text("".join(out))
    shutil.copymode(path, tmp)
    tmp.replace(path)


def launchers_restore(dry_run):
    """Put back the Icon= lines we replaced, only where ours is still there."""
    manifest = load_manifest()
    for file, change in list(manifest.get("launchers", {}).items()):
        path = Path(file)
        if path.is_file() and read_entry(path).get("Icon") == change["new"]:
            say(f"  ~ {path.name}: Icon={change['old']}")
            if not dry_run:
                set_icon_line(path, change["old"])
        if not dry_run:
            manifest["launchers"].pop(file)
    if not dry_run:
        save_manifest(manifest)


def cmd_launchers(args):
    mine = [a for a in inventory() if a["icon"].startswith("/") and a["path"].is_relative_to(DATA / "applications")]
    if args.action == "restore":
        launchers_restore(args.dry_run)
        return 0
    if args.action == "list":
        for a in mine:
            say(f"  {a['id']}: Icon={a['icon']}")
        say(f"{len(mine)} of your launchers name a file, which no icon set can change.")
        return 0
    app = next((a for a in mine if a["id"] == args.id), None)
    if not app:
        raise Fail("give the id of one launcher from `tahoe-icons launchers list`")
    name = args.icon or app["id"].lower()
    if not safe_name(name):
        raise Fail(f"not an icon name: {name}")
    say(f"  ~ {app['path']}: Icon={app['icon']} -> Icon={name}")
    if args.dry_run or not confirm("Change this launcher?", args):
        return 0
    manifest = load_manifest()
    manifest.setdefault("launchers", {})[str(app["path"])] = {"old": app["icon"], "new": name}
    save_manifest(manifest)
    set_icon_line(app["path"], name)
    return 0


# --------------------------------------------------------------- commands

def main(argv=None):
    ap = argparse.ArgumentParser(prog="tahoe-icons", description="Optional tools for the Tahoe icon set for Omarchy.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help_, dry=True, yes=False):
        p = sub.add_parser(name, help=help_, description=help_)
        p.set_defaults(fn=fn)
        if dry:
            p.add_argument("--dry-run", action="store_true", help="show what would change and change nothing")
        if yes:
            p.add_argument("--yes", "-y", action="store_true", help="do not ask; for scripts")
        return p

    p = add("install", cmd_install, "copy the pack into Omarchy's icon sets (manual install)")
    p.add_argument("--set", action="store_true", help="also select the set")
    p.add_argument("--with-tools", action="store_true", help="also put the tahoe-icons command in ~/.local/bin")
    add("uninstall", cmd_uninstall, "remove what these tools wrote", yes=True)
    p = add("sync", cmd_sync, "build tahoe-local: the pack, your overrides and icons for your other apps")
    p.add_argument("--set", action="store_true", help="select tahoe-local")
    p.add_argument("--no-mactahoe", action="store_true", help="keep the pack's stand-ins even if MacTahoe is installed")
    p.add_argument("--no-adapt", action="store_true", help="do not put apps' own icons on a tile")
    p.add_argument("--auto", action="store_true", help=argparse.SUPPRESS)
    p = add("audit", cmd_audit, "list launchers and how their icons resolve", dry=False)
    p.add_argument("--json", action="store_true")
    p = add("preview", cmd_preview, "draw a contact sheet of a set", dry=False)
    p.add_argument("--folder", help="set folder (default: the selected set)")
    p.add_argument("--output", help="PNG to write")
    p = add("rollback", cmd_rollback, "undo the last change")
    p.add_argument("--list", action="store_true")
    p.add_argument("--to", help="restore a backup from --list")
    p = add("watch", cmd_watch, "run sync when apps are installed (systemd user unit)")
    p.add_argument("action", choices=["enable", "disable"])
    add("theme", cmd_theme, "also publish tahoe-local as a Freedesktop icon theme")
    p = add("launchers", cmd_launchers, "launchers whose Icon= is a file path", yes=True)
    p.add_argument("action", choices=["list", "apply", "restore"])
    p.add_argument("id", nargs="?")
    p.add_argument("--icon", help="icon name to write (default: the launcher id in lower case)")

    args = ap.parse_args(argv)
    if os.geteuid() == 0:
        print("tahoe-icons installs into your home folder; do not run it with sudo.", file=sys.stderr)
        return 2
    if sys.version_info < (3, 11):
        print("Python 3.11 or newer is needed.", file=sys.stderr)
        return 2
    try:
        if args.cmd in ("audit", "preview") or getattr(args, "dry_run", False):
            return args.fn(args)
        STATE.mkdir(parents=True, exist_ok=True)
        with open(STATE / "lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            return args.fn(args)
    except (Fail, OSError) as e:
        print(f"error: {e}".replace(str(HOME), "~"), file=sys.stderr)
        if args.cmd in ("install", "sync", "uninstall"):
            print("Nothing outside this tool's files was touched; `tahoe-icons rollback` undoes a partial change.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
