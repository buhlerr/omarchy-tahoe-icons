#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Draws the icons of this set into the repository root.

Every icon shares MacTahoe's grid: a 64 unit canvas with a 56 unit tile at 4,4,
corner radius 13, a hairline of light on the edge and a soft contact shadow.

QtSvg draws these in Vicinae and the Omarchy shell. It ignores clip-path, so
nothing here uses one; artwork that reaches the edge follows the tile's own
outline instead, or goes through a mask, which QtSvg does support.
"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import glyphs as G  # noqa: E402


OUT = ROOT  # Omarchy reads a set's drawings from the top of the repository
VENDOR = ROOT / "tools" / "vendor"
ICONS = {}
TILE_MASK = ('<mask id="tm" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64">'
             '<rect x="4" y="4" width="56" height="56" rx="13" fill="#fff"/></mask>')

def lin(id_, stops, x1=0, y1=0, x2=0, y2=1, user=False):
    units = ' gradientUnits="userSpaceOnUse"' if user else ""
    body = "".join(
        f'<stop offset="{i / (len(stops) - 1):g}" stop-color="{c}"/>' for i, c in enumerate(stops)
    )
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{units}>{body}</linearGradient>'

def tile(name, bg, art, defs="", diagonal=False, rim=.55, shadow=True):
    """bg: gradient stops top to bottom. art: SVG drawn over the tile."""
    x2, y2 = (1, 1) if diagonal else (0, 1)
    drop = (
        '<g fill="#000"><rect x="2.6" y="3.6" width="58.8" height="58.8" rx="14.4" opacity=".05"/>'
        '<rect x="3.1" y="4.1" width="57.8" height="57.6" rx="13.9" opacity=".07"/>'
        '<rect x="3.6" y="4.5" width="56.8" height="56.3" rx="13.4" opacity=".1"/></g>'
    ) if shadow else ""
    ICONS[name] = (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="64" height="64" viewBox="0 0 64 64">\n'
        f'<defs>{lin("bg", bg, x2=x2, y2=y2)}'
        '<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="{rim}"/>'
        f'<stop offset=".35" stop-color="#fff" stop-opacity="{rim * .2:.3f}"/>'
        f'<stop offset=".65" stop-color="#fff" stop-opacity="{rim * .2:.3f}"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="{rim * .8:.3f}"/></linearGradient>{defs}</defs>\n'
        f'{drop}\n<rect x="4" y="4" width="56" height="56" rx="13" fill="url(#bg)"/>\n{art}\n'
        '<rect x="4.4" y="4.4" width="55.2" height="55.2" rx="12.6" fill="none" stroke="url(#rim)" stroke-width=".8"/>\n'
        '</svg>\n'
    )

def lift(art, dy=.9, opacity=.2):
    """art given as a function of its paint, drawn once as a shadow and once for real."""
    return f'<g opacity="{opacity}" transform="translate(0 {dy})">{art("#000")}</g>{art(None)}'

def glyph(d, fill, scale, tx, ty, dy=.9, opacity=.2, extra=""):
    def draw(paint):
        return f'<path d="{d}" fill="{paint or fill}" transform="translate({tx} {ty}) scale({scale})" {extra}/>'
    return lift(draw, dy, opacity)

def rect(x, y, w, h, r, fill, more=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}" {more}/>'

def card(x, y, w, h, r, fill, opacity=.22):
    return rect(x, y + 1, w, h, r, "#000", f'opacity="{opacity}"') + rect(x, y, w, h, r, fill)

def lines(pts, stroke, width, more=""):
    return (f'<path d="{pts}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" {more}/>')

# --- Assistants -----------------------------------------------------------
tile("chatgpt", ["#ffffff", "#ececef"], glyph(G.BLOSSOM, "#0d0d0d", 1.5, 14, 14, opacity=.12))

tile("claude-desktop", ["#e58f70", "#cc6243"], glyph(G.CLAUDE, "#fff8f1", .145, 13.4, 13.4))

# Claude Code: the same spark as a prompt in a terminal, with a block cursor.
tile("omarchy-agent-claude", ["#3d3935", "#191715"],
     glyph(G.CLAUDE, "#e27d5c", .108, 11.6, 18.2, opacity=.45)
     + rect(43.2, 23, 7.4, 18, 1.8, "#f6efe6"), rim=.4)

tile("engineering.super.app", ["#ffffff", "#dcdce0"],
     '<circle cx="32" cy="32.8" r="17.4" fill="#000" opacity=".1"/>'
     '<circle cx="32" cy="32" r="17.2" fill="url(#ring)"/><circle cx="32" cy="32" r="13.6" fill="url(#lens)"/>',
     lin("ring", ["#55555a", "#1f1f22"]) + lin("lens", ["#d9d9dd", "#ffffff"]))

