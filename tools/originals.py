# SPDX-License-Identifier: GPL-3.0-only
"""Generic icons drawn for this project. No third-party logo or artwork is used.

Each stands in for a MacTahoe icon that follows Apple's own artwork; see THIRD_PARTY.md."""


def register(b):
    """b is the build_icons module: its tile() and shape helpers."""
    tile, rect, card, lines, lin, gear = b.tile, b.rect, b.card, b.lines, b.lin, b.gear
    paper = lin("page", ["#ffffff", "#f1f2f5"])

    def circle(cx, cy, r, fill, more=""):
        return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{fill}" {more}/>'

    tile("omacalc", ["#4a4d57", "#1c1d22"],
         rect(13, 12, 38, 11, 3, "#d8f0e4")
         + "".join(rect(13 + c * 9.9, 26.4 + r * 9, 8.3, 7.4, 2.2, "#ff9f2e" if c == 3 else "#e9ebf0")
                   for r in range(3) for c in range(4)), rim=.4)

    printer = (rect(20, 11.5, 24, 17, 2, "#ffffff")
               + card(11.5, 24, 41, 20, 5, "url(#body)")
               + circle(45.5, 30.5, 1.8, "#4ade80")
               + card(19, 37, 26, 15, 2, "#ffffff")
               + rect(23, 42, 18, 1.8, .9, "#b9bdc6") + rect(23, 46, 13, 1.8, .9, "#b9bdc6"))
    for name in ("printer", "cups", "document-print-preview"):
        tile(name, ["#c9ced8", "#8a93a4"], printer, lin("body", ["#5b616f", "#2f333d"]))

    drive = (card(11.5, 17, 41, 30, 6, "url(#case)") + rect(16, 36.5, 32, 6, 3, "#2b2f38")
             + circle(43.5, 39.5, 1.6, "#4ade80") + rect(19, 38.7, 12, 1.6, .8, "#6a7288"))
    tile("drive-removable-media", ["#8fa6c4", "#4d6385"], drive, lin("case", ["#f4f6fa", "#c2c8d4"]))

    tile("org.gnome.DiskUtility", ["#eef0f4", "#c6cbd5"],
         circle(32, 33, 19.5, "#000", 'opacity=".2"') + circle(32, 32, 19.5, "url(#disc)")
         + circle(32, 32, 7, "#eef0f4") + circle(32, 32, 2.6, "#59617a")
         + '<path d="M32 12.500A19.500 19.500 0 0 1 51.500 32H39A7 7 0 0 0 32 25Z" fill="#3f8dff"/>',
         lin("disc", ["#7b8294", "#454b5a"]))

    body, hole = gear(32, 32, 19.5, 15.2, 8, 7)
    tile("applications-system", ["#d5d8df", "#8d93a2"],
         f'<path d="{body}{hole}" fill-rule="evenodd" fill="url(#steel)" stroke="url(#steel)" stroke-width="1.600" stroke-linejoin="round"/>'
         + circle(32, 32, 7, "none", 'stroke="#2f333d" stroke-width="1.400" opacity=".5"'),
         lin("steel", ["#5b616f", "#2b2f38"]))

    tile("hwloc", ["#3b4258", "#171a24"],
         "".join(rect(p, 9.5, 2.6, 6, 1, "#c9cede") + rect(p, 48.5, 2.6, 6, 1, "#c9cede")
                 + rect(9.5, p, 6, 2.6, 1, "#c9cede") + rect(48.5, p, 6, 2.6, 1, "#c9cede") for p in (21.5, 30.7, 39.9))
         + rect(14.5, 14.5, 35, 35, 5, "#e9ebf0") + rect(20, 20, 11, 11, 2, "#6ea8ff") + rect(33, 20, 11, 11, 2, "#c79bff")
         + rect(20, 33, 11, 11, 2, "#a5e06c") + rect(33, 33, 11, 11, 2, "#ffc86b"), rim=.4)

    tile("map-globe", ["#9fe0c0", "#3aa9d8"],
         circle(32, 33, 19, "#000", 'opacity=".18"') + circle(32, 32, 19, "url(#page)")
         + '<g fill="none" stroke="#1f6f9f" stroke-width="2"><ellipse cx="32" cy="32" rx="8.500" ry="17.500"/>'
           '<circle cx="32" cy="32" r="17.500"/><path d="M15 27H49M15 39H49"/></g>', paper)

    tile("omarchy-browser", ["#5cc3ff", "#1b62e6"],
         card(10.5, 15.5, 43, 33, 4.6, "url(#page)")
         + '<path d="M10.500 24.500V20.100a4.600 4.600 0 0 1 4.600-4.600h33.800a4.600 4.600 0 0 1 4.600 4.600v4.400Z" fill="#c9d6ea"/>'
         + "".join(circle(x, 20, 1.4, "#6d7f9c") for x in (15.3, 19.5, 23.7)) + rect(28, 18, 21.5, 4, 2, "#ffffff")
         + '<path d="M29 29.500 43.500 36 37.300 38 34.800 44Z" fill="#1b62e6" stroke="#1b62e6" stroke-width="1.800" stroke-linejoin="round"/>', paper)

    # LibreOffice's own colours: blue text, green sheets, orange-red slides.
    tile("libreoffice-writer", ["#4fa8f5", "#0b5fb8"],
         card(17, 11.5, 30, 41, 3, "url(#page)") + rect(21.5, 17, 14, 3, 1.5, "#0b5fb8")
         + "".join(rect(21.5, y, w, 2.1, 1, "#9fb4cc") for y, w in ((24, 21), (28.8, 19), (33.6, 21), (38.4, 17), (43.2, 11))), paper)

    tile("libreoffice-calc", ["#4fd07f", "#128041"],
         card(12, 15, 40, 34, 3.4, "url(#page)")
         + '<path d="M12 23V18.400A3.400 3.400 0 0 1 15.400 15H48.600A3.400 3.400 0 0 1 52 18.400V23Z" fill="#bfe8cd"/>'
         + rect(25.8, 32, 12.6, 8.2, 0, "#4fd07f")
         + '<path d="M12 23H52M12 31.700H52M12 40.400H52M25.300 15V49M38.700 15V49" stroke="#128041" stroke-width="1.300" fill="none" opacity=".7"/>', paper)

    tile("libreoffice-impress", ["#ff9466", "#c9431a"],
         card(11, 15, 42, 30, 3.4, "url(#page)") + rect(15.5, 19.5, 17, 3, 1.5, "#c9431a")
         + "".join(rect(15.5, y, w, 2, 1, "#c4b2aa") for y, w in ((26.5, 13), (31, 15), (35.5, 10)))
         + circle(42, 31.5, 7.4, "#ffc3a8") + '<path d="M42 31.500V24.100A7.400 7.400 0 0 1 49.400 31.500Z" fill="#c9431a"/>'
         + lines("M26 51.500H38", "#fff", 2.6), paper)
