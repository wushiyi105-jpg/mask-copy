# Mask Copy · verifiable PDF redaction

[![test](https://github.com/wushiyi105-jpg/mask-copy/workflows/test/badge.svg)](https://github.com/wushiyi105-jpg/mask-copy/actions)
[![codecov](https://codecov.io/gh/wushiyi105-jpg/mask-copy/branch/master/graph/badge.svg)](https://codecov.io/gh/wushiyi105-jpg/mask-copy)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

![Mask Copy v0.1.10 desktop flow (v0.1.11 touch evidence below)](assets/demo.gif)

Draw every redaction box on the real page before a PDF leaves your machine.

Mask Copy is a local PDF redaction workbench. Upload a text-layer PDF, draw boxes on the rendered pages, confirm each page, and export a page-image copy. It does not ask a model to guess what is sensitive. After export it reopens the artifact and checks text, attachments, and an output metadata allowlist; if text or attachments remain, or metadata has an unexpected field, it refuses to hand it over. Pixel checks are recorded in the evidence JSON as a verification step, not as a runtime gate.

## What it does

- **Draw on the actual page**: the PDF page image is the editor canvas. Mobile defaults to **Pan**, so one-finger drags move a 160%-wide page and never add a box; switch to **Draw** before masking. Desktop defaults to **Draw**. Mouse or touch draws a box; desktop also supports click-to-add, `N`, the “Add box” button, arrow-key move, `Shift` + arrows resize, Enter to expand, and PageUp/PageDown to turn pages.
- **Per-page confirmation**: every page needs at least one box, and every box must be confirmed. A missing page or unconfirmed box disables export in the UI and returns HTTP 400 from the server.
- **Rotated pages stay readable where they should**: the sample includes a real `/Rotate 90` page. The box covers the vertical code column while the page title remains visible.
- **Export is a rebuild, not an overlay**: each page is rerendered as a page-image PDF. Text, hidden text, embedded attachments, and source document metadata fields do not enter the copy. A second extraction of text and attachments plus a metadata-allowlist check runs before delivery.
- **History is real**: completed records reopen the actual output pages, not the source preview. The record page exposes `masked-copy.pdf`, a box CSV, and a verification Markdown.
- **Save retry keeps boxes**: a failed save says the boxes are still on the page. The client retries up to three times; after a refresh the database remains the source of truth.
- **Local first**: SQLite, uploads, previews, and artifacts stay on the machine. Model keys are Fernet-encrypted and only the last four characters are shown. The main flow works without a key.
- **Web + CLI**: draw and export in the browser; `python -m mask_copy sample` runs the same domain flow from the CLI. The hidden compatibility alias is covered by CLI regression tests; public docs teach `sample` only.

## Quick start

```powershell
uv sync --locked
uv run python -m mask_copy sample
uv run python -m mask_copy web --port 8000
```

Open `http://127.0.0.1:8000`, go to `/app`, and upload `static/samples/mask-sample.pdf`. The default database is `data/mask-copy.db`; override it with `MASK_COPY_DB`. Uploads live in `data/uploads/`, previews in `data/previews/`, and artifacts in `data/artifacts/`.

Docker:

```powershell
docker build -t mask-copy .
docker run --rm -p 127.0.0.1:8000:8000 mask-copy
```

The image exposes 8000 and the command matches the server default. CI builds the image, starts a container, and probes `http://127.0.0.1:8000/app`. **The workbench has no login**; quick start binds the port to `127.0.0.1` only. Do not publish `0.0.0.0:8000` to a LAN or the internet.

### Sample evidence

- Source `static/samples/mask-sample.pdf`: 4 pages, 3863 bytes, SHA-256 `7c17914b57f4553fb05d9ebf4969db36c08a42c5db7d50c4727e448bc36b4af6`; text layer, white hidden text, `/Rotate 90` page, and `settlement.csv` attachment.
- v0.1.11 mobile output `assets/mask-copy-masked-v0.1.11-mobile.pdf`: 205857 bytes, SHA-256 `560ebd6330808fa4a29cd68b6c0e103c4a9393d6136b534dcb54e25c53df2f67`; 4 image pages and 8 boxes, including the new page-1 `右侧空白` box at 430/600/70/24.
- v0.1.11 mobile box CSV `assets/mask-copy-boxes-v0.1.11-mobile.csv`: 286 bytes, SHA-256 `ad35e1660ed9911366cd5fe837ea60b918e17aaf70e2d97b63b7e4405e832619`; 8 rows, all `yes`.
- v0.1.10 desktop box CSV `assets/mask-copy-boxes-v0.1.10.csv`: 8 boxes, 295 bytes, SHA-256 `bf2ac91ab0f22fc5c423fb0c8822815a690b44dd2dcd18925a90e4d501cfaa63`. Page 1 has name, identity number, bank account, and blank note; page 2 has contact and phone; page 3 has the rotated-page code; page 4 has the attachment caption.
- v0.1.10 desktop output `assets/mask-copy-masked-v0.1.10.pdf`: 206450 bytes, SHA-256 `7b7f2cc7e6933cd09a6b3b86435812ffdbc212ec9da8fb253497776fd64503cc`; 4 image pages, stripped text 0, attachments 0, source metadata fields not inherited.
- v0.1.10 mobile output downloaded from the history record `8649cfc3ec2f`: `assets/mask-copy-masked-v0.1.10-mobile.pdf`, 205318 bytes, SHA-256 `9c6ff4640a1eadbe5059ca313b6249ecc2fea759570980f4f191b0b7dd92dd1a`; 7 boxes covering name, identity number, bank account, contact, phone, rotated code, and attachment caption.
- Records: desktop editor `82a6669d8181` → output `830d8d463d69`; mobile editor `da1189be9bd7` → output `8649cfc3ec2f`; v0.1.11 touch record `02f5aaa35101` → output `1b535f0b646a`. The page title remains visible on the rotated page; non-target labels remain visible.

## Why not ask a general model

Handing a PDF to a general model and asking it to redact sounds convenient, but it cannot answer four things:

1. **The model does not know the coordinates and should not guess them.** Which value to mask is a business decision. Mask Copy makes drawing, confirming, and exporting explicit steps.
2. **The model cannot give you a checkable PDF.** The output is rerendered with `pypdfium2`; then text and attachments are extracted and metadata is checked against an allowlist. If text, attachments, or an unexpected metadata field remains, delivery is refused.
3. **Models miss rotated pages, hidden text, and attachments.** These are not visible in a prose description. Mask Copy handles page rotation explicitly, requires zero attachments, and removes the text layer by image reconstruction.
4. **Models cannot guarantee every page was confirmed.** Export checks page coverage and confirmation state; that is a workflow constraint, not a prompt.

The model has exactly one optional role: extracting candidate box fields from text you paste. Every candidate starts as “unconfirmed”, the PDF itself is never sent, and saving still uses the existing validation. Without a key, that panel is simply unavailable.

## When it fits

- Account-opening packets, contact sheets, or internal-code pages that must leave the company without the full text layer and attachments.
- PDFs with rotated pages or attachments that screenshot tools often miss.
- Deliveries that need an explainable record: box CSV, verification Markdown, and actual output page images in one record.
- Sensitive files processed on one machine, with no third-party SaaS and keys stored locally.

Not for: “mask only these words but keep the rest searchable.” This version rasterizes every page; unselected text is not searchable either. That is the trade: searchability for a deterministic redaction artifact.

## Roadmap

- OCR suggestions for scanned pages, still requiring human confirmation.
- Batch uploads with a shared box template.
- Reusable page-layout templates after solving coordinate differences between PDF sources.
- Better screen-reader and keyboard order for the box list.
- A downloadable audit timeline of saves, exports, and retries.

## FAQ

**Why is the whole page not searchable after export?**
The output is a page-image PDF, not a text layer with a few glyphs painted over. This removes hidden text, masked text, and attachments together. The cost is that unselected text is not copyable either.

**Can I use it without a model key?**
Yes. Upload, draw, confirm, export, and history all run locally. Only the optional candidate-field assistant is unavailable.

**Why does every page need at least one box?**
To prevent skipped pages. Even a page with no sensitive value needs an explicit box and confirmation; otherwise export stays disabled.

**What about scanned PDFs with no text layer?**
You can still preview and draw, but text extraction cannot verify the artifact; the UI says no text layer was detected, and the output page images need human review.

**Do boxes survive a failed save?**
Yes. The boxes remain in the current page and the hidden CSV while the error is shown. Saving again resends the request; after refresh the database wins.

**How are old databases upgraded?**
`alembic upgrade head` goes to `0002`. Records of unknown provenance are labeled `legacy-unknown` instead of pretending to be `v0.1.2`. CI snapshots two fixtures (v0.1.2 and v0.1.4), upgrades them, and compares record IDs, box coordinates, confirmation state, and download SHA-256.

**Did you verify Docker?**
CI builds and starts the container and probes `/app`. Docker is not installed on the local machine, so it was not re-run locally.

## Commands

| Command | Purpose |
| --- | --- |
| `uv run python -m mask_copy web [--host 127.0.0.1] [--port 8000]` | Start the web workbench, default 8000 |
| `uv run python -m mask_copy sample [--json-out]` | Run the built-in sample through the domain flow |
| `uv run alembic upgrade head` | Upgrade the database to `0002` |
| `uv run pytest` | Run 29 tests |
| `uv run coverage run --source=mask_copy -m pytest && uv run coverage report --fail-under=70` | Enforce the 70% coverage gate |
| `uv run ruff check .` | Style check |
| `uv run mypy mask_copy` | Type check |
| `uv run pip-audit --skip-editable` | Dependency vulnerability audit |
| `MASK_COPY_DB=... uv run python scripts/legacy_snapshot.py` | Snapshot an old database before upgrade |
| `MASK_COPY_DB=... uv run python scripts/check_legacy_db.py` | Compare records, boxes, confirmations, and download SHA after upgrade |

Exit codes: 0 success; 1 runtime error; 2 argument or input error. Web input errors return 400 with the exact page or box.

## Dependencies

| Dependency | Solves | Without it |
| --- | --- | --- |
| `fastapi` + `uvicorn` | Web entry point and ASGI server | CLI only |
| `jinja2` | Server-rendered workbench, editor, settings | Hand-written strings |
| `python-multipart` | PDF upload form | `POST /app` cannot receive a file |
| `sqlalchemy` + `alembic` | Records, boxes, migration state | JSON only; no formal old-database upgrade |
| `pydantic` | Input and domain validation | Bad coordinates or page numbers leak into rendering |
| `pypdfium2` | Page count, rotation, text layer, previews and output | Cannot process real PDFs |
| `pillow` | Page-image rebuild and black-box drawing | No image artifact |
| `cryptography` | Fernet encryption for model keys | Keys would be plaintext |
| `httpx` | OpenAI-compatible requests with timeouts | Assistant calls may hang |
| `typer` | CLI subcommands | Hand-written argument parsing |
| `pytest` / `coverage` / `ruff` / `mypy` / `pip-audit` | Tests, coverage, style, types, audit | CI only proves it starts |

## How it works

```mermaid
flowchart TD
    WEB["iface/web.py<br/>FastAPI + Jinja2"] --> SVC
    CLI["__main__.py<br/>Typer: web / sample"] --> SVC
    SVC["app/service.py<br/>preview / save boxes / redact"] --> DOMAIN
    DOMAIN["domain/engine.py<br/>parse_boxes / summarize"] --> PDF
    SVC --> DB[("SQLite<br/>records / settings")]
    PDF["adapters/pdf.py<br/>pypdfium2 + Pillow"] --> ART["data/artifacts/<br/>page-image PDF"]
    PDF --> PREV["data/previews/<br/>page PNG"]
    SVC --> STORE["iface/settings_store.py<br/>Fernet-encrypted key"]
```

Three decisions:

1. **Boxes are explicit data, not model output.** Coordinates live in the record. Dragging, keyboard, and coordinate inputs change the same values; the server revalidates page numbers, bounds, and confirmation state.
2. **Verification matters more than generation.** After export, the artifact is reopened; text and attachments are extracted and metadata is checked against an allowlist. A violation deletes the output and refuses delivery. Page images are rerendered from the artifact, not reused from the source; pixel checks live in the evidence JSON.
3. **Old data gets structure, not rewritten bytes.** Migration adds provenance and status without touching old PDFs. CI compares records, boxes, confirmations, and download SHA-256 for v0.1.2, v0.1.4, and v0.1.7 fixtures; it also runs a deliberately failing check to prove `pipefail` propagates a failure after `tee`.

## Layout

```
mask-copy/
├── mask_copy/
│   ├── domain/        engine.py (box parsing and summary)
│   ├── app/           service.py (preview / save / export / verify)
│   ├── adapters/      pdf.py  db.py  model_api.py
│   ├── iface/         web.py  config.py  settings_store.py
│   └── __main__.py    Typer: web / sample
├── templates/         index / mask_record / record / list / review / settings / help
├── static/            app.css  samples/mask-sample.pdf
├── migrations/        Alembic 0001 / 0002
├── scripts/           make_sample_pdf.py  legacy_snapshot.py  check_legacy_db.py  local_openai_stub.py  capture_review_v0112.py
├── tests/             29 tests + v0.1.2/v0.1.4/v0.1.7 fixtures
├── assets/            assets/demo.gif, output PDFs, box CSVs, shots/, evidence/
├── docs/              PAGES, UI-EVIDENCE, PIXEL-METRIC, V0.1.12-VERIFICATION, RELEASE-EVIDENCE-v0.1.11
├── README.md / README.en.md / SECURITY.md / CONTRIBUTING.md / CODE_OF_CONDUCT.md
├── Dockerfile / .dockerignore
└── .github/workflows/test.yml
```

## Quality and supply chain

- **Tests**: 29 tests cover box parsing, text/attachment/rotation handling, real export verification, v0.1.2/v0.1.4/v0.1.7 upgrades, the web path, file-endpoint scope, save retry, the review台 judgment/explanation/memo/tool trace, and the `sample` CLI.
- **Coverage**: local `coverage` 77%; CI enforces `coverage report --fail-under=70` and keeps `coverage.xml`.
- **Codecov**: `codecov/codecov-action@v4` uploads `coverage.xml`; use the Actions and Codecov pages for the authoritative run.
- **Static checks**: `ruff check .` passes; `mypy mask_copy` reports 0 issues across 20 source files.
- **Dependency audit**: `pip-audit --skip-editable` reports no known vulnerabilities on the locked environment.
- **Old database regression**: v0.1.2 and v0.1.4 fixtures are snapshotted, upgraded, and compared in CI; an empty database upgrade is also kept.
- **Container**: the CI `docker` job builds and probes `/app`; not re-run locally because Docker is absent.
- **Real users and scale**: no real-user trial, 30-page stress test, or real model-key validation; no claim that 85/100 or UI 24/30 has been signed off.
- **Release**: [v0.1.11](https://github.com/wushiyi105-jpg/mask-copy/releases/tag/v0.1.11) (ID `462328815`, 11 new/changed assets; v0.1.10's 17 unchanged assets remain in that Release). Per-asset digests, tag objects and CI are in `docs/RELEASE-EVIDENCE-v0.1.11.md`; the v0.1.9 and v0.1.10 tags/Releases stay untouched.

## Container verification

The Dockerfile uses `python:3.11-slim`, copies `uv` from `ghcr.io/astral-sh/uv`, installs locked dependencies with `uv sync --frozen --no-dev`, exposes 8000, and starts `uvicorn mask_copy.iface.web:app --host 0.0.0.0 --port 8000`. CI builds, starts, and probes `/app`.

## UI evidence

### v0.1.11 mobile touch pan

These screenshots come from the same Playwright + Chrome run against `127.0.0.1:8036`: editor record `02f5aaa35101`, output `1b535f0b646a`. Mobile defaults to Pan; the two 44px mode buttons are explicit. At 160% a real CDP touch trace moves from the page's left edge to the right while the box count stays at 7; the test then switches to Draw, adds an eighth box, saves, reopens, and exports.

![Default Pan mode at 390](assets/shots/mask-copy-v0.1.11-mobile-mode-390.png)

![390 at 160%, left edge](assets/shots/mask-copy-v0.1.11-zoom-390-160-left.png)

![390 at 160%, right edge](assets/shots/mask-copy-v0.1.11-zoom-390-160-right.png)

![360 at 160%, left edge](assets/shots/mask-copy-v0.1.11-zoom-360-160-left.png)

![360 at 160%, right edge](assets/shots/mask-copy-v0.1.11-zoom-360-160-right.png)

![New right-side blank box at 390](assets/shots/mask-copy-v0.1.11-mobile-added-box-390.png)

- 390 width: `scrollLeft` 0→174 (`maxScrollLeft=174`) over a 16-point touch trace; boxes 7→7; right-edge frame 340, content edge 341.
- 360 width: `scrollLeft` 0→156 (`maxScrollLeft=156`) over a 16-point touch trace; boxes 7→7; right-edge frame 310, content edge 311.
- In Pan mode `frame.pointerdown` returns immediately: no pointer capture and no new box. `touch-action:pan-x pan-y` lets the browser perform the native scroll.
- New `右侧空白` box 430/600/70/24; save POST returns 303; reopening still shows 8 boxes and identical coordinates; export produces a 4-page PDF and an 8-row CSV.
- Evidence with per-image hashes: `assets/evidence/mask-copy-v0.1.11-pan.json`; recording `assets/evidence/videos/mask-copy-v0.1.11-mobile-pan.webm` (13.2s, 390×1200); [screenshot ZIP](https://github.com/wushiyi105-jpg/mask-copy/releases/download/v0.1.11/mask-copy-v0.1.11-mobile-screenshots.zip) 382071 bytes, SHA-256 `6e4c9fc9e6fb81595436048caecd65cfbbacc349cb196f5519fd2b1017f80c0a`. Details: `docs/V0.1.11-VERIFICATION.md`.

### v0.1.10 desktop history

These are real screenshots from Playwright driving local Chrome against the running service, not mockups. All are from the same v0.1.10 build and remain as prior verification for unchanged behavior:

![Workbench 1280](assets/shots/mask-copy-v0.1.10-workbench-1280.png)

![Four pages, eight boxes confirmed 1280](assets/shots/mask-copy-v0.1.10-editor-page-1-1280.png)

![Rotated page, code masked 1280](assets/shots/mask-copy-v0.1.10-editor-page-3-1280.png)

![Actual output 1280](assets/shots/mask-copy-v0.1.10-final-1280.png)

- Desktop flow `assets/evidence/mask-copy-v0.1.10-flow.json`: record `82a6669d8181`, 8 boxes across 4 pages; export `830d8d463d69`; history reopens the 4-page output. `ready.total_rows=8` is the CSV non-empty data-row count, excluding the header and blank lines; mobile `mobile.ready.total_rows=7` uses the same basis.
- Mobile flow: record `da1189be9bd7`, 7 boxes across 4 pages (3/3, 2/2, 1/1 rotated, 1/1); export `8649cfc3ec2f`; the history page is reopened and the actual PDF and CSV are downloaded. Mobile output `assets/mask-copy-masked-v0.1.10-mobile.pdf` is 205318 bytes with SHA-256 `9c6ff4640a1eadbe5059ca313b6249ecc2fea759570980f4f191b0b7dd92dd1a`.
- Zoom evidence `assets/evidence/mask-copy-v0.1.10-zoom.json`: at 360 width the `#editorFrame` is 260px at 100% and 416px at 160%; at 390 width it is 290px and 464px, so 160% is wider than the 390px viewport. At 160% the frame starts at content edge 50px and can pan 174px to the right content edge at 340px; box ratios differ by at most 0.001946 between 100% and 160%, and three boxes keep identical inline coordinates after save and reopen. `mobile.zoom` is intentionally not added to the flow JSON.
- Record list now separates `待确认` (draft), `可导出` (all boxes confirmed preview), and `已导出` (artifact).
- The record page states the verification scope: boxes mask the selected value rows; text outside the boxes may still be readable on the page image.
- Screenshots: 40 PNGs (`assets/mask-copy-v0.1.10-screenshots.zip`, 2455232 bytes, SHA-256 `9653eb9ecb8bd4eb730ac69d3238e6ef80a9d5f79af92588b174f55fa71d308c`); includes 8 artifact pages (desktop and mobile, four pages each) and the full mobile editor.
- Videos: `assets/evidence/videos/mask-copy-v0.1.10-desktop.webm` (27.24s, 1280×1200) and `...-mobile.webm` (25.84s, 390×844). `assets/demo.gif` is 2× desktop speed: 880×825, 82 frames, 13.67s.
- Four widths: `mask-copy-v0.1.10-final-360/390/768/1280.png`; settings after refresh: `...-settings-1280.png` and `...-settings-390.png`.
- Save retry: success record `e3ced91be979` (two aborts, third request succeeds; database status is `partial`, meaning the save retry succeeded, not that a 4-page artifact was finished); failed record `54bbc7c1bb5e` keeps boxes and CSV through three aborts and a manual save. See `assets/evidence/mask-copy-v0.1.10-save-retry.json`.
- Pixel verification: every desktop/mobile box has dark ratio 1.0; outside-box mean absolute difference from the source render is 0.030–0.097 per page using only outside pixels (the legacy full-page denominator gives 0.030–0.091); raw text is three newline characters, stripped text 0; attachments 0; only `Title`/`CreationDate`/`ModDate` remain, with Title `<record>-masked`. The exact mask boundary and denominator are in `docs/PIXEL-METRIC.md`; data is in `assets/evidence/mask-copy-v0.1.10-verification.json`.

## Author

shiyi · GitHub [@wushiyi105-jpg](https://github.com/wushiyi105-jpg) · 18384198104

MIT License, see [LICENSE](./LICENSE).