# --- Google ---------------------------------------------------------------
tile("google-contacts", ["#5a9dff", "#1a66e0"],
     lift(lambda p: f'<g fill="{p or "#fff"}"><circle cx="32" cy="24.6" r="7.6"/>'
                    '<path d="M17.4 45.4c0-7 7.4-10.6 14.6-10.6s14.6 3.6 14.6 10.6v.4a2.2 2.2 0 0 1-2.2 2.2H19.6a2.2 2.2 0 0 1-2.2-2.2z"/></g>'))


# The pin outline is Omarchy's (MIT); the coloured bands are cut out of it with a mask.
PIN = "M12 .6C7.600 .6 4.200 4 4.200 8.300c0 2.600 1 4.400 2.600 6.400C8.900 17.300 10.800 19.700 12 23.400c1.200-3.700 3.100-6.100 5.200-8.700 1.600-2 2.600-3.800 2.600-6.400C19.800 4 16.400 .6 12 .6z"
PIN_MASK = (f'<mask id="pm" maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24"><path d="{PIN}" fill="#fff"/>'
            '<circle cx="12" cy="8.200" r="2.900" fill="#000"/></mask>')


def pin():
    bands = [("#34a853", "M0 0H24V24H0Z"), ("#fbbc04", "M12 8.200 2 20.200H5.800L14.600 9.600Z"),
             ("#4285f4", "M12 8.200 19 0H22.660L15.800 8.200Z"), ("#1a73e8", "M12 8.200 2.500 0H19Z"),
             ("#ea4335", "M12 8.200 2.500 0H0V22.600Z")]
    return '<g mask="url(#pm)">' + "".join(f'<path d="{d}" fill="{c}"/>' for c, d in bands) + "</g>"


# A pale street map under the pin; its blocks stop short of the tile's corners.
tile("google-maps", ["#f7fafc", "#dfe7ee"],
     '<g mask="url(#tm)"><path d="M4 38 24 60H17A13 13 0 0 1 4 47Z" fill="#bfe6c8"/>'
     '<path d="M44 4H47A13 13 0 0 1 60 17V25Z" fill="#b5dcff"/>'
     '<path d="M4 27 37 60M27 4 60 37M4 21 21 4M36 60 60 36" stroke="#fff" stroke-width="3.4" fill="none"/></g>'
     '<ellipse cx="32" cy="52.2" rx="6.4" ry="1.7" fill="#000" opacity=".2"/>'
     f'<g transform="translate(11.6 12) scale(1.7)">{pin()}</g>', TILE_MASK + PIN_MASK)

tile("google-messages", ["#f4f8ff", "#cfdfff"],
     lift(lambda p: f'<g transform="translate(12.6 13.2) scale(1.62)"><path fill="{p or "#5b8dff"}" '
                    'd="M8 1h8a8 8 0 0 1 0 16.500h-3.600l-5.500 5.700a.8.8 0 0 1-1.400-.600v-5.500A8.200 8.200 0 0 1 8 1z"/></g>')
     + '<g transform="translate(12.6 13.2) scale(1.62)"><path fill="#0b57d0" d="M9 4.700h7.300a4.650 4.650 0 0 1 0 9.300H9a4.650 4.650 0 0 1 0-9.300z"/></g>')

tile("google-photos", ["#ffffff", "#ebecef"],
     lift(lambda p: f'<path fill="{p or "#ea4335"}" d="M32 13A9.500 9.500 0 0 1 32 32Z"/>'
                    f'<path fill="{p or "#fbbc04"}" d="M13 32A9.500 9.500 0 0 1 32 32Z"/>'
                    f'<path fill="{p or "#4285f4"}" d="M32 32A9.500 9.500 0 0 0 51 32Z"/>'
                    f'<path fill="{p or "#34a853"}" d="M32 32A9.500 9.500 0 0 0 32 51Z"/>', opacity=.14))

# --- Web apps -------------------------------------------------------------
_s = 56 / 344
tile("basecamp", ["#9cc8f5", "#e4f1fd"],
     f'<g transform="translate({4 - 84 * _s:.4f} {4 - 84 * _s:.4f}) scale({_s:.5f})">'
     '<path d="M84 290C101 256 127 230 153 232C187 234 204 286 243 286C282 286 316 170 364 167C389 166 415 191 428 213V348A80 80 0 0 1 348 428H164A80 80 0 0 1 84 348Z" fill="url(#hill)"/>'
     '<path d="M153 232C187 234 204 286 243 286C282 286 316 170 364 167C342 213 308 333 247 338C196 340 179 269 153 232Z" fill="#1f7a2c" opacity=".55"/></g>',
     lin("hill", ["#7ecb6d", "#3f9e42"]))

