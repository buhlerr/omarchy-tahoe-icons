#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Writes THIRD_PARTY.md from provenance.toml. --check only compares."""
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "THIRD_PARTY.md"
TERMS = {"permission": "Ask for approval before use", "rules": "Usage rules (for example, no changes to the logo)",
         "not-read": "No terms found, or page not readable"}


def link(source):
    return f"[{source['name']}]({source['url']})" if source["url"] else source["name"]


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head), *("| " + " | ".join(r) + " |" for r in rows), ""]


def main():
    icons = sorted(tomllib.loads((ROOT / "provenance.toml").read_text())["icons"].items(), key=lambda i: i[0].lower())
    local = tomllib.loads((ROOT / "tools/mactahoe.toml").read_text())["icons"]
    of = lambda *classes: [(n, e) for n, e in icons if e["class"] in classes]  # noqa: E731
    copies, original = of("mactahoe"), of("original")
    out = ["# Third-party material", "",
           "Generated from [provenance.toml](provenance.toml) by `tools/third_party.py`.", "",
           "Copyright and trademark are separate questions. The license column covers copying the file; "
           "[Brands shown](#brands-shown) covers the logos.", "",
           f"## Copied from MacTahoe ({len(copies)} icons, GPL-3.0-only)", "",
           "Unmodified SVG files by Vince Liuice and contributors, copied on 2026-12-30. The SVG is the form its authors edit and publish. "
           "The upstream repository has one license, [GPL-3.0](https://github.com/vinceliuice/MacTahoe-icon-theme/blob/main/COPYING), "
           "and states no exception for artwork. The small PNGs inside some files are blurred shadows.", ""]
    out += table(["Icon", "Upstream file", "Other credit"], [
        [f"`{n}`", f"[{e['sources'][0]['url'].rsplit('/', 1)[1]}]({e['sources'][0]['url']})",
         "; ".join(f"{link(s)}, {s['author']}" for s in e["sources"][1:]) or "-"] for n, e in copies])
    out += ["## Based on other projects", ""]
    out += table(["Icon", "License", "Source", "Author", "Revision"], [
        [f"`{n}`", e["license"], link(s), s["author"], s["revision"]] for n, e in of("derived-omarchy", "derived-other") for s in e["sources"]])
    out += [f"## Drawn for this project ({len(original)} icons, GPL-3.0-only)", "", ", ".join(f"`{n}`" for n, _ in original) + ".", "",
            f"## Stand-ins for Apple-style artwork ({len(local)} names)", "",
            "MacTahoe's drawings for these names follow Apple's own app and system icons (Safari, Maps, Calculator, Keynote and others; one shows the Apple logo). "
            "The GPL grant from MacTahoe's authors cannot cover rights Apple may hold in them, and "
            "[Apple's guidelines](https://www.apple.com/legal/intellectual-property/guidelinesfor3rdparties.html) do not allow use of its icons without a license. "
            "The licensing is uncertain, so this pack ships its own drawings. If you installed MacTahoe yourself, `tahoe-icons sync` uses its versions on your computer.", "",
            ", ".join(f"`{n}`" for n in local) + ".", "",
            "## Brands shown", "",
            "These icons identify the application they launch. No brand owner has approved or reviewed them, and the file's license grants no trademark right. "
            "Terms were read on 2026-12-30. If you own a mark and want its icon changed or removed, open an issue.", ""]
    out += table(["Icon", "Owner", "Owner's published terms"], [
        [f"`{n}`", e["mark"]["owner"], f"[{TERMS[e['mark']['terms']]}]({e['mark']['url']})"] for n, e in icons if "mark" in e])
    out += ["## License texts", "",
            "- [LICENSE](LICENSE): GPL-3.0, this project's code and original drawings, and the MacTahoe copies.",
            "- [LICENSES/](LICENSES): Apache-2.0, CC-BY-SA-4.0, CC-BY-3.0 and the upstream notices.", ""]
    text = "\n".join(out)
    if "--check" in sys.argv:
        if OUT.read_text() != text:
            sys.exit("THIRD_PARTY.md is out of date: run tools/third_party.py")
    else:
        OUT.write_text(text)


if __name__ == "__main__":
    main()
