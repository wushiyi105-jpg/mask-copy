"""CI 用：确认 v0.1.2 旧库确实通过 Alembic 到 head，旧记录仍可打开和下载。"""
import os
import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from mask_copy.adapters.db import store
from mask_copy.iface.web import app

DB = Path(os.environ["MASK_COPY_DB"])

with sqlite3.connect(DB) as conn:
    version = conn.execute("select version_num from alembic_version").fetchone()[0]
    assert version == "0002", version
    migrated = conn.execute(
        "select count(*) from records where source_version = 'v0.1.2'"
    ).fetchone()[0]
    assert migrated == 3, migrated

client = TestClient(app)
record_id = "caa726cb6f18"
detail = client.get(f"/app/records/{record_id}")
assert detail.status_code == 200, detail.text
record = store.get(record_id)
assert record is not None
assert record["result"]["preview"]["page_status"]["1"]["confirmed"] == 2
assert record["result"]["preview"]["page_status"]["2"]["confirmed"] == 2

download = client.get(f"/app/records/{record_id}/download.pdf")
assert download.status_code == 200
assert download.content[:4] == b"%PDF"
assert len(download.content) == 105155

print(f"legacy-db-ok version={version} migrated={migrated} artifact_bytes={len(download.content)}")