tile("hey", ["#4318ff", "#9a4bd0", "#ff8f73"], glyph(G.HEY, "#ffffff", 1.5, 14.4, 14, opacity=.18),
     diagonal=True)
ICONS["hey"] = ICONS["hey"].replace('id="bg" x1="0" y1="0" x2="1" y2="1"', 'id="bg" x1="0" y1="1" x2="1" y2="0"')

tile("omarchy-agent", ["#8fa2ff", "#4b46dd"], glyph(G.ROBOT, "#ffffff", 1.62, 12.56, 12.2))

# --- Omarchy's own apps ---------------------------------------------------
tile("folio", ["#6fd0ff", "#1b7df0"],
     '<path d="M13.500 21.500a3.500 3.500 0 0 1 3.500-3.500h9.200c1 0 1.900.4 2.500 1.100l2.100 2.400H47a3.500 3.500 0 0 1 3.500 3.500V44H13.500Z" fill="#d3ecff"/>'
     + rect(17.5, 24.5, 29, 16, 1.6, "#ffffff")
     + rect(20.5, 27.2, 13, 1.7, .85, "#9db8d2")
     + '<rect x="12.500" y="31" width="39" height="17.600" rx="3.600" fill="#003a80" opacity=".22"/>'
     + rect(12.5, 30, 39, 17.6, 3.6, "url(#front)") + rect(16.5, 42.4, 9.5, 1.7, .85, "#2f8df0", 'opacity=".55"'),
     lin("front", ["#ffffff", "#cbe6ff"]))

tile("omawrite", ["#ffd95e", "#f59f0a"],
     card(17.5, 12.5, 29, 39, 3, "url(#page)")
     + rect(21.5, 17, 16, 4, 1.6, "#3d7df5")
     + "".join(rect(21.5, y, w, 1.9, .95, "#9aa1ad") for y, w in ((25.6, 21), (30, 18.5), (34.4, 14.5), (41, 10)))
     + rect(34, 37, 2.8, 9.6, 1.4, "#8b5cf6"), lin("page", ["#ffffff", "#f1f2f5"]))

tile("signed", ["#6fdc9b", "#189a5d"],
     card(16, 12.5, 29, 39, 3, "url(#page)")
     + rect(20, 17.4, 17, 1.9, .95, "#9aa1ad") + rect(20, 21.8, 20.5, 1.9, .95, "#c6cad2")
     + lines("M20.500 41C22 35.600 23.900 29.600 26 31C28.200 32.400 24.300 40.400 26.700 40.600C29.100 40.800 30 34 32.600 34C35.200 34 32.200 38.900 34.800 38.900C37 38.900 38 36.500 41 34.400", "#2f6df0", 2.3)
     + rect(20, 45, 18, 1.5, .75, "#9aa1ad")
     + '<path d="M38.500 44.700 42 41h7.600a1.600 1.600 0 0 1 1.600 1.600v5.200a1.600 1.600 0 0 1-1.600 1.600H42Z" fill="#000" opacity=".2"/>'
     + '<path d="M38.500 43.700 42 40h7.600a1.600 1.600 0 0 1 1.600 1.600v5.200a1.600 1.600 0 0 1-1.600 1.600H42Z" fill="#ff7a59"/>',
     lin("page", ["#ffffff", "#f1f2f5"]))

tile("plain", ["#343a4d", "#161821"],
     "".join(rect(11, y, 3, 2.2, 1.1, "#5b647d") for y in (15.6, 22.4, 29.2, 36, 42.8))
     + "".join(rect(18, y - .5, w, 3.2, 1.6, "#6ea8ff") for y, w in ((15.6, 12), (22.4, 16.5), (36, 9), (42.8, 14.5)))
     + "".join(rect(x, y, w, 2.2, 1.1, "#d9def0") for x, y, w in ((32.5, 15.6, 17), (37, 22.4, 9.5), (29.5, 36, 13)))
     + rect(18, 29.2, 25.5, 2.2, 1.1, "#6d7690") + rect(35, 39.2, 3, 9.6, 1.5, "#c79bff"), rim=.4)

