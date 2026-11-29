"""CI 用：在正式 Alembic 升级前快照旧库的记录、框位和结果。"""
import json
import os
import sqlite3
from pathlib import Path

db = Path(os.environ["MASK_COPY_DB"])
out = Path(os.environ["LEGACY_SNAPSHOT"])

with sqlite3.connect(db) as conn:
    conn.row_factory = sqlite3.Row
    rows = [dict(row) for row in conn.execute("select id,status,fields,result from records order by id")]

payload = {"ids": [r["id"] for r in rows], "records": {r["id"]: r for r in rows}}
out.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2), encoding="utf-8")
print(f"snapshot={out} records={len(rows)} ids={','.join(payload['ids'])}")
