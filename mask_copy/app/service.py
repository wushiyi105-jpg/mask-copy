"""应用用例：生成遮挡预览、确认后重建脱敏 PDF。"""
from __future__ import annotations

import csv
import io
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from mask_copy.adapters import pdf
from mask_copy.domain.engine import parse_boxes, run, summarize
from mask_copy.domain.reconcile import DomainError

ROOT = Path(__file__).resolve().parents[2]
PREVIEW_DIR = ROOT / "data" / "previews"
ARTIFACT_DIR = ROOT / "data" / "artifacts"


def _now() -> str:
    return datetime.now().astimezone().isoformat()


def preview(fields: dict[str, Any], source: Path, source_name: str) -> dict[str, Any]:
    """第一阶段：只渲染页图和框，不生成可下载副本。"""
    record_id = uuid4().hex[:12]
    pages = pdf.inspect(source)
    boxes = parse_boxes(str(fields.get("boxes", "")))
    if not boxes:
        raise DomainError("至少需要一个遮挡框")
    summary = summarize(pages, boxes)
    out_dir = PREVIEW_DIR / record_id
    out_dir.mkdir(parents=True, exist_ok=True)
    preview_pages = []
    for page in pages:
        image_path = out_dir / f"page-{page['number']}.png"
        image_w, image_h = pdf.render_preview(source, page["number"], image_path)
        preview_pages.append({**page, "image_w": image_w, "image_h": image_h,
                             "image": f"/files/previews/{record_id}/page-{page['number']}.png"})
    preview_boxes = {number: [b for b in boxes if int(b["page"]) == number] for number in range(1, len(pages) + 1)}
    text_pages = sum(1 for p in pages if p["chars"] > 0)
    pending = list(summary["pending"])
    if text_pages == 0:
        pending.append("整份 PDF 未检测到文字层，请确认不是扫描件")
    result = {
        "kind": "mask-preview",
        "title": "遮挡预览（尚未导出）",
        "summary": f"共 {len(pages)} 页、{len(boxes)} 个框；{summary['confirmed']} 个已确认，"
                   f"{len(summary['pending'])} 项待处理。确认后才会生成脱敏副本。",
        "status": "partial" if pending else "ok",
        "metrics": [
            {"label": "页数", "value": str(len(pages))},
            {"label": "框", "value": f"{summary['confirmed']}/{len(boxes)} 已确认"},
            {"label": "文字层可提取", "value": f"{text_pages}/{len(pages)}"},
            {"label": "待处理", "value": str(len(pending)), "tone": "bad" if pending else "good"},
        ],
        "sections": [
            {"heading": "逐页覆盖", "type": "table", "columns": ["页", "框数", "已确认面积", "状态"], "rows": summary["rows"]},
            {"heading": "待处理", "type": "list", "items": pending or ["全部框已确认，可以导出。"]},
        ],
        "preview": {"pages": preview_pages, "boxes": preview_boxes, "record_id": record_id},
        "pending": pending,
        "artifact": {"name": "遮挡框.csv", "content": _boxes_csv(boxes)},
    }
    return {
        "id": record_id,
        "kind": "mask-copy",
        "status": "draft",
        "created_at": _now(),
        "fields": {"pdf_path": str(source.resolve()), "pdf_name": source_name, "boxes": fields.get("boxes", "")},
        "result": result,
        "summary": result["summary"],
    }


def redact(record: dict[str, Any], artifact_name: str = "") -> dict[str, Any]:
    """第二阶段：确认框后真正重建 PDF，并复核输出没有文字层。"""
    fields = record["fields"]
    boxes = parse_boxes(str(fields.get("boxes", "")))
    if not boxes:
        raise DomainError("没有遮挡框，无法导出")
    if any(not b["ok"] for b in boxes):
        raise DomainError("还有未确认的框，请把 ok 改为 yes 或删除该框后再导出")
    source = Path(fields.get("pdf_path", ""))
    if not source.is_file():
        raise DomainError("源 PDF 已不在临时目录，请重新上传")
    new_id = uuid4().hex[:12]
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    target = ARTIFACT_DIR / f"{new_id}-masked.pdf"
    info = pdf.redact(source, boxes, target)
    remaining = pdf.extract_text(target).strip()
    if remaining:
        target.unlink(missing_ok=True)
        raise DomainError("导出后仍能提取到文字，已拒绝交付；请重新预览")
    preview = record["result"].get("preview", {})
    result = {
        "kind": "mask-copy",
        "title": "脱敏副本",
        "summary": f"已生成 {info['pages']} 页图像层 PDF，{len(boxes)} 个框全部填黑；"
                   f"复核文本层为空，被遮文字不可搜索、复制或提取。",
        "status": "ok",
        "metrics": [
            {"label": "输出页数", "value": str(info["pages"])},
            {"label": "遮挡框", "value": str(len(boxes))},
            {"label": "文件大小", "value": f"{info['bytes'] / 1024:.1f} KB"},
            {"label": "文本层（脱敏后）", "value": "空", "tone": "good"},
        ],
        "sections": [
            {"heading": "复核结果", "type": "table", "columns": ["检查", "结果"],
             "rows": [["输出格式", "图像层 PDF"], ["被遮文字提取", "0 字符"], ["框数", str(len(boxes))]]},
            {"heading": "框清单", "type": "table", "columns": ["页", "标签", "x", "y", "w", "h"],
             "rows": [[b["page"], b["label"], b["x"], b["y"], b["w"], b["h"]] for b in boxes]},
        ],
        "download": f"/app/records/{new_id}/download.pdf",
        "artifact": {"name": f"{new_id}-遮挡框.csv", "content": _boxes_csv(boxes)},
        "preview": preview,
        "source_name": fields.get("pdf_name", ""),
    }
    return {
        "id": new_id,
        "kind": "mask-copy",
        "status": "ok",
        "created_at": _now(),
        "fields": {**fields, "artifact_path": str(target.resolve())},
        "result": result,
        "summary": result["summary"],
    }


def _boxes_csv(boxes: list[dict[str, Any]]) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["page", "label", "x", "y", "w", "h", "ok"])
    for b in boxes:
        writer.writerow([b["page"], b["label"], b["x"], b["y"], b["w"], b["h"], "yes" if b["ok"] else "no"])
    return out.getvalue()


def execute(fields: dict[str, Any]) -> dict[str, Any]:
    """文本模式兼容入口（不带 PDF 文件）。真实产品走 preview/redact。"""
    result = run(fields)
    return {
        "id": uuid4().hex[:12],
        "kind": "mask-copy",
        "status": result.get("status", "ok"),
        "created_at": _now(),
        "fields": fields,
        "result": result,
        "summary": result.get("summary", ""),
    }


def clear_preview(record_id: str) -> None:
    shutil.rmtree(PREVIEW_DIR / record_id, ignore_errors=True)


__all__ = ["execute", "preview", "redact", "clear_preview", "DomainError", "PREVIEW_DIR", "ARTIFACT_DIR"]
