# Contributing to Mask Copy

Thanks for helping improve a small, local tool. Please keep changes reviewable and evidence-backed.

## Development setup

```powershell
uv sync --locked
uv run python -m mask_copy web --port 8000
```

Use Python 3.11 or newer. The default database is `data/mask-copy.db`; set `MASK_COPY_DB` to a temporary path when experimenting. Do not commit a database containing personal data.

## Before opening a pull request

Run the same gates as CI:

```powershell
uv run ruff check .
uv run mypy mask_copy
uv run coverage run --source=mask_copy -m pytest -q
uv run coverage report --fail-under=70
uv run pip-audit --skip-editable
```

If you change the UI, include real screenshots or a short recording from a running instance. If you change export behavior, include the artifact SHA-256 and the checks for text, attachments, metadata, and box pixels. If you change the old-database path, run both v0.1.2 and v0.1.4 fixtures through `legacy_snapshot.py`, `alembic upgrade head`, and `check_legacy_db.py`.

## Pull request rules

- Keep one concern per pull request. Do not mix a product change, a mass reformat, and a dependency upgrade.
- Describe the user-visible behavior and the verification you actually ran. Do not claim checks you did not run.
- Do not move or re-push a published tag or Release. A correction gets a new version and new artifacts.
- Do not commit generated artifacts that contain real personal data, real model keys, or local absolute paths.
- Update `CHANGELOG.md`, the relevant `docs/` page, and `README.md` / `README.en.md` when the change affects users.
- New public behavior needs a test. Bug fixes need a regression test that fails before the fix.
- Keep the existing visual language and the current stack unless the pull request explains why a change is necessary.

## Commit messages

Use a short imperative subject, optionally with a scope:

```
fix: keep boxes after a failed save
feat(ui): distinguish draft, exportable, and exported records
docs: document the mobile download evidence
```

Avoid generated-looking summaries; write what changed and why.

## Security and privacy

Never paste real identity documents, API keys, or customer data into an issue, pull request, screenshot, or test fixture. Report vulnerabilities through the private advisory link in `SECURITY.md`.

## License

By contributing, you agree that your contribution is licensed under the MIT License in `LICENSE`.