tile("hype", ["#ff9d6c", "#f0486e"],
     rect(17, 16.4, 30, 16, 2.4, "#ffffff", 'opacity=".45"') + rect(14.5, 19.6, 35, 18, 2.6, "#ffffff", 'opacity=".72"')
     + card(11.5, 23.4, 41, 24, 3, "url(#slide)")
     + lines("M20 28.400 18.900 37.200M24.200 28.400 23.100 37.200M17.200 31.200H25.600M16.600 34.500H25", "#f0486e", 1.9)
     + rect(29, 31, 18.5, 3.4, 1.7, "#3a3c4a") + rect(16.5, 40, 31, 1.8, .9, "#a4a8b5")
     + rect(16.5, 43.2, 21, 1.6, .8, "#cfd2da"), lin("slide", ["#ffffff", "#f0f1f5"]))

tile("omacut", ["#4d5468", "#1d202b"],
     rect(8.5, 20, 47, 24.6, 3, "#0d0f16")
     + "".join(rect(x, y, 3.6, 2.2, .8, "#6a7288") for x in (11.6, 18.6, 25.6, 34.8, 41.8, 48.8) for y in (22, 40.6))
     + rect(10.8, 26, 7, 12.8, 1.2, "#59617a") + rect(46.2, 26, 7, 12.8, 1.2, "#59617a")
     + rect(22.6, 26, 9, 12.8, 1.2, "url(#frame)") + rect(32.6, 26, 9, 12.8, 1.2, "url(#frame)")
     + rect(18.8, 16.6, 3.4, 32, 1.7, "#000", 'opacity=".35"') + rect(41.8, 16.6, 3.4, 32, 1.7, "#000", 'opacity=".35"')
     + rect(18.8, 15.8, 3.4, 32, 1.7, "#ffd426") + rect(41.8, 15.8, 3.4, 32, 1.7, "#ffd426"),
     lin("frame", ["#8fdcff", "#3f8dff"]), rim=.4)

tile("omasnap", ["#45dccb", "#0b86a8"],
     rect(12, 15, 34, 24, 2.6, "#07344a", 'opacity=".55"')
     + rect(15.4, 18.6, 12, 1.8, .9, "#fff", 'opacity=".55"') + rect(15.4, 22, 8, 1.8, .9, "#fff", 'opacity=".35"')
     + card(25, 26, 23, 19, 2.2, "#ffffff")
     + '<path d="M27.500 42.500V39.500L33 34.500 37 38 40.500 35 45.500 39.500V42.500Z" fill="#7cc8ff"/><circle cx="42.200" cy="30.800" r="1.900" fill="#ffc53d"/>'
     + lines("M21.600 29.500V24.600A2 2 0 0 1 23.600 22.600H28.500M44.500 22.600H49.400A2 2 0 0 1 51.400 24.600V29.500M51.400 41.500V46.400A2 2 0 0 1 49.400 48.400H44.500M28.500 48.400H23.600A2 2 0 0 1 21.600 46.400V41.500", "#ffffff", 1.9)
     + lines("M14 28.500 30 36M30 36 24.400 36.400M30 36 27 31.200", "#ff8a3c", 2.7))

# The media viewer's print fills the whole tile, with the play button on its corner.
tile("omaview", ["#5fa9ff", "#bcd9ff", "#ffe0b8"],
     '<circle cx="21" cy="20.500" r="5" fill="#fff6d8"/>'
     '<path d="M22 60 41.500 29.500a2 2 0 0 1 3.300-.1L60 48.500A13 13 0 0 1 47 60Z" fill="#6d86c9"/>'
     '<path d="M4 47V43L17.800 31.600a2 2 0 0 1 2.900.3L43 60H17A13 13 0 0 1 4 47Z" fill="#2f4583"/>'
     '<circle cx="45.500" cy="46.300" r="9.400" fill="#000" opacity=".25"/><circle cx="45.500" cy="45.500" r="9.400" fill="url(#btn)"/>'
     '<path d="M43.200 41.300 49.700 45.500 43.200 49.700Z" fill="#2f6df0" stroke="#2f6df0" stroke-width="1.600" stroke-linejoin="round"/>',
     lin("btn", ["#ffffff", "#e6ebf5"]))

tile("gliff", ["#b3a0ff", "#6a4be6"],
     '<path d="M28.500 41H35.500L36.600 47H27.400Z" fill="#c9cede"/>' + card(21, 46.4, 22, 3.2, 1.6, "#f2f4fb")
     + card(11.5, 15, 41, 27.4, 3.2, "url(#scr)") + rect(13.7, 17.2, 36.6, 23, 1.6, "url(#desk)")
     + '<path d="M28.400 20.600V35.400L32 32 34.700 37.500 37.900 36 35.300 30.600H40.300Z" fill="#fff" stroke="#23264a" stroke-width="1.500" stroke-linejoin="round"/>',
     lin("scr", ["#ffffff", "#dfe3f0"]) + lin("desk", ["#3e4680", "#23264a"]))

