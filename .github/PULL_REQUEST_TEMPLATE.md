## What changed

<!-- One or two sentences. Name the user-visible behavior, not just the files. -->

## Why

<!-- The problem, the trigger, and why this is the smallest useful fix. -->

## Verification

<!-- Check only what you actually ran. Paste commands, counts, or artifact SHA-256 values. -->

- [ ] `uv run ruff check .`
- [ ] `uv run mypy mask_copy`
- [ ] `uv run coverage run --source=mask_copy -m pytest -q`
- [ ] `uv run coverage report --fail-under=70`
- [ ] `uv run pip-audit --skip-editable`
- [ ] UI change: real screenshot or recording from a running instance attached
- [ ] Export change: output SHA-256, text/attachment/metadata check, box-pixel check
- [ ] Old-database change: v0.1.2 and v0.1.4 upgrade comparisons

## Risk and scope

<!-- What could break? Does this touch uploads, paths, keys, PDF verification, or published assets? -->

- [ ] No real personal data, model key, or local secret is included.
- [ ] No published tag or Release is moved; a behavior change gets a new version.
- [ ] User-facing docs and CHANGELOG are updated.

## Screenshots / evidence

<!-- Drag files here, or link to an artifact. Do not attach real identity documents. -->
