# Security Policy

## Supported versions

| Version | Supported |
| --- | --- |
| 0.1.12 | Yes |
| 0.1.11 and earlier | No |

Security fixes land in the current 0.1.x release. Published tags and GitHub Releases are immutable; a fix gets a new version rather than a moved tag.

## Reporting a vulnerability

Please do **not** open a public issue for a vulnerability or a suspected data leak. Use GitHub's private vulnerability reporting:

<https://github.com/wushiyi105-jpg/mask-copy/security/advisories/new>

Include:

- affected version, commit, or Release URL;
- a minimal reproduction, ideally a PDF that does not contain real personal data;
- impact: what can be read, changed, or leaked;
- any known mitigation.

You should receive an acknowledgement within 7 days. If the report is valid, we will agree on a disclosure date after a fix is available. Please avoid testing against other people's deployments or uploading real identity documents.

## Scope

In scope:

- bypassing the page/box confirmation gate;
- output PDF retaining extractable text, attachments, or source metadata values;
- path traversal or arbitrary file read/write through uploads, previews, artifacts, or record IDs;
- model-key disclosure through pages, logs, or API responses;
- dependency vulnerabilities that affect the shipped app.

Out of scope:

- content outside the confirmed boxes remaining readable on a page image (this is documented behavior);
- denial of service from a deliberately huge PDF on your own machine;
- findings that require a compromised host, browser extension, or stolen OS account.

## Security practices

- Uploads are type-checked by PDF header and stored under `data/`.
- Preview and artifact page images are served only from `data/previews|artifacts/<12-hex-id>/page-N.png`; settings, uploads, databases, and arbitrary `data/` files are not exposed. Record IDs are validated before lookup.
- Output PDFs are reopened and checked for text, attachments, and a metadata allowlist before delivery.
- Model keys are encrypted with Fernet and shown only as a masked suffix.
- CI runs `ruff`, `mypy`, the test suite with a coverage gate, `pip-audit --skip-editable`, old-database upgrades, and a Docker build/probe.
- No real user data, real model key, or production deployment is included in this repository.

