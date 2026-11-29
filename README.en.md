# Mask Copy · verifiable PDF redaction

[![test](https://github.com/wushiyi105-jpg/mask-copy/workflows/test/badge.svg)](https://github.com/wushiyi105-jpg/mask-copy/actions)
[![codecov](https://codecov.io/gh/wushiyi105-jpg/mask-copy/branch/master/graph/badge.svg)](https://codecov.io/gh/wushiyi105-jpg/mask-copy)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

![Mask Copy v0.1.8 from workbench to output](assets/demo.gif)

Draw every redaction box on the real page before a PDF leaves your machine.

Mask Copy is a local PDF redaction workbench. Upload a text-layer PDF, draw boxes on the rendered pages, confirm each page, and export a page-image copy. It does not ask a model to guess what is sensitive. After export it reopens the artifact and checks text, attachments, metadata, and pixels; if the result is not clean, it refuses to hand it over.

## What it does

- **Draw on the actual page**: the PDF page image is the editor canvas. Mouse or touch draws a box; desktop also supports click-to-add, `N`, the “Add box” button, arrow-key move, `Shift` + arrows resize, Enter to expand, and PageUp/PageDown to turn pages.
- **Per-page confirmation**: every page needs at least one box, and every box must be confirmed. A missing page or unconfirmed box disables export in the UI and returns HTTP 400 from the server.
- **Rotated pages stay readable where they should**: the sample includes a real `/Rotate 90` page. The box covers the vertical code column while the page title remains visible.
- **Export is a rebuild, not an overlay**: each page is rerendered as a page-image PDF. Text, hidden text, embedded attachments, and source document metadata fields do not enter the copy. A second extraction checks the artifact before delivery.
- **History is real**: completed records reopen the actual output pages, not the source preview. The record page exposes `masked-copy.pdf`, a box CSV, and a verification Markdown.
- **Save retry keeps boxes**: a failed save says the boxes are still on the page. The client retries up to three times; after a refresh the database remains the source of truth.
- **Local first**: SQLite, uploads, previews, and artifacts stay on the machine. Model keys are Fernet-encrypted and only the last four characters are shown. The main flow works without a key.
- **Web + CLI**: draw and export in the browser; `python -m mask_copy sample` runs the same domain flow from the CLI. The old `demo` command remains as a compatibility alias.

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
docker run --rm -p 8000:8000 mask-copy
```

The image exposes 8000 and the command matches the server default. CI builds the image, starts a container, and probes `http://127.0.0.1:8000/app`.

### Sample evidence

- Source `static/samples/mask-sample.pdf`: 4 pages, 3863 bytes, SHA-256 `7c17914b57f4553fb05d9ebf4969db36c08a42c5db7d50c4727e448bc36b4af6`; text layer, white hidden text, `/Rotate 90` page, and `settlement.csv` attachment.
- Desktop box CSV `assets/mask-copy-boxes-v0.1.8.csv`: 8 boxes, 295 bytes, SHA-256 `bf2ac91ab0f22fc5c423fb0c8822815a690b44dd2dcd18925a90e4d501cfaa63`. Page 1 has name, identity number, bank account, and blank note; page 2 has contact and phone; page 3 has the rotated-page code; page 4 has the attachment caption.
- Desktop output `assets/mask-copy-masked-v0.1.8.pdf`: 206450 bytes, SHA-256 `a10c1a365b5114be99259d4f175a5d11dda35a65b0fee6a9ebb482dd264b78f2`; 4 image pages, stripped text 0, attachments 0, source metadata fields not inherited.
- Mobile output downloaded from the history record `4e56587ca752`: `assets/mask-copy-masked-v0.1.8-mobile.pdf`, 205318 bytes, SHA-256 `9f0b834adddb61d25a5da173cafcbcacb8b21d36452e25da8f4966d5caef1178`; 7 boxes covering name, identity number, bank account, contact, phone, rotated code, and attachment caption.
- Desktop editor record `7effdde903de`, output record `2916eb495045`; mobile editor record `43771251b35f`, output record `4e56587ca752`. The page title remains visible on the rotated page; non-target labels remain visible.

## Why not ask a general model

Handing a PDF to a general model and asking it to redact sounds convenient, but it cannot answer four things:

1. **The model does not know the coordinates and should not guess them.** Which value to mask is a business decision. Mask Copy makes drawing, confirming, and exporting explicit steps.
2. **The model cannot give you a checkable PDF.** The output is rerendered with `pypdfium2`; then text, attachments, and metadata are extracted again. If anything remains, delivery is refused.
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
| `uv run python -m mask_copy demo` | Compatibility alias for `sample`; new calls should use `sample` |
| `uv run alembic upgrade head` | Upgrade the database to `0002` |
| `uv run pytest` | Run 22 tests |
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
    CLI["__main__.py<br/>Typer: web / sample / demo"] --> SVC
    SVC["app/service.py<br/>preview / save boxes / redact"] --> DOMAIN
    DOMAIN["domain/engine.py<br/>parse_boxes / summarize"] --> PDF
    SVC --> DB[("SQLite<br/>records / settings")]
    PDF["adapters/pdf.py<br/>pypdfium2 + Pillow"] --> ART["data/artifacts/<br/>page-image PDF"]
    PDF --> PREV["data/previews/<br/>page PNG"]
    SVC --> STORE["iface/settings_store.py<br/>Fernet-encrypted key"]
```

Three decisions:

1. **Boxes are explicit data, not model output.** Coordinates live in the record. Dragging, keyboard, and coordinate inputs change the same values; the server revalidates page numbers, bounds, and confirmation state.
2. **Verification matters more than generation.** After export, the artifact is reopened; text, attachments, and metadata are extracted. Any violation deletes the output and refuses delivery. Page images are rerendered from the artifact, not reused from the source.
3. **Old data gets structure, not rewritten bytes.** Migration adds provenance and status without touching old PDFs. CI compares records, boxes, confirmations, and download SHA-256 against fixtures.

## Layout

```
mask-copy/
├── mask_copy/
│   ├── domain/        engine.py (box parsing and summary)
│   ├── app/           service.py (preview / save / export / verify)
│   ├── adapters/      pdf.py  db.py  model_api.py
│   ├── iface/         web.py  config.py  settings_store.py
│   └── __main__.py    Typer: web / sample / demo
├── templates/         index / mask_record / record / list / settings / help
├── static/            app.css  samples/mask-sample.pdf
├── migrations/        Alembic 0001 / 0002
├── scripts/           make_sample_pdf.py  legacy_snapshot.py  check_legacy_db.py
├── tests/             22 tests + v0.1.2/v0.1.4 fixtures
├── assets/            demo.gif, output PDFs, box CSVs, shots/, evidence/
├── docs/              PAGES, UI-EVIDENCE, V0.1.8-VERIFICATION
├── README.md / README.en.md / SECURITY.md / CONTRIBUTING.md / CODE_OF_CONDUCT.md
├── Dockerfile / .dockerignore
└── .github/workflows/test.yml
```

## Quality and supply chain

- **Tests**: 22 tests cover box parsing, text/attachment/rotation handling, real export verification, old-database upgrades, the web path, save retry, and the legacy `demo` CLI alias.
- **Coverage**: local `coverage` 77%; CI enforces `coverage report --fail-under=70` and keeps `coverage.xml`.
- **Codecov**: `codecov/codecov-action@v4` uploads `coverage.xml`; use the Actions and Codecov pages for the authoritative run.
- **Static checks**: `ruff check .` passes; `mypy mask_copy` reports 0 issues across 20 source files.
- **Dependency audit**: `pip-audit --skip-editable` reports no known vulnerabilities on the locked environment.
- **Old database regression**: v0.1.2 and v0.1.4 fixtures are snapshotted, upgraded, and compared in CI; an empty database upgrade is also kept.
- **Container**: the CI `docker` job builds and probes `/app`; not re-run locally because Docker is absent.
- **Real users and scale**: no real-user trial, 30-page stress test, or real model-key validation; no claim that 85/100 or UI 24/30 has been signed off.
- **Release**: [v0.1.8](https://github.com/wushiyi105-jpg/mask-copy/releases/tag/v0.1.8) (462236420) has 15 uploaded assets; the tag CI 46248251750 JUnit/coverage/legacy checks are attached.

## Container verification

The Dockerfile uses `python:3.11-slim`, copies `uv` from `ghcr.io/astral-sh/uv`, installs locked dependencies with `uv sync --frozen --no-dev`, exposes 8000, and starts `uvicorn mask_copy.iface.web:app --host 0.0.0.0 --port 8000`. CI builds, starts, and probes `/app`.

## UI evidence

These are real screenshots from Playwright driving local Chrome against the running service, not mockups. All are from the same v0.1.8 build:

![Workbench 1280](assets/shots/mask-copy-v0.1.8-workbench-1280.png)

![Four pages, eight boxes confirmed 1280](assets/shots/mask-copy-v0.1.8-editor-page-1-1280.png)

![Rotated page, code masked 1280](assets/shots/mask-copy-v0.1.8-editor-page-3-1280.png)

![Actual output 1280](assets/shots/mask-copy-v0.1.8-final-1280.png)

- Desktop flow `assets/evidence/mask-copy-v0.1.8-flow.json`: record `7effdde903de`, 8 boxes across 4 pages; export `2916eb495045`; history reopens the 4-page output. `ready.total_rows=8` is the CSV non-empty data-row count, excluding the header and blank lines.
- Mobile flow: record `43771251b35f`, 7 boxes across 4 pages (3/3, 2/2, 1/1 rotated, 1/1); export `4e56587ca752`; the history page is reopened and the actual PDF and CSV are downloaded. Mobile output `assets/mask-copy-masked-v0.1.8-mobile.pdf` is 205318 bytes with SHA-256 `9f0b834adddb61d25a5da173cafcbcacb8b21d36452e25da8f4966d5caef1178`.
- Record list now separates `待确认` (draft), `可导出` (all boxes confirmed preview), and `已导出` (artifact).
- The record page states the verification scope: boxes mask the selected value rows; text outside the boxes may still be readable on the page image.
- Screenshots: 35 PNGs (`assets/mask-copy-v0.1.8-screenshots.zip`, 2203121 bytes, SHA-256 `ffa32604bd4274aae14b19eaf27815cdccab727b73b98a509227e8f33d15922d`); includes 8 artifact pages (desktop and mobile, four pages each) and the full mobile editor.
- Videos: `assets/evidence/videos/mask-copy-v0.1.8-desktop.webm` (27.04s, 1280×1200) and `...-mobile.webm` (26.96s, 390×844). `assets/demo.gif` is 2× desktop speed: 880×825, 81 frames, 13.5s.
- Four widths: `mask-copy-v0.1.8-final-360/390/768/1280.png`; settings after refresh: `...-settings-1280.png` and `...-settings-390.png`.
- Save retry: success record `962d97fa3361` (two aborts, third request succeeds; database status is `partial`, meaning the save retry succeeded, not that a 4-page artifact was finished); failed record `447ad7ccfff9` keeps boxes and CSV through three aborts and a manual save. See `assets/evidence/mask-copy-v0.1.8-save-retry.json`.
- Pixel verification: every desktop/mobile box has dark ratio 1.0; outside-box mean absolute difference from the source render is 0.03–0.097 per page; raw text is three newline characters, stripped text 0; attachments 0; only `Title`/`CreationDate`/`ModDate` remain, with Title `<record>-masked`.

## Author

shiyi · GitHub [@wushiyi105-jpg](https://github.com/wushiyi105-jpg) · 18384198104

MIT License, see [LICENSE](./LICENSE).
