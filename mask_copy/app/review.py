"""AI 脱敏复核：判断、解释、处置说明，以及读取工具结果的有限规划。

模型只读应用层整理过的页面、框位、待处理项和工具返回。框是否越界、文本层是否
清空、附件与元数据是否剥离由领域层计算；工具不接受任意路径、网络地址或未登记动作。
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Callable, Literal

from pydantic import BaseModel, Field, ValidationError

from mask_copy.domain.engine import parse_boxes
from mask_copy.domain.reconcile import DomainError
from mask_copy.ports.model_client import ModelClient, ModelError

MAX_STEPS = 5
MAX_TEXT = 6000
LIMITS = "只依据本次预览/成品已计算的页面、框位、文本层、附件与元数据检查；不重新扫描图像像素，不判断遮挡后画面是否真实可读，也不替代人工逐页目检。"
ALLOWED_TOOLS = {
    "record_context": "读取本次记录的来源文件、页数、框位、待处理项和文本层/附件概况；无参数。",
    "pending_items": "读取待处理项清单（缺框页、未确认框、无文字层提示）；无参数。",
    "box_context": "读取一条已登记遮挡框的页面、标签和坐标；参数只能是本次框位中的 page 与 label。",
    "coverage_basis": "读取脱敏覆盖条件、导出门槛和处置依据；无参数。",
}


class ReviewError(ValueError):
    """用户可读的复核失败；页面保留原记录并给重试/手工处理入口。"""


class Citation(BaseModel):
    source: str = Field(default="", max_length=120)
    label: str = Field(default="", max_length=160)
    value: str = Field(default="", max_length=240)


class Judgment(BaseModel):
    severity: Literal["none", "low", "medium", "high"]
    categories: list[str] = Field(default_factory=list, max_length=8)
    rationale: str = Field(min_length=1, max_length=2000)
    citations: list[Citation] = Field(default_factory=list, max_length=12)
    uncertainties: list[str] = Field(default_factory=list, max_length=8)


class Explanation(BaseModel):
    summary: str = Field(min_length=1, max_length=2000)
    points: list[str] = Field(default_factory=list, max_length=8)
    citations: list[Citation] = Field(default_factory=list, max_length=12)
    uncertainty: str = Field(default="", max_length=600)


class Memo(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    body: str = Field(min_length=1, max_length=MAX_TEXT)
    citations: list[Citation] = Field(default_factory=list, max_length=12)


class PlanDecision(BaseModel):
    action: str = Field(min_length=1, max_length=40)
    args: dict[str, Any] = Field(default_factory=dict)
    reason: str = Field(default="", max_length=600)


def _text(value: Any, limit: int = 240) -> str:
    return str(value if value is not None else "")[:limit]


def _normalize_boxes(record: dict[str, Any]) -> list[dict[str, Any]]:
    fields = record.get("fields") or {}
    try:
        return parse_boxes(str(fields.get("boxes", "")))
    except DomainError:
        return []


def _counts(record: dict[str, Any], boxes: list[dict[str, Any]]) -> dict[str, Any]:
    result = record.get("result") or {}
    preview = result.get("preview") or {}
    pages = preview.get("pages") or []
    source_info = result.get("source_info") or {}
    output_info = (result.get("output_preview") or {}).get("info") or {}
    pending = result.get("pending") or []
    text_pages = sum(1 for page in pages if int(page.get("chars") or 0) > 0)
    return {
        "page_count": len(pages),
        "box_count": len(boxes),
        "confirmed": sum(1 for box in boxes if box["ok"]),
        "pending_count": len(pending),
        "source_attachments": len(source_info.get("attachments") or []),
        "source_metadata": len(source_info.get("metadata") or {}),
        "text_pages": text_pages,
        "output_pages": len((result.get("output_preview") or {}).get("pages") or []),
        "output_attachments": len(output_info.get("attachments") or []),
        "output_metadata": len(output_info.get("metadata") or {}),
        "problems": len(pending),
    }


def build_context(record: dict[str, Any]) -> dict[str, Any]:
    """只发送复核所需的业务字段；源 PDF 字节、成品 PDF、Key 和设置不进模型。"""
    result = record.get("result") or {}
    fields = record.get("fields") or {}
    boxes = _normalize_boxes(record)
    counts = _counts(record, boxes)
    preview = result.get("preview") or {}
    source_info = result.get("source_info") or {}
    pending = [str(item) for item in (result.get("pending") or [])]
    page_status = preview.get("page_status") or {}
    return {
        "record_id": _text(record.get("id"), 40),
        "source_name": _text(fields.get("pdf_name") or result.get("source_name"), 240),
        "status": _text(result.get("status"), 20),
        "summary": _text(result.get("summary"), 400),
        "pending": pending,
        "boxes": [
            {
                "page": int(b["page"]),
                "label": _text(b["label"], 60),
                "x": int(b["x"]),
                "y": int(b["y"]),
                "w": int(b["w"]),
                "h": int(b["h"]),
                "ok": bool(b["ok"]),
            }
            for b in boxes
        ],
        "page_status": {str(k): v for k, v in page_status.items()},
        "source_attachments": [_text(a.get("name"), 120) for a in source_info.get("attachments") or []],
        "source_metadata_keys": list((source_info.get("metadata") or {}).keys()),
        "counts": counts,
        "allowed_tools": ALLOWED_TOOLS,
        "limits": LIMITS,
    }


def _tool_record_context(context: dict[str, Any]) -> dict[str, Any]:
    counts = context["counts"]
    return {
        "source_name": context["source_name"],
        "status": context["status"],
        "counts": counts,
        "quick_summary": context["summary"],
    }


def _tool_pending_items(context: dict[str, Any]) -> dict[str, Any]:
    return {
        "items": context["pending"],
        "count": len(context["pending"]),
        "page_status": context["page_status"],
        "summary": f"{len(context['pending'])} 项待处理" if context["pending"] else "没有待处理项，各页框位均已确认",
    }


def _tool_box_context(context: dict[str, Any], args: dict[str, Any]) -> dict[str, Any]:
    if set(args) - {"page", "label"}:
        raise ReviewError("box_context 只接受 page 与 label 参数")
    try:
        page = int(args.get("page") or 0)
    except (TypeError, ValueError):
        raise ReviewError("box_context 的 page 必须是本次框位所在页") from None
    label = _text(args.get("label"), 60).strip()
    if not label:
        raise ReviewError("box_context 需要本次框位中的 label")
    box = next(
        (item for item in context["boxes"] if item["page"] == page and item["label"] == label),
        None,
    )
    if box is None:
        raise ReviewError("这条遮挡框不在本次记录中，不能读取任意页或标签")
    state = "已确认" if box["ok"] else "未确认"
    return {
        "page": box["page"],
        "label": box["label"],
        "x": box["x"],
        "y": box["y"],
        "w": box["w"],
        "h": box["h"],
        "state": state,
        "meaning": f"第 {box['page']} 页「{box['label']}」遮挡框，{state}。",
        "summary": f"第 {box['page']} 页 · {box['label']}（{state}）",
    }


def _tool_coverage_basis(context: dict[str, Any]) -> dict[str, Any]:
    counts = context["counts"]
    return {
        "conditions": [
            "每一页都要有已确认遮挡框；缺框页或未确认框不能导出。",
            "成品文本层必须为空，被遮文字不可搜索、复制或提取。",
            "成品附件必须为 0；未允许的元数据字段必须剥离。",
        ],
        "safe_to_deliver": counts["problems"] == 0 and counts["output_attachments"] == 0,
        "actions": [
            "缺框页先补画遮挡并确认；未确认框在页面编辑器里复核坐标后再确认。",
            "无文字层的扫描件要人工确认是否需要整页处理。",
            "导出后复核文本层、附件和元数据；任一不满足即拒绝交付。",
        ],
        "limits": LIMITS,
        "summary": (
            f"还有 {counts['pending_count']} 项待处理；未逐页确认前，不建议把脱敏副本对外发出。"
            if counts["problems"]
            else "各页框位均已确认；仍建议抽查成品页图后再对外发出。"
        ),
        "note": "页面、框位、文本层、附件和元数据检查由领域层计算；模型只解释和起草建议。",
    }


def execute_tool(name: str, args: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    if name not in ALLOWED_TOOLS:
        raise ReviewError(f"未登记的工具：{name}")
    if not isinstance(args, dict):
        raise ReviewError("工具参数必须是对象")
    if name != "box_context" and args:
        raise ReviewError(f"{name} 不接受参数")
    if name == "record_context":
        return _tool_record_context(context)
    if name == "pending_items":
        return _tool_pending_items(context)
    if name == "box_context":
        return _tool_box_context(context, args)
    if name == "coverage_basis":
        return _tool_coverage_basis(context)
    raise ReviewError(f"未登记的工具：{name}")


def _resolve_source(
    context: dict[str, Any],
    history: list[dict[str, Any]],
    source: str,
) -> tuple[str, str] | None:
    source = source.strip()
    if source == "summary":
        return "记录摘要", context["source_name"]
    if source.startswith("metric:"):
        label = source.split(":", 1)[1]
        metric_map = {
            "页数": "page_count",
            "遮挡框": "box_count",
            "已确认": "confirmed",
            "待处理": "pending_count",
            "源附件": "source_attachments",
            "源元数据": "source_metadata",
            "文字层": "text_pages",
            "输出附件": "output_attachments",
            "输出元数据": "output_metadata",
        }
        key = metric_map.get(label)
        if key is None:
            return None
        return f"指标 · {label}", str(context["counts"][key])
    if source.startswith("pending:"):
        try:
            index = int(source.split(":", 1)[1])
        except ValueError:
            return None
        if index < 0 or index >= len(context["pending"]):
            return None
        return f"待处理项 {index + 1}", context["pending"][index]
    if source.startswith("box:"):
        rest = source.split(":", 1)[1]
        if ":" not in rest:
            return None
        page_text, label = rest.split(":", 1)
        try:
            page = int(page_text)
        except ValueError:
            return None
        box = next((item for item in context["boxes"] if item["page"] == page and item["label"] == label), None)
        if box is None:
            return None
        state = "已确认" if box["ok"] else "未确认"
        return f"框 · 第{page}页 {label}", f"x={box['x']} y={box['y']} w={box['w']} h={box['h']}（{state}）"
    if source.startswith("tool:"):
        try:
            step_no = int(source.split(":", 1)[1])
        except ValueError:
            return None
        step = next((item for item in history if int(item.get("step", 0)) == step_no), None)
        if step is None or step.get("error"):
            return None
        return f"工具 {step['tool']} 第 {step_no} 步", str(step.get("summary") or "")[:200]
    return None


def _normalize_citations(
    context: dict[str, Any],
    history: list[dict[str, Any]],
    raw: list[Citation],
) -> tuple[list[dict[str, str]], list[str]]:
    citations: list[dict[str, str]] = []
    dropped: list[str] = []
    seen: set[str] = set()
    for citation in raw:
        source = citation.source.strip()
        if not source or source in seen:
            continue
        resolved = _resolve_source(context, history, source)
        if resolved is None:
            dropped.append(source)
            continue
        label, value = resolved
        citations.append({"source": source, "label": label, "value": value})
        seen.add(source)
    return citations, dropped


SEVERITY_RANK = {"none": 0, "low": 1, "medium": 2, "high": 3}


def _parse_judgment(
    payload: dict[str, Any],
    context: dict[str, Any],
    history: list[dict[str, Any]],
) -> dict[str, Any]:
    try:
        judgment = Judgment.model_validate(payload)
    except ValidationError as exc:
        raise ReviewError(f"模型判断字段不符合约定：{exc.errors()[0].get('msg', '校验失败')}") from None
    citations, dropped = _normalize_citations(context, history, judgment.citations)
    counts = context["counts"]
    floor = "high" if counts["problems"] else "none"
    severity: str = judgment.severity
    if SEVERITY_RANK[severity] < SEVERITY_RANK[floor]:
        severity = floor
    uncertainties = [str(item)[:400] for item in judgment.uncertainties] + [f"来源未定位：{item}" for item in dropped]
    if counts["problems"]:
        note = f"本次仍有 {counts['pending_count']} 项待处理，未逐页确认"
        if not any("待处理" in item for item in uncertainties):
            uncertainties.append(note)
    if not any("图像像素" in item or "人工逐页" in item for item in uncertainties):
        uncertainties.append(LIMITS)
    return {
        "severity": severity,
        "categories": [str(item)[:60] for item in judgment.categories],
        "rationale": judgment.rationale,
        "citations": citations,
        "uncertainties": uncertainties,
    }


def _parse_explanation(
    payload: dict[str, Any],
    context: dict[str, Any],
    history: list[dict[str, Any]],
) -> dict[str, Any]:
    try:
        explanation = Explanation.model_validate(payload)
    except ValidationError as exc:
        raise ReviewError(f"模型解释字段不符合约定：{exc.errors()[0].get('msg', '校验失败')}") from None
    citations, dropped = _normalize_citations(context, history, explanation.citations)
    counts = context["counts"]
    fact = (
        f"领域层结果：共 {counts['page_count']} 页、{counts['box_count']} 个框、"
        f"{counts['confirmed']} 个已确认，{counts['pending_count']} 项待处理。"
    )
    points = [fact] + [str(item)[:500] for item in explanation.points]
    uncertainty = explanation.uncertainty
    if dropped:
        uncertainty = (uncertainty + "；" if uncertainty else "") + f"来源未定位：{', '.join(dropped)}"
    if not uncertainty:
        uncertainty = LIMITS
    return {
        "summary": explanation.summary,
        "points": points,
        "citations": citations,
        "uncertainty": uncertainty,
    }


def _parse_memo(
    payload: dict[str, Any],
    context: dict[str, Any],
    history: list[dict[str, Any]],
) -> dict[str, Any]:
    try:
        memo = Memo.model_validate(payload)
    except ValidationError as exc:
        raise ReviewError(f"模型生成字段不符合约定：{exc.errors()[0].get('msg', '校验失败')}") from None
    citations, dropped = _normalize_citations(context, history, memo.citations)
    body = memo.body.strip()
    if not body:
        raise ReviewError("模型没有生成可保存的处置说明")
    counts = context["counts"]
    pending_notice = ""
    if counts["problems"]:
        pending_notice = (
            f"待核实：本次仍有 {counts['pending_count']} 项待处理；未逐页确认并复核成品前，不要把脱敏副本对外发出。"
        )
        if pending_notice not in body:
            body = (body[: MAX_TEXT - len(pending_notice) - 2].rstrip() + "\n\n" + pending_notice).strip()
    boundary = f"核验边界：{LIMITS}"
    if boundary not in body:
        body = (body[: MAX_TEXT - len(boundary) - 2].rstrip() + "\n\n" + boundary).strip()
    return {
        "title": memo.title,
        "body": body,
        "citations": citations,
        "dropped_sources": dropped,
        "pending_notice": pending_notice,
        "saved_at": "",
        "edited_at": "",
    }


def run_review(
    record: dict[str, Any], client: ModelClient, model_label: str = "", tool_executor: Callable[..., Any] | None = None
) -> dict[str, Any]:
    tool_call = tool_executor or execute_tool

    context = build_context(record)
    first = tool_call("record_context", {}, context)
    history: list[dict[str, Any]] = [
        {
            "step": 1,
            "tool": "record_context",
            "args": {},
            "summary": first["quick_summary"],
            "result": first,
        }
    ]
    stop_reason = "step_limit"
    for step_no in range(2, MAX_STEPS + 1):
        try:
            raw = client.plan_trace(context, history)
            decision = PlanDecision.model_validate(raw)
        except ModelError:
            raise
        except ValidationError:
            stop_reason = "invalid_action"
            break
        if decision.action == "finish":
            stop_reason = "finished"
            history.append(
                {
                    "step": step_no,
                    "tool": "finish",
                    "args": {},
                    "summary": decision.reason or "模型判断资料已足够，结束规划",
                    "result": {},
                }
            )
            break
        key = (decision.action, json.dumps(decision.args, ensure_ascii=False, sort_keys=True))
        if any(
            item["tool"] == decision.action
            and json.dumps(item.get("args", {}), ensure_ascii=False, sort_keys=True) == key[1]
            for item in history
        ):
            stop_reason = "duplicate_action"
            history.append(
                {
                    "step": step_no,
                    "tool": decision.action,
                    "args": decision.args,
                    "error": "重复调用同一工具和参数，已停止",
                    "summary": "重复动作，已停止",
                }
            )
            break
        try:
            tool_result = tool_call(decision.action, decision.args, context)
        except ReviewError as exc:
            stop_reason = "tool_error"
            history.append(
                {
                    "step": step_no,
                    "tool": decision.action,
                    "args": decision.args,
                    "error": str(exc),
                    "summary": f"工具失败：{exc}",
                }
            )
            continue
        history.append(
            {
                "step": step_no,
                "tool": decision.action,
                "args": decision.args,
                "summary": str(tool_result.get("summary") or "工具返回结果"),
                "result": tool_result,
            }
        )
        stop_reason = "max_steps"
    if stop_reason == "step_limit":
        stop_reason = "max_steps"

    judgment = _parse_judgment(client.judge_trace(context, history), context, history)
    explanation = _parse_explanation(client.explain_trace(context, history, judgment), context, history)
    memo = _parse_memo(client.generate_memo(context, history, judgment, explanation), context, history)
    severity_label = {
        "none": "无风险",
        "low": "低风险",
        "medium": "中风险",
        "high": "高风险",
    }.get(judgment["severity"], judgment["severity"])
    counts = context["counts"]
    return {
        "mode": "mask-review",
        "source_record_id": context["record_id"],
        "source": {"name": context["source_name"]},
        "title": f"脱敏复核 · {context['source_name']}",
        "status": "issues" if counts["problems"] else "clean",
        "status_label": "有待处理项" if counts["problems"] else "各页已确认",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "model_label": model_label,
        "sent_scope": {
            "fields": "记录 ID、来源文件名、页数、框位、待处理项、页面状态、源附件与元数据概况和工具返回",
            "excluded": "源 PDF 字节、成品 PDF、上传文件、模型 Key、设置和原始表单",
        },
        "judgment": judgment,
        "explanation": explanation,
        "memo": memo,
        "tool_trace": history,
        "stop_reason": stop_reason,
        "severity_label": severity_label,
        "counts": counts,
        "summary": f"{severity_label} · {judgment['rationale'][:80]}",
    }


def review_markdown(review: dict[str, Any]) -> str:
    result = review.get("result") or review
    memo = result.get("memo") or {}
    judgment = result.get("judgment") or {}
    explanation = result.get("explanation") or {}
    lines = [
        f"# {memo.get('title', '脱敏复核处置说明')}",
        "",
        f"- 源记录：{result.get('source_record_id', '')}",
        f"- 来源文件：{(result.get('source') or {}).get('name', '')}",
        f"- 判断：{result.get('severity_label', '')}",
        f"- 复核状态：{result.get('status_label', '')}",
        "",
        "## 判断",
        "",
        str(judgment.get("rationale", "")),
        "",
    ]
    for item in judgment.get("uncertainties", []):
        lines.append(f"- 待核实：{item}")
    lines += ["", "### 判断引用", ""]
    for item in judgment.get("citations", []):
        lines.append(f"- `{item['source']}` · {item['label']}：{item['value']}")
    lines += ["", "## 解释", "", str(explanation.get("summary", "")), ""]
    for item in explanation.get("points", []):
        lines.append(f"- {item}")
    if explanation.get("uncertainty"):
        lines += ["", f"待核实：{explanation['uncertainty']}"]
    lines += ["", "## 工具轨迹", "", "| 步 | 工具 | 返回摘要 | 错误 |", "| --- | --- | --- | --- |"]
    for step in result.get("tool_trace", []):
        lines.append(
            f"| {step.get('step', '')} | `{step.get('tool', '')}` | "
            f"{str(step.get('summary', '')).replace('|', '/')} | {str(step.get('error', '') or '').replace('|', '/')} |"
        )
    lines += ["", "## 脱敏复核处置说明", "", str(memo.get("body", "")), ""]
    if memo.get("edited_at"):
        lines.append(f"最后编辑：{memo['edited_at']}")
    return "\n".join(lines).rstrip() + "\n"


__all__ = [
    "ALLOWED_TOOLS",
    "Citation",
    "Explanation",
    "Judgment",
    "Memo",
    "PlanDecision",
    "ReviewError",
    "build_context",
    "execute_tool",
    "review_markdown",
    "run_review",
]
