# Contributing to SvaVāṇī

## Rules
1. **Own-voice only for public demos.** Do not open PRs that add third-party voice samples without written rights.
2. **No bulk YouTube scrapes of others' channels** in CI or examples.
3. Prefer small PRs: one pipeline stage or one docs fix.
4. Run `python -m compileall src tests` and `pytest -q` before opening a PR.
5. Follow the PR template. Use Conventional Commits (`feat:`, `fix:`, `docs:`).

## Local setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -e ".[dev]"
bash scripts/setup_vendor_vagdhenu.sh   # or set SVAVANI_VAGDHENU_ROOT
```

## Code layout
- `src/svavani/` — this project's pipeline
- `vendor/vagdhenu/` — optional git clone of upstream (gitignored by default except README)

## Attribution
Changes that wrap Vāgdhenu must keep NOTICE and README attribution intact.
