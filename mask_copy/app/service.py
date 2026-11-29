"""应用用例：生成遮挡预览、保存框位，确认后重建脱敏 PDF。"""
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


def resolve_path(value: str | Path) -> Path:
    """仓内相对路径按仓库根目录解析，兼容旧记录和 CI 临时库。"""
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    """补齐上一版记录：相对路径、逐页确认状态和实际成品页图。"""
    fields = dict(record.get("fields", {}))
    result = dict(record.get("result", {}))
    preview = dict(result.get("preview", {}))
    source = resolve_path(fields.get("pdf_path", ""))
    if preview.get("pages") and "page_status" not in preview and source.is_file():
        try:
            pages = pdf.inspect(source)
            boxes = parse_boxes(str(fields.get("boxes", "")))
            preview["page_status"] = _page_status(pages, boxes)
            preview["boxes"] = {number: [b for b in boxes if int(b["page"]) == number]
                                for number in range(1, len(pages) + 1)}
            result["preview"] = preview
            result["source_info"] = pdf.document_info(source)
        except Exception:
            pass
    artifact = resolve_path(fields.get("artifact_path", ""))
    if result.get("kind") == "mask-copy" and not result.get("output_preview") and artifact.is_file():
        out_dir = ARTIFACT_DIR / f"legacy-{record['id']}"
        out_dir.mkdir(parents=True, exist_ok=True)
        output_pages = []
        try:
            info = pdf.document_info(artifact)
            page_count = len(pdf.inspect(artifact))
            for page_number in range(1, page_count + 1):
                image_path = out_dir / f"page-{page_number}.png"
                image_w, image_h = pdf.render_preview(artifact, page_number, image_path)
                output_pages.append({
                    "number": page_number,
                    "w": round(image_w / pdf.PREVIEW_SCALE),
                    "h": round(image_h / pdf.PREVIEW_SCALE),
                    "image": f"/files/artifacts/legacy-{record['id']}/page-{page_number}.png",
                })
            result["output_preview"] = {"pages": output_pages, "info": info}
        except Exception:
            pass
    return {**record, "fields": fields, "result": result}


