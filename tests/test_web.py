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
    assert "在页面上拖出遮挡范围" in detail.text
    assert "第 1 / 4 页" in detail.text
    assert "旋转页内部编号" in detail.text

    redacted = client.post(url + "/redact", follow_redirects=False)
    assert redacted.status_code == 303, redacted.text
    final_url = redacted.headers["location"]
    final = client.get(final_url)
    assert final.status_code == 200
    assert "原稿与成品对照" in final.text
    assert "成品页图" in final.text
    assert "输出附件" in final.text

    record_id = final_url.rsplit("/", 1)[-1]
    assert client.get(f"/files/artifacts/{record_id}/page-1.png").status_code == 200
    assert client.get(f"/files/artifacts/{record_id}/page-4.png").status_code == 200

    download = client.get(final_url + "/download.pdf")
    assert download.status_code == 200
    assert download.content[:4] == b"%PDF"
    out = tmp_path / "downloaded.pdf"
    out.write_bytes(download.content)
    assert out.stat().st_size > 0
    assert pdf.extract_text(out).strip() == ""
    assert pdf.document_info(out)["attachments"] == []
    assert client.get(final_url + ".csv").status_code == 200
    assert client.get(final_url + ".md").status_code == 200


def test_empty_boxes_open_editor_and_save(tmp_path):
    client = TestClient(app)
    response = _upload(client, "")
    assert response.status_code == 303, response.text
    url = response.headers["location"]
    detail = client.get(url)
    assert detail.status_code == 200
    assert "本页还没有框" in detail.text
    saved = client.post(url + "/boxes", data={"boxes": PRODUCT["sample"]["boxes"]}, follow_redirects=False)
    assert saved.status_code == 303, saved.text
    after = client.get(url)
    assert after.status_code == 200
    assert "8 个框" in after.text
    assert "旋转页内部编号" in after.text


def test_record_list_distinguishes_draft_and_exported():
    client = TestClient(app)
    draft = _upload(client, "page,label,x,y,w,h,ok\n1,姓名,60,174,230,24,yes")
    record_id = draft.headers["location"].rsplit("/", 1)[-1]
    listing = client.get("/app/records")
    assert listing.status_code == 200
    assert "待确认" in listing.text

    saved = client.post(f"/app/records/{record_id}/boxes", data={"boxes": PRODUCT["sample"]["boxes"]})
    assert saved.status_code == 200
    redacted = client.post(f"/app/records/{record_id}/redact", follow_redirects=False)
    assert redacted.status_code == 303
    listing = client.get("/app/records")
    assert "已导出" in listing.text


def test_pages_without_boxes_block_export():
    client = TestClient(app)
    boxes = "page,label,x,y,w,h,ok\n1,姓名,60,170,230,28,yes"
    url = _upload(client, boxes).headers["location"]
    response = client.post(url + "/redact", follow_redirects=False)
    assert response.status_code == 400
    assert "还有页面没有框" in response.text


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


def test_file_endpoint_only_serves_page_images():
    client = TestClient(app)
    response = _upload(client, PRODUCT["sample"]["boxes"])
    record_id = response.headers["location"].rsplit("/", 1)[-1]
    preview = client.get(f"/files/previews/{record_id}/page-1.png")
    assert preview.status_code == 200
    assert preview.headers["content-type"].startswith("image/png")
    for blocked in (
        f"/files/artifacts/{record_id}-masked.pdf",
        "/files/settings.json",
        "/files/mask-copy.db",
        "/files/uploads/sample.pdf",
        "/files/previews/../../mask-copy.db",
    ):
        assert client.get(blocked).status_code == 404


def test_help_describes_redaction_flow_and_author_anchor():
    client = TestClient(app)
    help_page = client.get("/help")
    assert help_page.status_code == 200
    assert 'id="project-author"' in help_page.text
    assert "masked-copy.pdf" in help_page.text
    assert "差异单" not in help_page.text
    assert "data/mask-copy.db" in help_page.text
