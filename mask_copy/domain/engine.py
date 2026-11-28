"""遮挡覆盖：框坐标解析、页覆盖与导出前检查。"""
from __future__ import annotations

import csv
import io
from typing import Any

from ._base import DomainError, finish, list_section, rows, table_section

REQUIRED = ("page", "label", "x", "y", "w", "h", "ok")
CONFIRMED = {"yes", "y", "true", "1"}


def parse_boxes(text: str) -> list[dict[str, Any]]:
    """解析遮挡框 CSV；坐标使用 PDF 点，原点在页面左上角。"""
    if not text.strip():
        return []
    reader = csv.DictReader(io.StringIO(text.strip()))
    missing = [name for name in REQUIRED if name not in (reader.fieldnames or [])]
    if missing:
        raise DomainError("遮挡框表缺少列：" + "、".join(missing))
    out: list[dict[str, Any]] = []
    for line_no, raw in enumerate(reader, start=2):
        label = str(raw.get("label") or "").strip()
        if not label:
            raise DomainError(f"第 {line_no} 行缺少 label")
        try:
            page = int(str(raw["page"]).strip())
            x = int(str(raw["x"]).strip())
            y = int(str(raw["y"]).strip())
            w = int(str(raw["w"]).strip())
            h = int(str(raw["h"]).strip())
        except (TypeError, ValueError) as exc:
            raise DomainError(f"第 {line_no} 行的 page/x/y/w/h 必须是整数") from exc
        if page < 1:
            raise DomainError(f"第 {line_no} 行 page 必须从 1 开始")
        if min(x, y, w, h) < 0 or w == 0 or h == 0:
            raise DomainError(f"第 {line_no} 行遮挡框尺寸无效")
        ok = str(raw.get("ok") or "").strip().lower()
        out.append({"page": page, "label": label, "x": x, "y": y, "w": w, "h": h, "ok": ok in CONFIRMED})
    return out


def summarize(pages: list[dict[str, Any]], boxes: list[dict[str, Any]]) -> dict[str, Any]:
    """检查框是否越界，并按页汇总已确认覆盖面积。"""
    page_map = {int(p["number"]): p for p in pages}
    by_page: dict[int, list[dict[str, Any]]] = {}
    for box in boxes:
        if box["page"] not in page_map:
            raise DomainError(f"遮挡框指向不存在的页：{box['page']}")
        page = page_map[box["page"]]
        if box["x"] + box["w"] > int(page["w"]) or box["y"] + box["h"] > int(page["h"]):
            raise DomainError(f"遮挡框超出页面：第 {box['page']} 页「{box['label']}」")
        by_page.setdefault(int(box["page"]), []).append(box)
    out, pending = [], []
    for number, page in page_map.items():
        pboxes = by_page.get(number, [])
        confirmed = [b for b in pboxes if b["ok"]]
        area = int(page["w"]) * int(page["h"])
        covered = sum(int(b["w"]) * int(b["h"]) for b in confirmed)
        cover = round(covered / area * 100, 1) if area else 0.0
        unconfirmed = [str(b["label"]) for b in pboxes if not b["ok"]]
        status = "可导出" if pboxes and not unconfirmed else "待确认"
        out.append([number, len(pboxes), f"{cover}%", status])
        for label in unconfirmed:
            pending.append(f"第 {number} 页「{label}」：框未确认")
        if not pboxes:
            pending.append(f"第 {number} 页：还没有遮挡框")
    return {
        "pages": len(pages),
        "boxes": len(boxes),
        "confirmed": sum(1 for b in boxes if b["ok"]),
        "pending": pending,
        "rows": out,
        "by_page": by_page,
    }


def run(fields: dict[str, Any]) -> dict[str, Any]:
    """文本模式兼容入口：只做页面与框的文本核对，不产出 PDF。"""
    page_rows = rows(str(fields.get("pages", "")), ("page", "w", "h", "status"), "页面")
    boxes = parse_boxes(str(fields.get("boxes", "")))
    pages = [{"number": int(p["page"]), "w": int(p["w"]), "h": int(p["h"])} for p in page_rows]
    summary = summarize(pages, boxes)
    status = "partial" if summary["pending"] else "ok"
    text = f"{summary['confirmed']} 个已确认框，{len(summary['pending'])} 项待处理。"
    sections = [
        table_section("逐页覆盖", ["页", "框数", "已确认面积", "状态"], summary["rows"]),
        list_section("待核对", summary["pending"] or ["全部框已确认。"]),
    ]
    return finish(status, "遮挡副本核对", text,
                  [{"label": "页数", "value": str(summary["pages"])},
                   {"label": "待核对", "value": str(len(summary["pending"])),
                    "tone": "bad" if summary["pending"] else "good"}],
                  sections, "遮挡核对.csv", ["page", "boxes", "coverage", "status"], summary["rows"])


__all__ = ["parse_boxes", "summarize", "run"]