def _page_status(pages: list[dict[str, Any]], boxes: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for page in pages:
        number = int(page["number"])
        current = [b for b in boxes if int(b["page"]) == number]
        confirmed = [b for b in current if b["ok"]]
        pending = len(current) - len(confirmed)
        out[str(number)] = {
            "boxes": len(current),
            "confirmed": len(confirmed),
            "pending": pending if current else "无框",
            "rotation": int(page.get("rotation", 0)),
            "status": "可导出" if current and not pending else "待确认",
        }
    return out


def _metrics(pages: list[dict[str, Any]], boxes: list[dict[str, Any]], summary: dict[str, Any], info: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {"label": "页数", "value": str(len(pages))},
        {"label": "框", "value": f"{summary['confirmed']}/{len(boxes)} 已确认"},
        {"label": "源附件", "value": str(len(info.get("attachments", [])))},
        {"label": "待处理", "value": str(len(summary["pending"])), "tone": "bad" if summary["pending"] else "good"},
    ]


def _sections(pages: list[dict[str, Any]], boxes: list[dict[str, Any]], summary: dict[str, Any], info: dict[str, Any]) -> list[dict[str, Any]]:
    attachments = info.get("attachments", [])
    names = "、".join(a["name"] for a in attachments) or "无"
    text_pages = sum(1 for p in pages if p["chars"] > 0)
    return [
        {"heading": "逐页覆盖", "type": "table", "columns": ["页", "框数", "已确认面积", "状态"], "rows": summary["rows"]},
        {"heading": "文件检查", "type": "table", "columns": ["检查", "结果"], "rows": [
            ["页数", str(len(pages))],
            ["源附件", names],
            ["文字层", f"{text_pages}/{len(pages)} 页可提取"],
            ["源元数据", f"{len(info.get('metadata', {}))} 项"],
        ]},
        {"heading": "待处理", "type": "list", "items": summary["pending"] or ["全部框已确认，可以导出。"]},
    ]


def preview(fields: dict[str, Any], source: Path, source_name: str) -> dict[str, Any]:
    """上传后先生成页图，框可以为空；页面编辑器会把用户画的框再写回来。"""
    record_id = uuid4().hex[:12]
    pages = pdf.inspect(source)
    info = pdf.document_info(source)
    boxes = parse_boxes(str(fields.get("boxes", "")))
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
                   f"{len(summary['pending'])} 项待处理。画完并确认后才会生成脱敏副本。",
        "status": "partial" if pending else "ok",
        "metrics": _metrics(pages, boxes, summary, info),
        "sections": _sections(pages, boxes, summary, info),
        "preview": {"pages": preview_pages, "boxes": preview_boxes,
                    "page_status": _page_status(pages, boxes), "record_id": record_id},
        "pending": pending,
        "artifact": {"name": "遮挡框.csv", "content": _boxes_csv(boxes)},
        "source_info": info,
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


def update_boxes(record: dict[str, Any], boxes_text: str) -> dict[str, Any]:
    """把页面编辑器保存的框重新解析，刷新预览、逐页状态和导出条件。"""
    fields = record["fields"]
    source = resolve_path(fields.get("pdf_path", ""))
    if not source.is_file():
        raise DomainError("源 PDF 已不在临时目录，请重新上传")
    pages = pdf.inspect(source)
    info = pdf.document_info(source)
    boxes = parse_boxes(boxes_text)
    summary = summarize(pages, boxes)
    text_pages = sum(1 for p in pages if p["chars"] > 0)
    pending = list(summary["pending"])
    if text_pages == 0:
        pending.append("整份 PDF 未检测到文字层，请确认不是扫描件")
    preview = record["result"].get("preview", {})
    preview_boxes = {number: [b for b in boxes if int(b["page"]) == number] for number in range(1, len(pages) + 1)}
    result = {
        **record["result"],
        "summary": f"共 {len(pages)} 页、{len(boxes)} 个框；{summary['confirmed']} 个已确认，"
                   f"{len(summary['pending'])} 项待处理。画完并确认后才会生成脱敏副本。",
        "status": "partial" if pending else "ok",
        "metrics": _metrics(pages, boxes, summary, info),
        "sections": _sections(pages, boxes, summary, info),
        "pending": pending,
        "preview": {**preview, "pages": preview.get("pages", []), "boxes": preview_boxes,
                    "page_status": _page_status(pages, boxes), "record_id": record["id"]},
        "artifact": {"name": "遮挡框.csv", "content": _boxes_csv(boxes)},
        "source_info": info,
    }
    return {
        **record,
        "status": result["status"],
        "fields": {**fields, "boxes": boxes_text},
        "result": result,
        "summary": result["summary"],
    }


def redact(record: dict[str, Any], artifact_name: str = "") -> dict[str, Any]:
    """确认全部页面的框后真正重建 PDF，并复核输出文本层和附件。"""
    fields = record["fields"]
    boxes = parse_boxes(str(fields.get("boxes", "")))
    if not boxes:
        raise DomainError("还没有遮挡框，先在页面上画框并保存")
    source = resolve_path(fields.get("pdf_path", ""))
    if not source.is_file():
        raise DomainError("源 PDF 已不在临时目录，请重新上传")
    pages = pdf.inspect(source)
    summary = summarize(pages, boxes)
    if summary["pending"]:
        raise DomainError("还有页面没有框或框未确认：" + "；".join(summary["pending"][:4]))
    new_id = uuid4().hex[:12]
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    target = ARTIFACT_DIR / f"{new_id}-masked.pdf"
    info = pdf.redact(source, boxes, target)
    remaining = pdf.extract_text(target).strip()
    if remaining:
        target.unlink(missing_ok=True)
        raise DomainError("导出后仍能提取到文字，已拒绝交付；请重新预览")
    output_info = pdf.document_info(target)
    if output_info["attachments"]:
        target.unlink(missing_ok=True)
        raise DomainError("导出后仍带有附件，已拒绝交付")
    unexpected_metadata = set(output_info.get("metadata", {})) - {"Title", "CreationDate", "ModDate"}
    if unexpected_metadata:
        target.unlink(missing_ok=True)
        raise DomainError(
            "导出后元数据包含未允许字段：" + "、".join(sorted(unexpected_metadata)) + "；已拒绝交付"
        )
    output_pages = []
    for page_number in range(1, info["pages"] + 1):
        image_path = ARTIFACT_DIR / new_id / f"page-{page_number}.png"
        image_w, image_h = pdf.render_preview(target, page_number, image_path)
        output_pages.append({
            "number": page_number,
            "w": round(image_w / pdf.PREVIEW_SCALE),
            "h": round(image_h / pdf.PREVIEW_SCALE),
            "image": f"/files/artifacts/{new_id}/page-{page_number}.png",
        })
    preview = record["result"].get("preview", {})
    source_info = record["result"].get("source_info") or pdf.document_info(source)
    result = {
        "kind": "mask-copy",
        "title": "脱敏副本",
        "summary": f"已生成 {info['pages']} 页图像层 PDF，{len(boxes)} 个框全部填黑；"
                   f"复核文本层为空、附件为 0，被遮文字不可搜索、复制或提取。",
        "status": "ok",
        "metrics": [
            {"label": "输出页数", "value": str(info["pages"])},
            {"label": "遮挡框", "value": str(len(boxes))},
            {"label": "文件大小", "value": f"{info['bytes'] / 1024:.1f} KB"},
            {"label": "文本层（脱敏后）", "value": "空", "tone": "good"},
        ],
        "sections": [
            {"heading": "复核结果", "type": "table", "columns": ["检查", "结果"],
             "rows": [
                 ["输出格式", "图像层 PDF"],
                 ["被遮文字提取", "0 字符"],
                 ["源附件", "、".join(a["name"] for a in source_info.get("attachments", [])) or "无"],
                 ["输出附件", "0"],
                 ["源元数据", f"{len(source_info.get('metadata', {}))} 项"],
                 ["输出元数据", f"{len(output_info.get('metadata', {}))} 项"],
             ]},
            {"heading": "框清单", "type": "table", "columns": ["页", "标签", "x", "y", "w", "h"],
             "rows": [[b["page"], b["label"], b["x"], b["y"], b["w"], b["h"]] for b in boxes]},
        ],
        "download": f"/app/records/{new_id}/download.pdf",
        "artifact": {"name": f"{new_id}-遮挡框.csv", "content": _boxes_csv(boxes)},
        "preview": preview,
        "output_preview": {"pages": output_pages, "info": output_info},
        "source_info": source_info,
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


__all__ = ["execute", "preview", "update_boxes", "redact", "clear_preview", "DomainError", "PREVIEW_DIR", "ARTIFACT_DIR"]
