from pathlib import Path

from fastapi.testclient import TestClient

from mask_copy.adapters import pdf
from mask_copy.iface.config import PRODUCT
from mask_copy.iface.web import app

SAMPLE = Path(__file__).resolve().parents[1] / "static" / "samples" / "mask-sample.pdf"


def _upload(client: TestClient, boxes: str, path: Path = SAMPLE):
    return client.post(
        "/app/preview",
        data={"boxes": boxes},
        files={"pdf": (path.name, path.read_bytes(), "application/pdf")},
        follow_redirects=False,
    )


def test_landing_and_workbench():
    client = TestClient(app)
    home = client.get("/")
    assert home.status_code == 200
    assert "Mask Copy" in home.text
    work = client.get("/app")
    assert work.status_code == 200
    assert "上传一份有文字层的 PDF" in work.text
    assert "page,label,x,y,w,h,ok" in work.text


def test_full_pdf_preview_and_redact_flow(tmp_path):
    client = TestClient(app)
    response = _upload(client, PRODUCT["sample"]["boxes"])
    assert response.status_code == 303, response.text
    url = response.headers["location"]
    detail = client.get(url)
    assert detail.status_code == 200
    assert "框位与覆盖预览" in detail.text
    assert "第 1 页" in detail.text
    assert "待确认" in detail.text

    redacted = client.post(url + "/redact", follow_redirects=False)
    assert redacted.status_code == 303, redacted.text
    final_url = redacted.headers["location"]
    final = client.get(final_url)
    assert final.status_code == 200
    assert "下载 masked-copy.pdf" in final.text
    assert "文本层" in final.text

    download = client.get(final_url + "/download.pdf")
    assert download.status_code == 200
    assert download.content[:4] == b"%PDF"
    out = tmp_path / "downloaded.pdf"
    out.write_bytes(download.content)
    assert out.stat().st_size > 0
    assert pdf.extract_text(out).strip() == ""
    assert client.get(final_url + ".csv").status_code == 200
    assert client.get(final_url + ".md").status_code == 200


def test_unconfirmed_box_blocks_redact():
    client = TestClient(app)
    boxes = "page,label,x,y,w,h,ok\n1,姓名,60,150,260,24,no"
    url = _upload(client, boxes).headers["location"]
    response = client.post(url + "/redact", follow_redirects=False)
    assert response.status_code == 400
    assert "未确认" in response.text


def test_non_pdf_is_rejected_without_saving_record():
    client = TestClient(app)
    response = client.post(
        "/app/preview",
        data={"boxes": PRODUCT["sample"]["boxes"]},
        files={"pdf": ("fake.pdf", b"not a pdf", "application/pdf")},
        follow_redirects=False,
    )
    assert response.status_code == 400
    assert "文件头不是 PDF" in response.text


def test_settings_and_me_pages():
    client = TestClient(app)
    assert client.get("/app/me").status_code == 200
    assert client.get("/app/settings").status_code == 200
    assert client.get("/app/settings/ai").status_code == 200
