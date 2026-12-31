# SPDX-License-Identifier: GPL-3.0-only
"""Installer and tools, each test in its own temporary HOME. No real home, service or setting is touched."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = len(list(ROOT.glob("*.svg")))


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name) / "a folder with spaces"
        self.home, self.stubs = base / "home", base / "stubs"
        self.stubs.mkdir(parents=True)
        self.log = base / "calls.log"
        # Stand-ins, so nothing reaches the desktop running the tests.
        for name in ("systemctl", "omarchy-icons-set", "omarchy-theme-set-icons", "omarchy-icons-preview", "gsettings"):
            stub = self.stubs / name
            stub.write_text(f'#!/bin/sh\necho "{name} $*" >> "$CALLS"\n'
                            + ('mkdir -p "$HOME/.local/state/omarchy/current" && echo "$1" > "$HOME/.local/state/omarchy/current/icons.name"\n'
                               if name == "omarchy-icons-set" else ""))
            stub.chmod(0o755)
        self.apps = self.home / ".local/share/applications"
        self.apps.mkdir(parents=True)
        self.pack = self.home / ".config/omarchy/icons/tahoe"
        self.local = self.home / ".config/omarchy/icons/tahoe-local"
        self.env = {"HOME": str(self.home), "PATH": f"{self.stubs}:/usr/bin:/bin", "CALLS": str(self.log),
                    "XDG_DATA_DIRS": str(base / "system"), "LANG": "C.UTF-8"}

    def tool(self, *args, ok=True):
        r = subprocess.run([sys.executable, "-B", str(ROOT / "tools/tahoe_icons.py"), *args], env=self.env,
                           capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if ok:
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        else:
            self.assertNotEqual(r.returncode, 0, r.stdout)
        return r.stdout + r.stderr

    def app(self, id_, icon):
        path = self.apps / f"{id_}.desktop"
        path.write_text(f"[Desktop Entry]\nType=Application\nName={id_}\nExec=true\nIcon={icon}\n"
                        "[Desktop Action new]\nIcon=other\n")
        return path

    def calls(self):
        return self.log.read_text() if self.log.exists() else ""


class Install(Case):
    def test_dry_run_writes_nothing(self):
        self.tool("install", "--dry-run", "--set")
        self.assertFalse(self.pack.exists())
        self.assertEqual(self.calls(), "")

    def test_clean_then_repeated(self):
        self.tool("install", "--set")
        self.assertEqual(len(list(self.pack.glob("*.svg"))), ICONS)
        self.assertIn("omarchy-icons-set tahoe", self.calls())
        self.assertIn("0 written", self.tool("install"))

    def test_nothing_is_enabled(self):
        self.tool("install", "--set", "--with-tools")
        self.assertNotIn("systemctl", self.calls())
        self.assertNotIn("gsettings", self.calls())
        self.assertFalse((self.home / ".config/systemd").exists())

    def test_refuses_a_set_it_did_not_write(self):
        self.pack.mkdir(parents=True)
        (self.pack / "mine.svg").write_text("mine")
        self.tool("install", ok=False)
        self.assertEqual([p.name for p in self.pack.iterdir()], ["mine.svg"])

    def test_refuses_a_git_clone(self):
        (self.pack / ".git").mkdir(parents=True)
        self.assertIn("git clone", self.tool("install", ok=False))

    def test_update_keeps_your_changes(self):
        self.tool("install")
        (self.pack / "foot.svg").write_text("changed by hand")
        (self.pack / "extra.svg").write_text("added by hand")
        (self.pack / "hype.svg").unlink()
        self.tool("install")
        self.assertEqual((self.pack / "foot.svg").read_text(), "changed by hand")
        self.assertTrue((self.pack / "hype.svg").exists())
        self.tool("uninstall", "--yes")
        self.assertEqual(sorted(p.name for p in self.pack.iterdir()), ["extra.svg", "foot.svg"])

    def test_clean_uninstall(self):
        self.tool("install", "--set", "--with-tools")
        self.tool("uninstall", ok=False)  # no terminal and no --yes
        self.tool("uninstall", "--yes")
        self.assertFalse(self.pack.exists())
        self.assertFalse(os.path.lexists(self.home / ".local/bin/tahoe-icons"))

    def test_uninstall_returns_to_the_previous_set(self):
        current = self.home / ".local/state/omarchy/current"
        current.mkdir(parents=True)
        (current / "icons.name").write_text("arcade\n")
        self.tool("install", "--set")
        self.tool("uninstall", "--yes")
        self.assertEqual((current / "icons.name").read_text().strip(), "arcade")

    def test_partial_failure_can_be_rolled_back(self):
        # A directory where a temporary file goes makes the copy fail halfway.
        (self.pack / ".hype.svg.tmp").mkdir(parents=True)
        (self.pack / ".hype.svg.tmp/x").write_text("x")
        (self.home / ".local/state/omarchy-tahoe-icons").mkdir(parents=True)
        (self.home / ".local/state/omarchy-tahoe-icons/manifest.json").write_text('{"pack": {"old.svg": "0"}}')
        self.assertIn("rollback", self.tool("install", ok=False))
        self.assertGreater(len(list(self.pack.glob("*.svg"))), 0)
        self.assertLess(len(list(self.pack.glob("*.svg"))), ICONS)
        self.tool("rollback")
        self.assertEqual(list(self.pack.glob("*.svg")), [])


class Sync(Case):
    def test_without_optional_software(self):
        self.app("noicon", "")
        self.app("abs", "/nowhere/x.png")
        self.app("unknown", "does-not-exist")
        out = self.tool("sync", "--no-adapt", "--no-mactahoe")
        self.assertEqual(len(list(self.local.glob("*.svg"))), ICONS)
        self.assertIn("keeps its own icon", out)
        self.assertNotIn("omarchy-icons-set", self.calls())

    def test_overrides_map_and_duplicates(self):
        for n in ("one", "two"):
            self.app(n, "myapp")
        config = self.home / ".config/omarchy-tahoe-icons"
        (config / "overrides").mkdir(parents=True)
        art = self.home / "my art.svg"
        art.write_text("<svg/>")
        (config / "overrides/foot.svg").write_text("<svg>mine</svg>")
        (config / "map.toml").write_text(f'[icons]\nmyapp = "file:{art}"\nhype = "original"\n')
        self.tool("sync", "--no-adapt")
        self.assertEqual((self.local / "myapp.svg").read_text(), "<svg/>")
        self.assertEqual((self.local / "foot.svg").read_text(), "<svg>mine</svg>")
        self.assertFalse((self.local / "hype.svg").exists())

    def test_the_pack_does_not_need_mactahoe(self):
        self.tool("install")
        for svg in self.pack.glob("*.svg"):
            self.assertFalse(svg.is_symlink(), svg.name)
        self.assertTrue((self.pack / "mpv.svg").exists())

    def test_an_installed_mactahoe_replaces_only_the_stand_ins(self):
        theme = self.home / ".local/share/icons/MacTahoe/apps/scalable"
        theme.mkdir(parents=True)
        for name in ("mpv", "printer"):
            (theme / f"{name}.svg").write_text("<svg/>")
        self.tool("sync", "--no-adapt")
        links = {p.name for p in self.local.iterdir() if p.is_symlink()}
        self.assertEqual(links, {"printer.svg", "cups.svg", "document-print-preview.svg"})
        self.tool("sync", "--no-adapt", "--no-mactahoe")
        self.assertFalse((self.local / "printer.svg").is_symlink())

    @unittest.skipUnless(shutil.which("magick") and shutil.which("rsvg-convert"), "needs ImageMagick and librsvg")
    def test_adapts_the_apps_own_icon(self):
        art = self.home / ".local/share/icons/hicolor/scalable/apps"
        art.mkdir(parents=True)
        (art / "round.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 8"><circle cx="4" cy="4" r="4" fill="#c00"/></svg>')
        self.app("round", "round")
        self.tool("sync")
        self.assertIn("data:image/png", (self.local / "round.svg").read_text())

    def test_rollback_and_uninstall(self):
        self.tool("sync", "--no-adapt", "--set")
        config = self.home / ".config/omarchy-tahoe-icons/overrides"
        config.mkdir(parents=True)
        (config / "foot.svg").write_text("<svg>v2</svg>")
        before = (self.local / "foot.svg").read_text()
        self.tool("sync", "--no-adapt")
        (self.local / "hype.svg").write_text("edited after the backup")
        self.tool("rollback")
        self.assertEqual((self.local / "foot.svg").read_text(), before)
        self.assertEqual((self.local / "hype.svg").read_text(), "edited after the backup")
        self.tool("uninstall", "--yes")
        self.assertEqual([p.name for p in self.local.iterdir()], ["hype.svg"])  # your edit stays

    def test_theme_is_opt_in(self):
        theme = self.home / ".local/share/icons/omarchy-tahoe"
        self.tool("sync", "--no-adapt")
        self.assertFalse(theme.exists())
        self.tool("theme")
        self.assertTrue((theme / "apps/scalable/foot.svg").exists())
        self.assertNotIn("gsettings", self.calls())


class Extras(Case):
    def test_launchers_change_only_on_request(self):
        path = self.app("ChatLike", "/somewhere/icon.png")
        original = path.read_text()
        self.tool("sync", "--no-adapt")
        self.assertEqual(path.read_text(), original)
        self.assertIn("ChatLike", self.tool("launchers", "list"))
        self.tool("launchers", "apply", "ChatLike", "--yes")
        self.assertIn("Icon=chatlike\n", path.read_text())
        self.assertIn("Icon=other", path.read_text())
        self.tool("launchers", "restore")
        self.assertEqual(path.read_text(), original)

    def test_watch_enable_and_disable(self):
        self.tool("watch", "enable")
        units = self.home / ".config/systemd/user"
        self.assertIn('tahoe_icons.py" sync --auto', (units / "omarchy-tahoe-icons.service").read_text())
        self.tool("watch", "disable")
        self.assertFalse((units / "omarchy-tahoe-icons.path").exists())

    def test_audit_runs_offline_and_reports(self):
        self.app("a", "/x/y.png")
        self.assertIn("absolute path", self.tool("audit"))


if __name__ == "__main__":
    unittest.main()
