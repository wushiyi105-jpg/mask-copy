import json
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
V012 = FIXTURES / "mask-copy-v0.1.2.db"
V014 = FIXTURES / "mask-copy-v0.1.4.db"
V014_ARTIFACT_SHA = "a62f85280bbd66110c2b4463d7a904d2db6012a84cb4c185a5500c994c802043"
V012_ARTIFACT_SHA = "1585cec7e680d258ecdd3eecdf3f707c0bb42e3935daa61526e66b398a9b519a"


def _copy_fixture(tmp_path: Path, fixture: Path, name: str) -> Path:
    db = tmp_path / name
    shutil.copy(fixture, db)
    return db


def _run_alembic(db: Path) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "MASK_COPY_DB": str(db)}
    return subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, env=env,
                          capture_output=True, text=True, check=False)


def _rows(db: Path) -> dict[str, dict[str, str]]:
    with sqlite3.connect(db) as conn:
        conn.row_factory = sqlite3.Row
        return {row["id"]: {"status": row["status"], "fields": row["fields"], "result": row["result"]}
                for row in conn.execute("select id,status,fields,result from records")}


def _boxes(fields: str) -> list[dict[str, object]]:
    result = []
    for line in fields.splitlines()[1:]:
        if not line.strip():
            continue
        page, label, x, y, w, h, ok = line.split(",")
        result.append({"page": int(page), "label": label, "x": int(x), "y": int(y),
                       "w": int(w), "h": int(h), "ok": ok == "yes"})
    return result


def test_v012_database_requires_and_passes_formal_alembic_upgrade(tmp_path):
    """无 alembic_version 的旧库走正式 upgrade head，记录与框位不变，来源不猜版本。"""
    db = _copy_fixture(tmp_path, V012, "legacy-v0.1.2.db")
    with sqlite3.connect(db) as conn:
        tables = {row[0] for row in conn.execute("select name from sqlite_master where type='table'")}
        assert "records" in tables
        assert "alembic_version" not in tables
        assert conn.execute("select count(*) from records").fetchone()[0] == 3
    before = _rows(db)

    completed = _run_alembic(db)
    assert completed.returncode == 0, completed.stdout + completed.stderr

    after = _rows(db)
    assert after.keys() == before.keys()
    for rid, row in before.items():
        assert after[rid] == row
    with sqlite3.connect(db) as conn:
        assert conn.execute("select version_num from alembic_version").fetchone()[0] == "0002"
        assert conn.execute("select count(*) from records where source_version='legacy-unknown'").fetchone()[0] == 3
        assert conn.execute("select count(*) from records where source_version='v0.1.2'").fetchone()[0] == 0


def test_v012_database_upgrades_old_record_and_artifact(tmp_path):
    """旧记录 ID、框坐标、每页确认状态、下载字节与摘要都保持。"""
    db = _copy_fixture(tmp_path, V012, "legacy-v0.1.2.db")
    completed = _run_alembic(db)
    assert completed.returncode == 0, completed.stdout + completed.stderr
    before = _rows(db)["caa726cb6f18"]
    expected_boxes = json.loads(before["fields"])["boxes"]

    code = f"""
import hashlib
from fastapi.testclient import TestClient
from mask_copy.iface.web import app
from mask_copy.adapters.db import store

client = TestClient(app)
record_id = "caa726cb6f18"
response = client.get(f"/app/records/{{record_id}}")
assert response.status_code == 200, response.text
record = store.get(record_id)
assert record is not None
assert record["fields"]["boxes"] == {expected_boxes!r}
assert record["result"]["preview"]["page_status"]["1"]["confirmed"] == 2
assert record["result"]["preview"]["page_status"]["2"]["confirmed"] == 2
assert len(record["result"]["output_preview"]["pages"]) == 2

response = client.get(f"/app/records/{{record_id}}/download.pdf")
assert response.status_code == 200, response.text
assert response.content[:4] == b"%PDF"
assert len(response.content) == 105155
assert hashlib.sha256(response.content).hexdigest() == "{V012_ARTIFACT_SHA}"

boxes = record["fields"]["boxes"]
response = client.post(f"/app/records/{{record_id}}/boxes", data={{"boxes": boxes}}, follow_redirects=False)
assert response.status_code == 303, response.text
record = store.get(record_id)
assert record["status"] == "ok"
assert record["result"]["preview"]["page_status"]["2"]["confirmed"] == 2
assert record["fields"]["boxes"] == {expected_boxes!r}
print("legacy-ok")
"""
    env = {**os.environ, "MASK_COPY_DB": str(db), "PYTHONPATH": str(ROOT)}
    completed = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env,
                               capture_output=True, text=True, check=False)
    assert completed.returncode == 0, completed.stderr
    assert "legacy-ok" in completed.stdout