_ray = ((102, 170, 152), (150, 110, 224), (198, 150, 170), (246, 96, 180), (294, 130, 112), (342, 84, 145), (390, 150, 88))
tile("fantasi", ["#33246f", "#0c1238"],
     '<g transform="translate(32 32.6) scale(.118) translate(-260 -240)">'
     + "".join(f'<rect x="{x}" y="{y}" width="30" height="{h}" rx="15" fill="url(#ray)"/>' for x, y, h in _ray)
     + '<path d="M104 372C168 408 212 382 256 336S356 272 408 296" fill="none" stroke="#070a22" stroke-opacity=".6" stroke-width="50" stroke-linecap="round"/>'
     '<path d="M104 362C168 398 212 372 256 326S356 262 408 286" fill="none" stroke="url(#hem)" stroke-width="48" stroke-linecap="round"/></g>',
     lin("ray", ["#e3a6ff", "#7f6bff"]) + lin("hem", ["#4fd8ff", "#5f8cff"], x2=1, y2=0), rim=.4)

_wave = ((72, 0), (140, 0), (236, 0), (168, 0), (280, 1), (192, 1), (300, 1), (156, 1), (220, 1), (104, 1), (60, 1))
tile("flowtunes", ["#5fa2ff", "#7a4df0"],
     lift(lambda p: "".join(
         rect(12.6 + i * 3.6, 32 - h * .062, 2.4, h * .124, 1.2, p or ("#ffffff" if b else "#e4d0ff"))
         for i, (h, b) in enumerate(_wave)), opacity=.16))

_cols = (4, 7, 10, 6, 9, 5, 8)
tile("cliamp", ["#2e3350", "#10121d"],
     "".join(rect(13.2 + i * 5.55, 47 - r * 3.3, 4.3, 2.4, .7, "#d29bff" if r >= 7 else "#6ea8ff")
             for i, n in enumerate(_cols) for r in range(n)), rim=.4)

tile("disktree", ["#3b4258", "#171a24"],
     rect(11, 11, 42, 7.6, 2.6, "#6ea8ff") + rect(11, 20.2, 25, 32.8, 2.6, "url(#a)") + rect(11, 20.2, 25, 6.4, 2.6, "#a5e06c")
     + rect(37.6, 20.2, 15.4, 18, 2.6, "url(#b)") + rect(37.6, 20.2, 15.4, 5.6, 2.6, "#c79bff")
     + rect(37.6, 39.8, 15.4, 13.2, 2.6, "url(#c)"),
     lin("a", ["#4f9e55", "#2f7a45"]) + lin("b", ["#6c55b5", "#4b3a8c"]) + lin("c", ["#ffc86b", "#f0a03c"]), rim=.4)

tile("monologue", ["#4a4d57", "#1c1d22"],
     '<circle cx="32" cy="32.900" r="18.500" fill="#000" opacity=".3"/>'
     '<circle cx="32" cy="32" r="17.300" fill="none" stroke="#f5f5f7" stroke-width="2.400"/><circle cx="32" cy="32" r="13.600" fill="url(#dot)"/>',
     lin("dot", ["#9cc1ff", "#4f86f2"]), rim=.4)

tile("omarchy-game-vibes", ["#ff7bb8", "#8a3df0"],
     '<path d="M18.500 12.500H45.500A3.500 3.500 0 0 1 49 16V41A3 3 0 0 1 46 44H44V50A2 2 0 0 1 42 52H22A2 2 0 0 1 20 50V44H18A3 3 0 0 1 15 41V16A3.500 3.500 0 0 1 18.500 12.500Z" fill="#000" opacity=".22" transform="translate(0 1)"/>'
     '<path d="M18.500 12.500H45.500A3.500 3.500 0 0 1 49 16V41A3 3 0 0 1 46 44H44V50A2 2 0 0 1 42 52H22A2 2 0 0 1 20 50V44H18A3 3 0 0 1 15 41V16A3.500 3.500 0 0 1 18.500 12.500Z" fill="url(#cart)"/>'
     + rect(18.5, 17, 27, 22, 2, "#231942")
     + rect(22.5, 25.6, 10, 3.4, .5, "#7dffb0") + rect(25.8, 22.3, 3.4, 10, .5, "#7dffb0")
     + rect(36, 27.8, 4, 4, 2, "#ff7bb8") + rect(39.6, 22.6, 4, 4, 2, "#ffcf4a")
     + "".join(rect(23 + i * 3.9, 46, 2.3, 6, .5, "#ffcf4a") for i in range(5)),
     lin("cart", ["#ffffff", "#cfd0de"]))

