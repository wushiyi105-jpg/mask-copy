"""CI 用：确认旧库通过正式 Alembic 到 head，记录、框位、确认状态和下载摘要不变。"""
import hashlib
import json
import os
import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from mask_copy.adapters.db import store
from mask_copy.iface.web import app

DB = Path(os.environ["MASK_COPY_DB"])
SNAPSHOT = Path(os.environ["LEGACY_SNAPSHOT"])
RECORD_ID = os.environ["LEGACY_RECORD_ID"]
EXPECTED_BYTES = int(os.environ["LEGACY_BYTES"])
EXPECTED_SHA = os.environ["LEGACY_SHA"].lower()

before = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
with sqlite3.connect(DB) as conn:
    conn.row_factory = sqlite3.Row
    after_rows = [dict(row) for row in conn.execute("select id,status,fields,result from records order by id")]
    version = conn.execute("select version_num from alembic_version").fetchone()[0]
    unknown = conn.execute("select count(*) from records where source_version='legacy-unknown'").fetchone()[0]
    guessed = conn.execute("select count(*) from records where source_version='v0.1.2'").fetchone()[0]

after = {"ids": [r["id"] for r in after_rows], "records": {r["id"]: r for r in after_rows}}
assert version == "0002", version
assert after["ids"] == before["ids"], (before["ids"], after["ids"])
for rid in before["ids"]:
    assert after["records"][rid]["status"] == before["records"][rid]["status"], rid
    assert after["records"][rid]["fields"] == before["records"][rid]["fields"], rid
    assert after["records"][rid]["result"] == before["records"][rid]["result"], rid
assert unknown == len(before["ids"]), (unknown, len(before["ids"]))
assert guessed == 0, guessed

client = TestClient(app)
detail = client.get(f"/app/records/{RECORD_ID}")
assert detail.status_code == 200, detail.text
record = store.get(RECORD_ID)
assert record is not None
boxes = record["fields"]["boxes"]
assert str(boxes).count("\n") >= 1

download = client.get(f"/app/records/{RECORD_ID}/download.pdf")
assert download.status_code == 200
assert download.content[:4] == b"%PDF"
assert len(download.content) == EXPECTED_BYTES, len(download.content)
assert hashlib.sha256(download.content).hexdigest() == EXPECTED_SHA

print(
    f"legacy-db-ok version={version} records={len(before['ids'])} "
    f"source_version=legacy-unknown artifact_bytes={len(download.content)} "
    f"artifact_sha256={EXPECTED_SHA} record={RECORD_ID}"
)
