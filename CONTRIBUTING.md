# Contributing

Icon fixes, new icons and bug reports are welcome, in English or Portuguese.

1. Edit the sources in `tools/`, not the generated SVGs. MacTahoe copies are kept unmodified.
2. Follow the design and licensing rules in [AGENTS.md](AGENTS.md); they apply to people too.
3. Run:

```bash
python3 tools/build_icons.py
python3 tools/third_party.py
python3 tests/check.py
python3 -m unittest discover -s tests
python3 tools/previews.py
```

4. In the pull request, attach a render and name the logo's license.

By contributing you agree that your code and original drawings are licensed under GPL-3.0-only, and that drawings derived from another work keep that work's license.