def test_v014_fixture_upgrades_with_boxes_and_artifact(tmp_path):
    """上一发布版 v0.1.4 样本升级后，6 个框、4 页确认状态和产物摘要不变。"""
    db = _copy_fixture(tmp_path, V014, "legacy-v0.1.4.db")
    before = _rows(db)
    before_boxes = _boxes(json.loads(before["a948f07736e9"]["fields"])["boxes"])
    expected_boxes = json.loads(before["a948f07736e9"]["fields"])["boxes"]
    assert len(before_boxes) == 6
    assert [sum(1 for b in before_boxes if b["page"] == n) for n in range(1, 5)] == [2, 2, 1, 1]

    completed = _run_alembic(db)
    assert completed.returncode == 0, completed.stdout + completed.stderr

    after = _rows(db)
    assert after.keys() == before.keys()
    for rid, row in before.items():
        assert after[rid] == row
    with sqlite3.connect(db) as conn:
        assert conn.execute("select version_num from alembic_version").fetchone()[0] == "0002"
        assert conn.execute("select count(*) from records where source_version='legacy-unknown'").fetchone()[0] == 4
        assert conn.execute("select count(*) from records where source_version='v0.1.2'").fetchone()[0] == 0

    code = f"""
import hashlib
from fastapi.testclient import TestClient
from mask_copy.iface.web import app
from mask_copy.adapters.db import store

client = TestClient(app)
record_id = "a948f07736e9"
response = client.get(f"/app/records/{{record_id}}")
assert response.status_code == 200, response.text
record = store.get(record_id)
assert record is not None
assert len(record["result"]["preview"]["page_status"]) == 4
assert record["result"]["preview"]["page_status"]["1"]["boxes"] == 2
assert record["result"]["preview"]["page_status"]["2"]["boxes"] == 2
assert record["result"]["preview"]["page_status"]["3"]["boxes"] == 1
assert record["result"]["preview"]["page_status"]["4"]["boxes"] == 1
assert len(record["result"]["output_preview"]["pages"]) == 4

boxes = record["fields"]["boxes"]
response = client.post(f"/app/records/{{record_id}}/boxes", data={{"boxes": boxes}}, follow_redirects=False)
assert response.status_code == 303, response.text
record = store.get(record_id)
assert record["fields"]["boxes"] == {expected_boxes!r}
assert record["result"]["preview"]["page_status"]["1"]["confirmed"] == 2

response = client.get(f"/app/records/{{record_id}}/download.pdf")
assert response.status_code == 200, response.text
assert len(response.content) == 200067
assert hashlib.sha256(response.content).hexdigest() == "{V014_ARTIFACT_SHA}"
print("legacy-v014-ok")
"""
    env = {**os.environ, "MASK_COPY_DB": str(db), "PYTHONPATH": str(ROOT)}
    completed = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env,
                               capture_output=True, text=True, check=False)
    assert completed.returncode == 0, completed.stderr
    assert "legacy-v014-ok" in completed.stdout


V017 = FIXTURES / "mask-copy-v0.1.7.db"
V017_ARTIFACT_SHA = "80a2cb8bc8330028b7094ae50cbd9fd95be64951ad944fddf19298a057fbfdab"


def test_v017_fixture_upgrades_with_records_and_artifact(tmp_path):
    """上一发布版 v0.1.7 样本升级后，6 条记录、5 个框、4 页确认状态和下载摘要不变。"""
    db = _copy_fixture(tmp_path, V017, "legacy-v0.1.7.db")
    before = _rows(db)
    before_boxes = _boxes(json.loads(before["c7947e3b760f"]["fields"])["boxes"])
    expected_boxes = json.loads(before["c7947e3b760f"]["fields"])["boxes"]
    assert len(before_boxes) == 5
    assert [sum(1 for b in before_boxes if b["page"] == n) for n in range(1, 5)] == [2, 1, 1, 1]

    completed = _run_alembic(db)
    assert completed.returncode == 0, completed.stdout + completed.stderr

    after = _rows(db)
    assert after.keys() == before.keys()
    for rid, row in before.items():
        assert after[rid] == row
    with sqlite3.connect(db) as conn:
        assert conn.execute("select version_num from alembic_version").fetchone()[0] == "0002"
        assert conn.execute("select count(*) from records where source_version='legacy-unknown'").fetchone()[0] == 6
        assert conn.execute("select count(*) from records where source_version='v0.1.2'").fetchone()[0] == 0

    code = f"""
import hashlib
from fastapi.testclient import TestClient
from mask_copy.iface.web import app
from mask_copy.adapters.db import store

client = TestClient(app)
record_id = "c7947e3b760f"
response = client.get(f"/app/records/{{record_id}}")
assert response.status_code == 200, response.text
record = store.get(record_id)
assert record is not None
assert record["fields"]["boxes"] == {expected_boxes!r}
assert len(record["result"]["preview"]["page_status"]) == 4
assert record["result"]["preview"]["page_status"]["1"]["boxes"] == 2
assert record["result"]["preview"]["page_status"]["2"]["boxes"] == 1
assert record["result"]["preview"]["page_status"]["3"]["boxes"] == 1
assert record["result"]["preview"]["page_status"]["4"]["boxes"] == 1
assert len(record["result"]["output_preview"]["pages"]) == 4

response = client.get(f"/app/records/{{record_id}}/download.pdf")
assert response.status_code == 200, response.text
assert response.content[:4] == b"%PDF"
assert len(response.content) == 207331
assert hashlib.sha256(response.content).hexdigest() == "{V017_ARTIFACT_SHA}"
print("legacy-v017-ok")
"""
    env = {**os.environ, "MASK_COPY_DB": str(db), "PYTHONPATH": str(ROOT)}
    completed = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env,
                               capture_output=True, text=True, check=False)
    assert completed.returncode == 0, completed.stderr
    assert "legacy-v017-ok" in completed.stdout
