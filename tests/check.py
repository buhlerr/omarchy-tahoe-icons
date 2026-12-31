#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Repository checks. Standard library only."""
import base64
import hashlib
import re
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []
REQUIRED = ["README.md", "README.pt-BR.md", "LICENSE", "NOTICE", "THIRD_PARTY.md", "CONTRIBUTING.md", "CHANGELOG.md",
            "SECURITY.md", "AGENTS.md", "provenance.toml", "preview.png", "tools/mactahoe.toml"]
TERMS = {"permission", "rules", "not-read"}
LICENSES = {"MIT", "Apache-2.0", "CC-BY-SA-4.0", "GPL-3.0-only"}
BANNED_TAGS = {"script", "foreignObject", "filter", "clipPath", "style", "text", "image", "a"}
# Copies from MacTahoe are kept as published, so only what is unsafe is refused in them.
UNSAFE_TAGS = {"script", "foreignObject", "a"}


def error(text):
    errors.append(text)


def check_svg(path, copied):
    text = path.read_text()
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return error(f"{path.name}: invalid XML: {e}")
    if copied:
        if root.get("viewBox", "0 0 64 64").split()[2:] not in (["64", "64"], ["16.933", "16.933"]):
            error(f"{path.name}: not a square canvas")
    elif root.get("viewBox") != "0 0 64 64":
        error(f"{path.name}: viewBox is not 0 0 64 64")
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    if len(ids) != len(set(ids)):
        error(f"{path.name}: duplicate id")
    for e in root.iter():
        tag = e.tag.rsplit("}", 1)[-1]
        if tag in (UNSAFE_TAGS if copied else BANNED_TAGS):
            error(f"{path.name}: <{tag}> is not allowed")
        for key, value in e.attrib.items():
            key = key.rsplit("}", 1)[-1]
            if key.startswith("on") or (key == "clip-path" and not copied):
                error(f"{path.name}: attribute {key}")
            if key == "href" and copied and value.startswith("data:image/png;base64,"):
                if not base64.b64decode(value.split(",", 1)[1]).startswith(b"\x89PNG"):
                    error(f"{path.name}: embedded image is not a PNG")
            elif key == "href" and not value.startswith("#"):
                error(f"{path.name}: external reference {value[:40]}")
    for ref in re.findall(r"url\(([^)]*)\)", text):
        if not ref.startswith("#") or ref[1:] not in ids:
            error(f"{path.name}: unresolved url({ref})")


def main():
    for name in REQUIRED:
        if not (ROOT / name).is_file():
            error(f"missing file: {name}")
    icons = sorted(ROOT.glob("*.svg"))
    prov = tomllib.loads((ROOT / "provenance.toml").read_text())["icons"]
    for path in icons:
        if path.is_symlink():
            error(f"{path.name}: Omarchy ignores symlinks in cloned sets")
        if not re.fullmatch(r"[A-Za-z0-9._+-]+\.svg", path.name) or path.name.endswith("-symbolic.svg"):
            error(f"{path.name}: not a usable icon name")
        check_svg(path, prov.get(path.stem, {}).get("class") == "mactahoe")
    folded = [p.name.lower() for p in icons]
    if len(folded) != len(set(folded)):
        error("two icon names differ only in case")

    names = {p.stem for p in icons}
    for name in names - set(prov):
        error(f"{name}: no provenance.toml entry")
    for name in set(prov) - names:
        error(f"{name}: in provenance.toml but not in the pack")
    for name, entry in prov.items():
        if entry["license"] not in LICENSES:
            error(f"{name}: license {entry['license']} is not accepted")
        if entry["class"] != "original" and not entry["sources"]:
            error(f"{name}: derived work without a source")
        if entry["license"] not in ("GPL-3.0-only", "MIT") and f"{name}.svg" not in (ROOT / "NOTICE").read_text():
            error(f"{name}: license exception not named in NOTICE")
        if entry["class"] == "mactahoe" and (ROOT / f"{name}.svg").is_file():
            if hashlib.sha256((ROOT / f"{name}.svg").read_bytes()).hexdigest() != entry.get("sha256"):
                error(f"{name}: differs from the recorded MacTahoe file; record the change and its date")
        if "mark" in entry and (entry["mark"]["terms"] not in TERMS or not entry["mark"]["url"].startswith("https://")):
            error(f"{name}: bad mark entry")

    mapping = tomllib.loads((ROOT / "tools/mactahoe.toml").read_text())
    for key, value in mapping.get("icons", {}).items():
        if "/" in key or "/" in value or key not in names:
            error(f"mactahoe.toml: bad entry, or no stand-in in the pack: {key}")

    for path in ROOT.rglob("*"):
        if ".git" in path.parts:
            continue
        if path.is_symlink() and not path.exists():
            error(f"broken link: {path.relative_to(ROOT)}")

    for doc in [*ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md")]:
        for target in re.findall(r"\]\(([^)#]+)|src=\"([^\"]+)\"", doc.read_text()):
            link = target[0] or target[1]
            if "://" not in link and not (doc.parent / link).exists():
                error(f"{doc.name}: broken link {link}")

    if subprocess.run([sys.executable, "-B", ROOT / "tools/third_party.py", "--check"]).returncode:
        error("THIRD_PARTY.md does not match provenance.toml")

    # Nothing that identifies the machine it was made on.
    private = re.compile(r"/home/(?!USER\b|runner\b)[a-z_][\w-]*/|/Users/[A-Za-z]|[\w.+-]+@(?!users\.noreply|example\.)[\w-]+\.(?:com|br|net|org|io)\b")
    tracked = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, text=True).stdout.split("\0")
    for name in filter(None, tracked):
        path = ROOT / name
        if path.suffix == ".png" or name.startswith("LICENSES/") or name == "tests/check.py" or not path.is_file():
            continue
        found = private.search(path.read_text(errors="ignore").replace("git@github.com", ""))
        if found:
            error(f"{name}: personal data: {found.group(0)}")

    for e in errors:
        print(f"FAIL {e}")
    print(f"{len(icons)} icons checked, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
