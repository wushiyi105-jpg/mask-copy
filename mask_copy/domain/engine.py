"""遮挡覆盖：按页确认框选，未核对页不导出为完成。"""
from __future__ import annotations

from typing import Any

from ._base import DomainError, finish, list_section, rows, table_section


def run(fields: dict[str, Any]) -> dict[str, Any]:
    pages = rows(str(fields.get("pages", "")), ("page", "w", "h", "status"), "页面")
    boxes = rows(str(fields.get("boxes", "")), ("page", "label", "x", "y", "w", "h", "ok"), "遮挡框")
    page_map = {p["page"]: p for p in pages}
    by_page: dict[str, list[dict[str, str]]] = {}
    for b in boxes:
        if b["page"] not in page_map:
            raise DomainError(f"遮挡框指向不存在的页：{b['page']}")
        x, y, w, h = int(b["x"]), int(b["y"]), int(b["w"]), int(b["h"])
        if min(x, y, w, h) < 0 or w == 0 or h == 0:
            raise DomainError(f"遮挡框尺寸无效：{b['label']}")
        if x + w > int(page_map[b["page"]]["w"]) or y + h > int(page_map[b["page"]]["h"]):
            raise DomainError(f"遮挡框超出页面：{b['label']}")
        by_page.setdefault(b["page"], []).append(b)
    out, pending = [], []
    for p in pages:
        pboxes = by_page.get(p["page"], [])
        unconfirmed = [b["label"] for b in pboxes if b["ok"].lower() not in {"yes", "y", "true"}]
        total_area = int(p["w"]) * int(p["h"])
        cover = round(sum(int(b["w"]) * int(b["h"]) for b in pboxes if b["ok"].lower() in {"yes", "y", "true"}) / total_area * 100, 1)
        finished = p["status"] == "checked" and not unconfirmed
        out.append([p["page"], len(pboxes), f"{cover}%", "已完成" if finished else "待核对"])
        if not finished:
            pending.append(f"第 {p['page']} 页：{('、'.join(unconfirmed) or '页面未标记已核对')}")
    status = "partial" if pending else "ok"
    summary = f"{len(pages) - len(pending)} 页已核对，{len(pending)} 页待处理。"
    sections = [table_section("逐页覆盖", ["页", "框数", "已确认面积", "状态"], out),
                list_section("待核对", pending or ["全部页已核对。"])]
    return finish(status, "遮挡副本核对", summary,
                  [{"label": "页数", "value": str(len(pages))}, {"label": "待核对", "value": str(len(pending)), "tone": "bad" if pending else "good"}],
                  sections, "遮挡核对.csv", ["page", "boxes", "coverage", "status"], out)
