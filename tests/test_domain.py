import csv
import json
from pathlib import Path

import pytest

from mask_copy.adapters import pdf
from mask_copy.domain.engine import parse_boxes, summarize
from mask_copy.domain.reconcile import DomainError, run
from mask_copy.iface.config import PRODUCT

SAMPLE = Path(__file__).resolve().parents[1] / "static" / "samples" / "mask-sample.pdf"


def test_parse_boxes_marks_confirmation_and_rejects_bad_geometry():
    boxes = parse_boxes(PRODUCT["sample"]["boxes"])
    assert len(boxes) == 6
    assert all(b["ok"] for b in boxes)
    bad = parse_boxes("page,label,x,y,w,h,ok\n1,越界,580,100,40,20,yes")
    with pytest.raises(DomainError, match="超出页面"):
        summarize([{"number": 1, "w": 595, "h": 842}], bad)


def test_text_mode_still_reports_pending_pages():
    pages = "page,w,h,status\n1,595,842,checked\n2,595,842,unchecked"
    boxes = "page,label,x,y,w,h,ok\n1,姓名,60,70,180,30,yes\n2,账号,60,140,260,30,no"
    result = run({"pages": pages, "boxes": boxes})
    assert result["status"] == "partial"
    assert "1 项待处理" in result["summary"]
    assert "2" in json.dumps(result["sections"], ensure_ascii=False)


def test_sample_pdf_really_has_text_layer_and_edge_features():
    pages = pdf.inspect(SAMPLE)
    info = pdf.document_info(SAMPLE)
    assert len(pages) == 4
    assert pages[0]["chars"] > 100
    assert "LIN ZHIYUAN" in pages[0]["text"]
    assert "6222 0202 0000 9876 543" in pages[0]["text"]
    assert "+86 138 0000 1234" in pages[1]["text"]
    assert "HIDDEN CODE 9988" in pages[1]["text"]
    assert pages[2]["rotation"] == 90
    assert "ROTATED CODE 7788" in pages[2]["text"]
    assert info["attachments"][0]["name"] == "settlement.csv"
    assert info["attachments"][0]["bytes"] > 20


def test_redact_removes_searchable_text_and_attachments(tmp_path):
    from mask_copy.app import service

    boxes = PRODUCT["sample"]["boxes"]
    preview = service.preview({"boxes": boxes}, SAMPLE, SAMPLE.name)
    assert preview["result"]["preview"]["pages"][0]["image"].startswith("/files/previews/")
    assert preview["result"]["preview"]["page_status"]["3"]["rotation"] == 90
    final = service.redact(preview)
    target = Path(final["fields"]["artifact_path"])
    assert target.is_file()
    assert target.stat().st_size > 0
    assert pdf.extract_text(target).strip() == ""
    assert pdf.document_info(target)["attachments"] == []
    assert final["result"]["output_preview"]["pages"][0]["image"].startswith("/files/artifacts/")
    assert "脱敏副本" in final["result"]["title"]


def test_v011_sample_report_still_reads_as_legacy_data():
    rows = list(csv.DictReader((Path(__file__).resolve().parents[1] / "assets" / "mask-copy-v0.1.1-sample.csv").open(encoding="utf-8")))
    assert [r["page"] for r in rows] == ["1", "2", "3", "4"]
    assert rows[0]["boxes"] == "2"
    assert rows[3]["boxes"] == "0"
    legacy = run({
        "pages": "page,w,h,status\n1,595,842,checked\n2,595,842,checked\n3,595,842,checked\n4,595,842,checked",
        "boxes": "page,label,x,y,w,h,ok\n1,姓名,60,70,180,30,yes\n1,账号,60,140,260,30,yes\n2,账号,60,140,260,30,yes\n2,邮箱,60,200,260,30,yes\n3,邮箱,60,200,260,30,yes",
    })
    assert legacy["status"] == "partial"
    assert "第 4 页" in json.dumps(legacy["sections"], ensure_ascii=False)