tile("omarchy_iconic", ["#3a3a42", "#131316"],
     rect(13.5, 13.5, 16.4, 16.4, 4.6, "#8bc9eb") + '<circle cx="42.300" cy="21.700" r="8.200" fill="#f0c674"/>'
     '<circle cx="21.700" cy="42.300" r="8.200" fill="#c39bd0"/>'
     '<rect x="35.100" y="35.100" width="14.400" height="14.400" rx="4" fill="none" stroke="#f0f0f4" stroke-width="2.200" stroke-dasharray="3.700 2.500"/>', rim=.4)

def gear(cx, cy, r_out, r_in, teeth, hole):
    pts, step = [], 2 * math.pi / teeth
    for i in range(teeth):
        a = i * step - math.pi / 2
        for off, r in ((-.30, r_in), (-.19, r_out), (.19, r_out), (.30, r_in)):
            pts.append((cx + r * math.cos(a + off * step), cy + r * math.sin(a + off * step)))
    body = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"
    return body, f"M{cx - hole} {cy}a{hole} {hole} 0 1 0 {2 * hole} 0a{hole} {hole} 0 1 0 {-2 * hole} 0Z"

_body, _hole = gear(32, 32, 16.6, 12.4, 6, 5.4)
tile("omasettings", ["#474c63", "#15161f"],
     lift(lambda p: f'<path d="{_body}{_hole}" fill-rule="evenodd" fill="{p or "url(#gear)"}" stroke="{p or "url(#gear)"}" stroke-width="1.800" stroke-linejoin="round"/>', opacity=.35),
     lin("gear", ["#a9ccff", "#6aa3f8"]), rim=.4)

# --- Terminal and developer tools ----------------------------------------
_toes = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}"/>' for x, y, rx, ry in (
    (1934.6934, 540.29291, 2, 2.2761), (1939.0691, 543.35553, 1.6243, 1.7865), (1941.3607, 547.06903, 1.3326, 1.5),
    (1921.8835, 536.06903, 3.8098, 4.5), (1929.1934, 537.56903, 2.5, 3)))
tile("foot", ["#45403c", "#1b1a19"],
     '<g transform="translate(-.6 -96.600) scale(.555)" fill="#fbf1c7">'
     f'<path d="{G.FOOT}"/><g transform="translate(-1890.6933 -335.56903)">{_toes}</g></g>'
     + rect(33, 37.6, 14, 3, 1.5, "#fbf1c7"), rim=.4)

tile("micro", ["#5a5fe0", "#2a2d8c"], glyph(G.MU, "#ffffff", .5, 6.2, 6.6, opacity=.25))

tile("herdr", ["#ffc27a", "#e0663a"],
     f'<g mask="url(#tm)"><path d="{G.HERDR}" fill="#fff7ec" transform="translate(5.400 63) scale(.0129 -.0129)"/></g>',
     TILE_MASK)

tile("io.github.lgse.Strata", ["#4d5578", "#1b1c27"],
     '<g transform="translate(32 32) scale(.165) translate(-142 -130)">'
     '<path d="M38 82 142 22 174 40 70 100v24l104 62-32 18L38 142Z" fill="url(#m)"/>'
     '<path d="M142 88l104 60v60l-104 60-32-18 104-60v-24l-104-60Z" fill="url(#m)"/>'
     '<path d="M174 74l32-18 40 23v36l-72-41Z" fill="url(#t)"/><path d="M38 176l72 42-32 18-40-23Z" fill="url(#b)"/></g>',
     lin("m", ["#dbe3ff", "#93a9ec"], x2=1) + lin("t", ["#9ccbff", "#62a8ff"], x2=1) + lin("b", ["#9d8cff", "#6674ff"], x2=1), rim=.4)

tile("org.gitfourchette.gitfourchette", ["#12bfe9", "#4668b8"],
     lift(lambda p: '<g transform="translate(6.800 0) skewX(-12)">'
          + f'<path d="M37 18.500H29a8 8 0 0 0-8 8v2a8 8 0 0 0 8 8h4.500V28.500H29.500" fill="none" stroke="{p or "#fff"}" stroke-width="5.200" stroke-linejoin="miter"/>'
          + f'<path d="M39.200 49V28.500H54M39.200 38.500H51" fill="none" stroke="{p or "#fff"}" stroke-width="5.200" stroke-linejoin="miter"/></g>'),
     diagonal=True)

