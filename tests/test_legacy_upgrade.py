import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "mask-copy-v0.1.2.db"


def test_v012_database_upgrades_old_record_and_artifact(tmp_path):
    """上一发布版数据库在临时目录打开后，旧记录、框位、确认状态和产物仍可回访。"""
    db = tmp_path / "legacy-v0.1.2.db"
    shutil.copy(FIXTURE, db)
    code = """
from fastapi.testclient import TestClient
from mask_copy.iface.web import app
from mask_copy.adapters.db import store

client = TestClient(app)
record_id = "caa726cb6f18"
response = client.get(f"/app/records/{record_id}")
assert response.status_code == 200, response.text
record = store.get(record_id)
assert record is not None
assert record["result"]["preview"]["page_status"]["1"]["confirmed"] == 2
assert record["result"]["preview"]["page_status"]["2"]["confirmed"] == 2
assert len(record["result"]["output_preview"]["pages"]) == 2

response = client.get(f"/app/records/{record_id}/download.pdf")
assert response.status_code == 200, response.text
assert response.content[:4] == b"%PDF"
assert len(response.content) == 105155

boxes = record["fields"]["boxes"]
response = client.post(f"/app/records/{record_id}/boxes", data={"boxes": boxes}, follow_redirects=False)
assert response.status_code == 303, response.text
record = store.get(record_id)
assert record["status"] == "ok"
assert record["result"]["preview"]["page_status"]["2"]["confirmed"] == 2
print("legacy-ok")
"""
    env = {**os.environ, "MASK_COPY_DB": str(db), "PYTHONPATH": str(ROOT)}
    completed = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env,
                               capture_output=True, text=True, check=False)
    assert completed.returncode == 0, completed.stderr
    assert "legacy-ok" in completed.stdout
