"""Local OpenAI-compatible test double for Mask Copy UI evidence only.

It is NOT a language model. It exercises the real HTTP adapter, tool planning,
judgment, explanation, memo save and revision-conflict paths without a key.
"""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def _review_response(system: str, payload: dict) -> dict | None:
    if "Mask Copy 脱敏复核规划" in system:
        history = payload.get("history") or []
        context = payload.get("context") or {}
        last = history[-1] if history else {}
        if last.get("tool") == "record_context":
            problems = int(((last.get("result") or {}).get("counts") or {}).get("problems", 0))
            action = "pending_items" if problems else "finish"
        elif last.get("tool") == "pending_items":
            boxes = context.get("boxes") or []
            if boxes:
                first = boxes[0]
                return {"action": "box_context", "args": {"page": first["page"], "label": first["label"]},
                        "reason": "读取第一条登记遮挡框"}
            action = "coverage_basis"
        elif last.get("tool") == "box_context":
            action = "coverage_basis"
        else:
            action = "finish"
        return {"action": action, "args": {}, "reason": f"根据 {last.get('tool')} 的真实返回继续"}
    if "Mask Copy 脱敏影响判断" in system:
        context = payload.get("context") or {}
        counts = context.get("counts") or {}
        boxes = context.get("boxes") or []
        first = boxes[0] if boxes else None
        citations = [{"source": "metric:待处理", "label": "待处理"}]
        if first:
            citations.append({"source": f"box:{first['page']}:{first['label']}", "label": "框位"})
        return {
            "severity": "high" if counts.get("problems") else "none",
            "categories": ["缺框页", "未确认框"],
            "rationale": (
                f"共 {counts.get('page_count', 0)} 页、{counts.get('box_count', 0)} 个框，"
                f"{counts.get('confirmed', 0)} 个已确认，{counts.get('pending_count', 0)} 项待处理；"
                "未逐页确认并复核成品前，不能把脱敏副本对外发出。"
            ),
            "citations": citations,
            "uncertainties": ["框外文字与图片待人工目检", "未重新扫描图像像素"],
        }
    if "Mask Copy 脱敏结果解释" in system:
        context = payload.get("context") or {}
        counts = context.get("counts") or {}
        return {
            "summary": "部分页或框未确认，先补齐并复核成品。",
            "points": [
                f"共 {counts.get('page_count', 0)} 页、{counts.get('box_count', 0)} 个框，"
                f"{counts.get('confirmed', 0)} 个已确认，{counts.get('pending_count', 0)} 项待处理。",
                "缺框页先补画遮挡；未确认框复核坐标后再确认，导出后核对文本层、附件和元数据。",
            ],
            "citations": [{"source": "metric:页数", "label": "页数"}],
            "uncertainty": "",
        }
    if "Mask Copy 脱敏复核处置说明" in system:
        context = payload.get("context") or {}
        counts = context.get("counts") or {}
        if counts.get("problems"):
            body = (
                f"一、复核对象：{((context.get('source') or {}).get('name') or '本次脱敏记录')}。\n"
                f"二、结果：共 {counts.get('page_count', 0)} 页，存在 {counts.get('pending_count', 0)} 项待处理。\n"
                "三、阻断：缺框页补画遮挡，未确认框复核坐标后再确认。\n"
                "四、建议：导出后复核文本层、附件和元数据，任一不满足即拒绝交付。"
            )
        else:
            body = "一、复核对象：本次脱敏记录。\n二、结果：各页框位已确认，建议抽查成品页图后再发出。"
        return {
            "title": "脱敏复核处置说明（草稿）",
            "body": body,
            "citations": [{"source": "metric:待处理", "label": "待处理"}],
        }
    return None


class Handler(BaseHTTPRequestHandler):
    server_version = "MaskCopyLocalStub/0.0"
    log_path: Path | None = None

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
            messages = payload.get("messages") or []
            system = next((m.get("content", "") for m in messages if m.get("role") == "system"), "")
            user = next((m.get("content", "") for m in reversed(messages) if m.get("role") == "user"), "")
        except (json.JSONDecodeError, AttributeError):
            self.send_error(400, "bad json")
            return
        if "只回复 ok" in user:
            content = "ok"
        else:
            try:
                review = _review_response(system, json.loads(user))
            except (json.JSONDecodeError, AttributeError):
                review = None
            content = json.dumps(
                review if review is not None else {"fields": {}, "missing": [], "notes": []},
                ensure_ascii=False,
            )
        body = json.dumps({"choices": [{"message": {"content": content}}]}, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        if self.log_path:
            with self.log_path.open("a", encoding="utf-8") as out:
                out.write(json.dumps({"user": user, "returned": json.loads(content)}, ensure_ascii=False) + "\n")

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8812)
    parser.add_argument("--log", default="")
    args = parser.parse_args()
    Handler.log_path = Path(args.log) if args.log else None
    if Handler.log_path:
        Handler.log_path.parent.mkdir(parents=True, exist_ok=True)
        Handler.log_path.write_text("", encoding="utf-8")
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
