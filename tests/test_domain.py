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
    assert len(boxes) == 4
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


def test_sample_pdf_really_has_text_layer():
    pages = pdf.inspect(SAMPLE)
    assert len(pages) == 2
    assert pages[0]["chars"] > 100
    assert "LIN ZHIYUAN" in pages[0]["text"]
    assert "6222 0202 0000 9876 543" in pages[1]["text"]


def test_redact_removes_searchable_text(tmp_path):
    from mask_copy.app import service

    boxes = PRODUCT["sample"]["boxes"]
    preview = service.preview({"boxes": boxes}, SAMPLE, SAMPLE.name)
    assert preview["result"]["preview"]["pages"][0]["image"].startswith("/files/previews/")
    final = service.redact(preview)
    target = Path(final["fields"]["artifact_path"])
    assert target.is_file()
    assert target.stat().st_size > 0
    assert pdf.extract_text(target).strip() == ""
    assert "脱敏副本" in final["result"]["title"]