tile("org.gnome.gitg", ["#ffffff", "#e6e5e3"],
     lines("M32 60V18", "url(#y)", 3.4) + lines("M32 50C32 42 46 44 46 29", "#ed4a3f", 3.4)
     + lines("M32 54C32 46 18 48 18 35", "#3584e4", 3.4)
     + "".join(f'<circle cx="{x}" cy="{y + .8}" r="5" fill="#000" opacity=".16"/><circle cx="{x}" cy="{y}" r="5" fill="{c}"/>'
               f'<circle cx="{x - 1.4}" cy="{y - 1.5}" r="1.500" fill="#fff" opacity=".55"/>'
               for x, y, c in ((32, 16, "#f5c211"), (46, 27, "#ed4a3f"), (18, 33, "#3584e4"))),
     lin("y", ["#f5c211", "#e5a50a"], x1=32, y1=16, x2=32, y2=60, user=True))
# A butt end where the trunk leaves the tile, so it keeps to the edge.
ICONS["org.gnome.gitg"] = ICONS["org.gnome.gitg"].replace(
    'd="M32 60V18" fill="none" stroke="url(#y)" stroke-width="3.4" stroke-linecap="round"',
    'd="M32 60V18" fill="none" stroke="url(#y)" stroke-width="3.4" stroke-linecap="butt"')

tile("LimineSnapperSync", ["#33405e", "#121826"],
     lines("M34 47H13.500V22.500H21L24.500 17H33L35.500 22.500H43", "url(#cy)", 2.6)
     + lines("M39.500 29.500H46.500", "#36c5e0", 2.6) + lines("M37 35.500H49", "#f0475b", 2.6)
     + lines("M34.500 41.500H40V47H43.500", "#d8263f", 2.6)
     + '<circle cx="27" cy="34.500" r="7" fill="none" stroke="url(#ln)" stroke-width="3"/>'
     + "".join(f'<circle cx="{x}" cy="{y}" r="2" fill="#121826" stroke="{c}" stroke-width="1.800"/>' for x, y, c in (
         (45, 22.5, "#2fe0d8"), (48.6, 29.5, "#36c5e0"), (51, 35.5, "#f0475b"), (45.6, 47, "#d8263f"), (36, 47, "#6b8cff"))),
     lin("cy", ["#2fe0d8", "#6b8cff"], x1=0, y1=17, x2=0, y2=47, user=True) + lin("ln", ["#ff6b78", "#c4203a"]), rim=.4)

# --- Documents, security, media ------------------------------------------
_behind = rect(17, 12.5, 28, 37, 2.6, "#ffffff", 'opacity=".5"')
tile("org.gnome.Papers", ["#ff8a5c", "#e03a3e"],
     f'<g transform="rotate(-9 32 34)">{_behind}</g>'
     + card(17.5, 11.5, 29, 40, 2.8, "url(#page)") + rect(21.5, 16, 13, 2.6, 1.3, "#e8504a")
     + rect(21.5, 21, 21, 1.8, .9, "#b9bdc6") + rect(21.5, 24.8, 17, 1.8, .9, "#b9bdc6")
     + '<g fill="#dff0ff" fill-opacity=".75" stroke="#24262e" stroke-width="2.300"><circle cx="24.600" cy="38.500" r="6.200"/><circle cx="39.400" cy="38.500" r="6.200"/></g>'
     + lines("M30.600 37.300Q32 35.900 33.400 37.300M18.500 37 14.500 33.500M45.500 37 49.500 33.500", "#24262e", 2.3),
     lin("page", ["#ffffff", "#f0f0f3"]))

tile("pinentry", ["#5a5f6b", "#23252c"],
     lines("M24 31V24.500a8 8 0 0 1 16 0V31", "#000", 4.4, 'opacity=".25" transform="translate(0 1)"')
     + lines("M24 31V24.500a8 8 0 0 1 16 0V31", "url(#sh)", 4.4)
     + card(18, 29.5, 28, 21, 3.6, "url(#gold)", .3)
     + '<path d="M32 36a2.900 2.900 0 0 1 1.500 5.400L34.200 45.500H29.800L30.500 41.400A2.900 2.900 0 0 1 32 36Z" fill="#5a3a00" opacity=".8"/>',
     lin("sh", ["#f4f5f8", "#a4a9b5"]) + lin("gold", ["#ffdc6b", "#eda31a"]), rim=.4)

