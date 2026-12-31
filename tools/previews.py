#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Draws preview.png and docs/images/ from the icons in the repository. Needs rsvg-convert.

Nothing is read from the desktop: no wallpaper, no window, no file of yours. The
dock and launcher pictures are illustrations, not screenshots.
"""
import base64
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/images"
FONT = "Adwaita Sans, Inter, sans-serif"
FEATURED = ["omarchy-terminal", "omarchy-browser", "folio", "omawrite", "nvim", "obsidian", "omarchy-discord", "omarchy-spotify",
            "chatgpt", "claude-desktop", "google-chrome", "youtube", "whatsapp", "google-photos", "google-maps", "basecamp",
            "signed", "hype", "omacut", "omaview", "foot", "herdr", "mpv", "libreoffice-startcenter"]
# Pictures that stand for the project itself carry no company logo.
PROJECT = ["omarchy-terminal", "omarchy-browser", "folio", "omawrite", "nvim", "mpv", "signed", "hype",
           "omacut", "omaview", "foot", "herdr", "noctalia", "aether", "flowtunes", "omasettings"]
DOCK = ["omarchy-terminal", "google-chrome", "folio", "omawrite", "claude-desktop", "omarchy-spotify", "obsidian", "omarchy-discord", "omasettings"]
LAUNCHER = [("omawrite", "Omawrite"), ("folio", "Files"), ("omarchy-terminal", "Terminal"), ("nvim", "Neovim"),
            ("obsidian", "Obsidian"), ("omarchy-discord", "Discord")]


def icon(name, x, y, size, folder=ROOT):
    data = base64.b64encode((folder / f"{name}.svg").read_bytes()).decode()
    return f'<image x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}" href="data:image/svg+xml;base64,{data}"/>'


def text(x, y, s, size, fill, weight=400, anchor="middle"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x:g}" y="{y:g}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


def render(path, w, h, body, stops=("#232946", "#0f1221"), scale=1):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<defs><linearGradient id="back" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{stops[0]}"/>'
           f'<stop offset="1" stop-color="{stops[1]}"/></linearGradient></defs>'
           f'<rect width="{w}" height="{h}" fill="url(#back)"/>{body}</svg>')
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".svg") as f:
        f.write(svg)
        f.flush()
        subprocess.run(["rsvg-convert", "--unlimited", "-z", str(scale), f.name, "-o", str(path)], check=True)


def grid(names, x, y, cols, size, gap, **kw):
    return "".join(icon(n, x + (i % cols) * (size + gap), y + (i // cols) * (size + gap), size, **kw) for i, n in enumerate(names))


def centered(w, cols, size, gap):
    return (w - cols * size - (cols - 1) * gap) / 2


def labelled(path, names, ink, stops, cols=8):
    w, cw, ch = 1600, 190, 180
    h = 40 + ch * -(-len(names) // cols)
    x0 = (w - cols * cw) / 2
    body = "".join(
        icon(n, x0 + (i % cols) * cw + 39, 30 + (i // cols) * ch, 112)
        + text(x0 + (i % cols) * cw + 95, 30 + (i // cols) * ch + 134, n if len(n) < 24 else n[:22] + "…", 15, ink)
        for i, n in enumerate(names))
    render(path, w, h, body, stops)


def main():
    if not shutil.which("rsvg-convert"):
        sys.exit("rsvg-convert is needed (package librsvg)")
    names = sorted((p.stem for p in ROOT.glob("*.svg")), key=str.lower)

    render(ROOT / "preview.png", 1920, 1080, grid(FEATURED, centered(1920, 8, 168, 44), 244, 8, 168, 44))

    body = grid(PROJECT[:9],
                centered(1600, 9, 118, 30), 250, 9, 118, 30)
    body += text(800, 130, "Tahoe Icons for Omarchy", 66, "#ffffff", 700)
    body += text(800, 180, "A macOS Tahoe-inspired icon set, for the native Omarchy icon sets", 24, "#aab2d5")
    render(OUT / "banner.png", 1600, 440, body)

    render(OUT / "hero.png", 1600, 640, grid(FEATURED, centered(1600, 8, 132, 46), 66, 8, 132, 46))
    labelled(OUT / "gallery.png", names, "#d9def0", ("#262a33", "#262a33"))
    labelled(OUT / "preview-dark.png", FEATURED, "#d9def0", ("#1a1b26", "#1a1b26"))
    labelled(OUT / "preview-light.png", FEATURED, "#2b2d35", ("#f2f2f5", "#f2f2f5"))

    body = text(640, 132, "Tahoe Icons for Omarchy", 58, "#ffffff", 700)
    body += text(640, 178, f"{len(names)} icons · native icon set · independent project", 24, "#aab2d5")
    body += grid(PROJECT, centered(1280, 8, 108, 30), 250, 8, 108, 30)
    render(OUT / "social-preview.png", 1280, 640, body)

    w, n, size, gap = 1200, len(DOCK), 100, 18
    x0 = centered(w, n, size, gap)
    body = (f'<rect x="{x0 - 22}" y="74" width="{n * size + (n - 1) * gap + 44}" height="140" rx="36" fill="#fff" fill-opacity=".14" stroke="#fff" stroke-opacity=".28"/>'
            + grid(DOCK, x0, 92, n, size, gap)
            + "".join(f'<circle cx="{x0 + i * (size + gap) + size / 2}" cy="201" r="3.5" fill="#fff" opacity=".8"/>' for i in (0, 1, 4))
            + text(600, 278, "Illustration of a dock, not a screenshot", 18, "#d8defa"))
    render(OUT / "dock.png", w, 300, body, ("#3b4a7a", "#7b5a92"))

    body = ('<rect x="240" y="44" width="720" height="560" rx="22" fill="#1a1b26" stroke="#7aa2f7" stroke-width="2"/>'
            + text(276, 100, "Search apps…", 24, "#7f86a8", anchor="start")
            + '<path d="M270 126H930" stroke="#fff" stroke-opacity=".12"/>')
    for i, (name, label) in enumerate(LAUNCHER):
        y = 146 + i * 72
        if i == 0:
            body += f'<rect x="262" y="{y - 6}" width="676" height="68" rx="14" fill="#fff" fill-opacity=".09"/>'
        body += icon(name, 280, y, 56) + text(356, y + 36, label, 23, "#e6e9f5", anchor="start")
    body += text(600, 640, "Illustration of a launcher, not a screenshot", 18, "#d8defa")
    render(OUT / "launcher.png", 1200, 664, body, ("#3b4a7a", "#7b5a92"))

    before_after(names)
    print(f"images written to {OUT}")


def before_after(names):
    """Omarchy's default set (Papercraft, MIT) beside this one. Needs an Omarchy install."""
    source = Path("/usr/share/omarchy/icons/papercraft")
    theme = Path("/usr/share/omarchy/themes/tokyo-night")
    if not (source.is_dir() and theme.is_dir() and shutil.which("omarchy-theme-set-templates")):
        print("Omarchy not found: docs/images/before-after.png left as it is")
        return
    both = [n for n in FEATURED if (source / f"{n}.svg.tpl").exists()][:18]
    with tempfile.TemporaryDirectory() as tmp:
        src, out = Path(tmp) / "in", Path(tmp) / "out"
        src.mkdir()
        out.mkdir()
        for n in both:
            shutil.copy(source / f"{n}.svg.tpl", src)
        subprocess.run(["omarchy-theme-set-templates", "--icons", str(theme), str(out), str(src)], check=True)
        body = text(800, 58, "Omarchy default (Papercraft, Tokyo Night)  →  Tahoe", 28, "#ffffff", 600)
        for i, n in enumerate(both):
            x, y = 60 + (i % 6) * 252, 96 + (i // 6) * 150
            body += (icon(n, x, y, 96, out) + text(x + 114, y + 56, "→", 24, "#7f86a8") + icon(n, x + 132, y, 96)
                     + text(x + 114, y + 122, n, 15, "#aab2d5"))
        render(OUT / "before-after.png", 1600, 560, body, ("#1a1b26", "#1a1b26"))


if __name__ == "__main__":
    main()