def tv(name, bg, screen, defs):
    tile(name, bg,
         lines("M26 12.500 32 19 38 12.500", "#e9ebf2", 2)
         + card(12, 18.5, 40, 28.5, 4.6, "url(#case)") + rect(15.5, 22, 26, 21.5, 3, "#14161d") + screen
         + '<circle cx="46.800" cy="27" r="2.200" fill="#6b5a3c"/><circle cx="46.800" cy="33.500" r="2.200" fill="#6b5a3c"/>'
         + rect(44.8, 38.4, 4, 1.2, .6, "#6b5a3c") + rect(44.8, 40.8, 4, 1.2, .6, "#6b5a3c")
         + rect(17.5, 47, 5, 3, 1.2, "#5d4e33") + rect(41.5, 47, 5, 3, 1.2, "#5d4e33"),
         lin("case", ["#ecdfc0", "#bfa875"]) + defs)

# qv4l2 tests video devices (colour bars); qvidcap shows the capture itself (a lens, live).
tv("qv4l2", ["#7fa3c9", "#3a5577"],
   "".join(rect(17 + i * 3.84, 23.5, 3.94, 18.5, 0, c) for i, c in enumerate(
       ("#f2f2f2", "#f5d90a", "#22c7d6", "#3dc453", "#d63bc0", "#e5383b"))), "")
tv("qvidcap", ["#8d8fe0", "#45469a"],
   '<circle cx="28.500" cy="32.700" r="7.600" fill="url(#lens)" stroke="#8fa0c2" stroke-width="1.400"/><circle cx="26" cy="30" r="1.800" fill="#fff" opacity=".7"/>'
   '<circle cx="38" cy="25.500" r="1.700" fill="#ff3b30"/>', lin("lens", ["#6f9bff", "#1b2a63"]))

tile("superwhisper", ["#3a3a3c", "#050505"],
     lines("M32 19.500 46 43.500H18Z", "url(#mt)", 7.4)
     + lines("M29.400 18.600 16 41.500", "#fff", .9, 'opacity=".5"') + lines("M19 46.300H45", "#000", .8, 'opacity=".3"'),
     lin("mt", ["#d9d9dc", "#77777b", "#a9a9ad"], x1=20, y1=16, x2=44, y2=48, user=True), rim=.4)

tile("aether", ["#30324a", "#11121b"],
     lines("M32 18.500 18.500 46", "url(#l)", 7.6) + lines("M32 18.500 45.500 46", "url(#r)", 7.6)
     + lines("M17.800 38.600C24 42.600 31 36.500 36 34.600S44 34 47 36.800", "#0b0c14", 7.6, 'opacity=".35" transform="translate(0 1)"')
     + lines("M17.800 38.600C24 42.600 31 36.500 36 34.600S44 34 47 36.800", "url(#w)", 7),
     lin("l", ["#f6ef4e", "#49cf6a", "#ff9f2e", "#f0149c"], x1=32, y1=18, x2=18, y2=46, user=True)
     + lin("r", ["#14c8a4", "#1aa0f0", "#5a4df5", "#a81ee6"], x1=32, y1=18, x2=46, y2=46, user=True)
     + lin("w", ["#f0149c", "#ff9f2e", "#f2ea4a", "#22cfa8", "#3f7bff", "#8b2cf0"], x1=17, y1=0, x2=47, y2=0, user=True), rim=.4)

def vendor(name, file, bg, box, size, dy=0, rim=.55):
    """The app's own SVG on a tile. box is the art's x, y, w, h in the file's units."""
    svg = (VENDOR / file).read_text()
    inner = re.sub(r"^.*?<svg[^>]*>", "", svg, count=1, flags=re.S).rsplit("</svg>", 1)[0]
    inner = re.sub(r"<!--.*?-->|<metadata.*?</metadata>|<sodipodi:namedview(?:[^>]*/>|.*?</sodipodi:namedview>)", "", inner, flags=re.S)
    inner = re.sub(r'\s(?:inkscape|sodipodi):[\w-]+="[^"]*"', "", inner)
    x, y, w, h = box
    s = size / max(w, h)
    tile(name, bg, f'<g transform="translate({32 - (x + w / 2) * s:.4f} {32 + dy - (y + h / 2) * s:.4f}) scale({s:.5f})">{inner}</g>', rim=rim)

vendor("noctalia", "noctalia.svg", ["#4b4f9e", "#151538"], (0, 0, 67.73, 67.73), 41, rim=.4)
vendor("com.github.PintaProject.Pinta", "com.github.PintaProject.Pinta.svg", ["#fdf6e3", "#f3cf8e"], (1, 1, 46, 46), 42)


import originals  # noqa: E402

originals.register(sys.modules[__name__])


def main():
    for name, svg in ICONS.items():
        (OUT / f"{name}.svg").write_text(svg)
    print(f"{len(ICONS)} icons drawn in {OUT}")


if __name__ == "__main__":
    main()
