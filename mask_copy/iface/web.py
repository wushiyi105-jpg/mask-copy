"""FastAPI + Jinja 页面装配。"""
from __future__ import annotations

import csv
import io
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from mask_copy.adapters import pdf
from mask_copy.adapters.db import init_db, store
from mask_copy.adapters.model_api import OpenAICompatibleClient
from mask_copy.app import review_task, service
from mask_copy.app.assistant import generate_draft
from mask_copy.app.review import MAX_TEXT, ReviewError, review_markdown
from mask_copy.app.service import execute
from mask_copy.domain.reconcile import DomainError
from mask_copy.iface.config import PRODUCT
from mask_copy.iface.settings_store import SettingsError, SettingsStore
from mask_copy.ports.model_client import ModelClient, ModelError
from mask_copy.ports.store import RevisionConflict

ROOT = Path(__file__).resolve().parents[2]
SETTINGS_PATH = ROOT / "data" / "settings.json"
SLUG = PRODUCT.get("slug") or PRODUCT.get("repo") or "mask-copy"
KIND = PRODUCT.get("kind") or SLUG
UPLOAD_DIR = ROOT / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings_store = SettingsStore(SETTINGS_PATH)
TEMPLATES = Jinja2Templates(directory=str(ROOT / "templates"))
TEMPLATES.env.globals["config_fingerprint"] = (
    lambda: review_task.config_fingerprint(settings_store.ai_config() or {})
)
TEMPLATES.env.globals["current_destination"] = lambda: review_task.destination_label(settings_store.ai_config() or {})
TEMPLATES.env.globals["current_model"] = lambda: (settings_store.ai_config() or {}).get("model", "")
TEMPLATES.env.globals["p"] = PRODUCT
try:
    _dist_version = __import__("importlib.metadata", fromlist=["version"]).version
    PRODUCT["version"] = _dist_version(PRODUCT.get("slug") or PRODUCT["name"].lower())
except Exception:
    pass
MAX_UPLOAD = 20 * 1024 * 1024
MAX_PAGES = 30

app = FastAPI(title=PRODUCT["name"])
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
init_db()


def load_settings() -> dict[str, Any]:
    return settings_store.read()


def save_settings(display_name: str, unit: str) -> None:
    settings_store.save_profile(display_name, unit)


def build_model_client(config: dict[str, str]) -> ModelClient:
    return OpenAICompatibleClient(
        config["base_url"],
        config["model"],
        config["api_key"],
        ROOT / "prompts" / f"{SLUG}_extract.md",
    )


def _review_view(
    request: Request, record: dict[str, Any] | None, review: dict[str, Any] | None,
    error: str = "", saved: bool = False, status_code: int = 200,
) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(request, "review.html", {
        "rec": record, "review": review, "ai": settings_store.ai_view(),
        "error": error, "saved": saved,
    }, status_code=status_code)


def _save_draft(text: str) -> dict[str, Any]:
    config = settings_store.ai_config()
    if config is None:
        raise SettingsError("尚未保存完整的 Base URL、模型名和 Key")
    draft = generate_draft(text, build_model_client(config), PRODUCT["fields"], config["model"])
    draft_id = uuid4().hex[:12]
    store.save("assistant-draft", "draft", draft["fields"], draft, draft_id)
    draft["draft_id"] = draft_id
    return draft


def values(request: Request) -> dict[str, str]:
    return {name: request.query_params.get(name, "") for name in request.query_params}


@app.get("/", response_class=HTMLResponse)
def landing(request: Request):
    sample = execute(PRODUCT["sample"])["result"]
    return TEMPLATES.TemplateResponse(request, "landing.html", {"sample": sample})


@app.get("/app", response_class=HTMLResponse)
def workbench(request: Request):
    draft = None
    vals = {"boxes": ""}
    draft_id = request.query_params.get("draft")
    if draft_id:
        rec = store.get(draft_id)
        if rec and rec["kind"] == "assistant-draft":
            draft = rec
            vals = rec["fields"]
    return TEMPLATES.TemplateResponse(request, "index.html", {
        "values": vals, "records": store.list("mask-copy", 6), "draft": draft, "error": None,
    })


async def _receive_pdf(upload: UploadFile | None) -> tuple[Path, str]:
    if upload is None or not getattr(upload, "filename", ""):
        raise DomainError("请先选择一份有文字层的 PDF")
    name = Path(upload.filename or "upload.pdf").name
    if not name.lower().endswith(".pdf"):
        raise DomainError("只接受 .pdf 文件")
    content = await upload.read()
    if len(content) > MAX_UPLOAD:
        raise DomainError(f"PDF 超过 {MAX_UPLOAD // (1024 * 1024)} MB 限制")
    if content[:4] != b"%PDF":
        raise DomainError("文件头不是 PDF，无法读取页面")
    target = UPLOAD_DIR / f"{uuid4().hex[:12]}.pdf"
    target.write_bytes(content)
    try:
        pages = pdf.inspect(target)
    except Exception as exc:
        target.unlink(missing_ok=True)
        raise DomainError(f"PDF 无法读取：{exc}") from exc
    if len(pages) > MAX_PAGES:
        target.unlink(missing_ok=True)
        raise DomainError(f"PDF 有 {len(pages)} 页，超过 {MAX_PAGES} 页限制")
    return target, name


def _preview_pages(rec: dict[str, Any]) -> list[dict[str, Any]]:
    preview = rec["result"].get("preview", {})
    all_boxes = preview.get("boxes", {})
    page_status = preview.get("page_status", {})
    pages = []
    for page in preview.get("pages", []):
        boxes = all_boxes.get(str(page["number"]), all_boxes.get(page["number"], []))
        status = page_status.get(str(page["number"]), {})
        pages.append({**page, "boxes": boxes, "status": status})
    return pages


def _get_record(record_id: str) -> dict[str, Any] | None:
    raw = store.get(record_id)
    if raw is None:
        return None
    rec = service.normalize_record(raw)
    if rec["fields"] != raw["fields"] or rec["result"] != raw["result"]:
        store.update(record_id, status=rec["status"], fields=rec["fields"], result=rec["result"])
    return rec


@app.post("/app/preview")
async def preview_pdf(request: Request, boxes: str = Form(""), pdf_file: UploadFile | None = File(None, alias="pdf")):
    try:
        source, name = await _receive_pdf(pdf_file)
        data = service.preview({"boxes": boxes}, source, name)
        store.save("mask-copy", data["status"], data["fields"], data["result"], data["id"])
    except DomainError as exc:
        return TEMPLATES.TemplateResponse(request, "index.html", {
            "values": {"boxes": boxes}, "records": store.list("mask-copy", 6), "draft": None, "error": str(exc),
        }, status_code=400)
    return RedirectResponse(f"/app/records/{data['id']}", status_code=303)


@app.post("/app/records/{record_id}/boxes")
def save_boxes(request: Request, record_id: str, boxes: str = Form("")):
    rec = _get_record(record_id)
    if rec is None or rec["kind"] != "mask-copy":
        return PlainTextResponse("记录不存在", status_code=404)
    try:
        data = service.update_boxes(rec, boxes)
    except DomainError as exc:
        return TEMPLATES.TemplateResponse(request, "mask_record.html", {
            "rec": rec, "pages": _preview_pages(rec), "output_pages": [], "error": str(exc),
        }, status_code=400)
    store.update(record_id, status=data["status"], fields=data["fields"], result=data["result"])
    return RedirectResponse(f"/app/records/{record_id}", status_code=303)


@app.post("/app/run")
async def run_product(request: Request, boxes: str = Form(""), pdf_file: UploadFile | None = File(None, alias="pdf")):
    """兼容旧入口；真实流程与 /app/preview 相同。"""
    return await preview_pdf(request, boxes, pdf_file)


@app.post("/app/records/{record_id}/redact")
def redact_record(request: Request, record_id: str):
    rec = _get_record(record_id)
    if rec is None or rec["kind"] != "mask-copy":
        return PlainTextResponse("记录不存在", status_code=404)
    try:
        data = service.redact(rec)
        store.save("mask-copy", "ok", data["fields"], data["result"], data["id"])
    except DomainError as exc:
        return TEMPLATES.TemplateResponse(request, "mask_record.html", {
            "rec": rec, "pages": _preview_pages(rec), "output_pages": [], "error": str(exc),
        }, status_code=400)
    return RedirectResponse(f"/app/records/{data['id']}", status_code=303)


@app.get("/app/records", response_class=HTMLResponse)
def record_list(request: Request):
    return TEMPLATES.TemplateResponse(request, "list.html", {"records": store.list("mask-copy", 40)})


@app.get("/app/records/{record_id}.md", response_class=PlainTextResponse)
def export_md(record_id: str):
    rec = store.get(record_id)
    if rec is None:
        return PlainTextResponse("记录不存在", status_code=404)
    return PlainTextResponse(_markdown(rec), media_type="text/markdown; charset=utf-8",
                             headers={"Content-Disposition": f'attachment; filename="{record_id}.md"'})


@app.get("/app/records/{record_id}.csv", response_class=PlainTextResponse)
def export_csv(record_id: str):
    rec = store.get(record_id)
    if rec is None:
        return PlainTextResponse("记录不存在", status_code=404)
    content = rec["result"].get("artifact", {}).get("content", "")
    if not content:
        rows = [{"label": m["label"], "value": m["value"]} for m in rec["result"].get("metrics", [])]
        out = io.StringIO()
        w = csv.DictWriter(out, fieldnames=["label", "value"])
        w.writeheader()
        w.writerows(rows)
        content = out.getvalue()
    return PlainTextResponse(content, media_type="text/csv; charset=utf-8",
                             headers={"Content-Disposition": f'attachment; filename="{record_id}.csv"'})


@app.get("/app/records/{record_id}/download.pdf")
def download_pdf(record_id: str):
    rec = _get_record(record_id)
    if rec is None or rec["result"].get("kind") != "mask-copy":
        return PlainTextResponse("脱敏副本不存在", status_code=404)
    path = service.resolve_path(rec["fields"].get("artifact_path", ""))
    if not path.is_file():
        return PlainTextResponse("脱敏副本文件已丢失，请重新导出", status_code=404)
    return FileResponse(path, media_type="application/pdf", filename="masked-copy.pdf")


@app.get("/files/{path:path}")
def serve_file(path: str):
    """只提供记录预览和成品页图，不把数据目录当静态文件服务。"""
    parts = path.split("/")
    if len(parts) != 3:
        return PlainTextResponse("文件不存在", status_code=404)
    root, record_dir, filename = parts
    if root not in {"previews", "artifacts"}:
        return PlainTextResponse("文件不存在", status_code=404)
    if not re.fullmatch(r"(?:legacy-)?[a-f0-9]{12}", record_dir):
        return PlainTextResponse("文件不存在", status_code=404)
    if not re.fullmatch(r"page-[1-9][0-9]*\.png", filename):
        return PlainTextResponse("文件不存在", status_code=404)
    base = (ROOT / "data" / root).resolve()
    target = (base / record_dir / filename).resolve()
    if target.parent != base / record_dir or not target.is_file():
        return PlainTextResponse("文件不存在", status_code=404)
    return FileResponse(target)


def _drive_task(state: dict[str, Any], rec: dict[str, Any], config: dict[str, str]) -> dict[str, Any]:
    def save(st: dict[str, Any], expected: int) -> None:
        review_task.save_task(st, expected)

    state = review_task.drive(state, rec, build_model_client(config), config, save)
    if state["status"] == "done" and not state.get("review_id"):
        _save_completed_review(state)
        return state
    expected = int(state["version"])
    state["version"] = expected + 1
    review_task.save_task(state, expected)
    return state


def _save_completed_review(state: dict[str, Any]) -> str:
    if state.get("review_id"):
        return str(state["review_id"])
    review = dict(state.get("result") or {})
    review_id = f"review-{state['task_id']}"
    store.save(
        "mask-review", "draft",
        {"source_record_id": state["run_id"], "revision": 1},
        review, review_id,
    )
    expected = int(state["version"])
    state["version"] = expected + 1
    state["review_id"] = review_id
    review_task.save_task(state, expected)
    return review_id


@app.get("/app/records/{record_id}/review", response_class=HTMLResponse)
def review_page(request: Request, record_id: str):
    rec = _get_record(record_id)
    if rec is None:
        return PlainTextResponse("记录不存在", status_code=404)
    return _review_view(request, rec, None)


@app.post("/app/records/{record_id}/review")
def review_record(request: Request, record_id: str, confirm_send: str = Form(""), config_fingerprint: str = Form("")):
    rec = _get_record(record_id)
    if rec is None:
        return PlainTextResponse("记录不存在", status_code=404)
    if confirm_send != "1":
        return _review_view(request, rec, None, error="请先勾选确认发送范围，再让模型复核。", status_code=400)
    config = settings_store.ai_config()
    if config is None or config_fingerprint != review_task.config_fingerprint(config):
        return PlainTextResponse("确认页已过期；请重新打开确认页后再发送。", status_code=409)
    if config is None:
        return _review_view(
            request, rec, None,
            error="尚未保存完整的 Base URL、模型名和 Key；请先到模型设置，或继续手工核对。",
        )
    try:
        token = str(rec.get("created_at") or record_id)
        state = review_task.new_task(rec, config, f"review:{record_id}:{token}", token)
        state, _created = review_task.create_task(state)
        if state["status"] != "done":
            state = _drive_task(state, rec, config)
        if state["status"] != "done":
            return RedirectResponse(f"/app/review-tasks/{state['task_id']}", status_code=303)
        return RedirectResponse(f"/app/reviews/{_save_completed_review(state)}", status_code=303)
    except (ModelError, ReviewError, SettingsError) as exc:
        message = exc.message if isinstance(exc, ModelError) else str(exc)
        return _review_view(request, rec, None, error=message, status_code=400)


@app.get("/app/review-tasks/{task_id}", response_class=HTMLResponse)
def review_task_page(request: Request, task_id: str):
    state = review_task.get_task(task_id)
    if state is None:
        return PlainTextResponse("复核任务不存在", status_code=404)
    return TEMPLATES.TemplateResponse(request, "review_task.html", {"task": state})


@app.post("/app/review-tasks/{task_id}/advance")
def review_task_advance(task_id: str):
    state = review_task.get_task(task_id)
    if state is None:
        return RedirectResponse("/app/records", status_code=303)
    rec = _get_record(str(state["run_id"]))
    config = settings_store.ai_config()
    if rec is None or config is None:
        return RedirectResponse(f"/app/review-tasks/{task_id}", status_code=303)
    if state["status"] == "done":
        return RedirectResponse(f"/app/reviews/{_save_completed_review(state)}", status_code=303)
    if state["status"] in ("paused", "failed"):
        try:
            review_task.resume_task(state)
        except review_task.TaskConflict:
            pass
        state = review_task.get_task(task_id) or state
    try:
        state = _drive_task(state, rec, config)
    except review_task.TaskConflict:
        state = review_task.get_task(task_id) or state
    if state["status"] == "done":
        return RedirectResponse(f"/app/reviews/{_save_completed_review(state)}", status_code=303)
    return RedirectResponse(f"/app/review-tasks/{task_id}", status_code=303)


@app.post("/app/review-tasks/{task_id}/cancel")
def review_task_cancel(task_id: str):
    state = review_task.get_task(task_id)
    if state is not None and state["status"] in ("running", "paused", "failed"):
        try:
            review_task.cancel_task(state, int(state["version"]))
        except review_task.TaskConflict:
            pass
    return RedirectResponse(f"/app/review-tasks/{task_id}", status_code=303)


@app.post("/app/review-tasks/{task_id}/reconfirm")
def review_task_reconfirm(task_id: str, config_fingerprint: str = Form("")):
    state = review_task.get_task(task_id)
    if state is None:
        return RedirectResponse("/app/records", status_code=303)
    config = settings_store.ai_config()
    if config is None:
        return RedirectResponse(f"/app/review-tasks/{task_id}", status_code=303)
    if state["status"] != "config_changed":
        return RedirectResponse(f"/app/review-tasks/{task_id}", status_code=303)
    if config_fingerprint != review_task.config_fingerprint(config):
        return PlainTextResponse("确认页已过期；请重新打开任务页后再确认。", status_code=409)
    expected = int(state["version"])
    state["version"] = expected + 1
    state["status"] = "running"
    state["config_fingerprint"] = review_task.config_fingerprint(config)
    state["destination"] = review_task.destination_label(config)
    state["model_label"] = config["model"]
    state["deadline_at"] = (datetime.now(timezone.utc) + review_task.TASK_TTL).isoformat()
    state["last_error"] = ""
    review_task.save_task(state, expected)
    return RedirectResponse(f"/app/review-tasks/{task_id}", status_code=303)


@app.post("/app/review-tasks/{task_id}/resume")
def review_task_resume(task_id: str):
    state = review_task.get_task(task_id)
    if state is not None:
        try:
            review_task.resume_task(state)
        except review_task.TaskConflict:
            pass
    return review_task_advance(task_id)


@app.get("/app/reviews/{review_id}.md", response_class=PlainTextResponse)
def review_export_md(review_id: str):
    review = store.get(review_id)
    if review is None or review["kind"] != "mask-review":
        return PlainTextResponse("AI 复核记录不存在", status_code=404)
    return PlainTextResponse(
        review_markdown(review),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{review_id}.md"'},
    )


@app.get("/app/reviews/{review_id}", response_class=HTMLResponse)
def review_detail(request: Request, review_id: str, saved: int = 0):
    review = store.get(review_id)
    if review is None or review["kind"] != "mask-review":
        return PlainTextResponse("找不到这份 AI 复核。", status_code=404)
    rec = _get_record(str(review["result"].get("source_record_id", "")))
    if rec is None:
        return PlainTextResponse("原记录不存在。", status_code=404)
    return _review_view(request, rec, review, saved=bool(saved))


@app.post("/app/reviews/{review_id}/memo")
def review_save_memo(
    request: Request, review_id: str, memo_body: str = Form(""), expected_revision: int = Form(...),
):
    review = store.get(review_id)
    if review is None or review["kind"] != "mask-review":
        return PlainTextResponse("找不到这份 AI 复核。", status_code=404)
    body = memo_body.strip()
    if not body:
        return _review_view(request, None, review, error="处置说明不能为空。", status_code=400)
    result = review["result"]
    result["memo"]["body"] = body[:MAX_TEXT]
    result["memo"]["edited_at"] = datetime.now(timezone.utc).isoformat()
    result["revision"] = int(result.get("revision", 1)) + 1
    try:
        store.update_review(review_id, expected_revision, review["fields"], result)
    except RevisionConflict as exc:
        current = store.get(review_id)
        if current is None:
            return PlainTextResponse("找不到这份 AI 复核。", status_code=404)
        rec = _get_record(str(current["result"].get("source_record_id", "")))
        current["result"]["memo"]["body"] = body[:MAX_TEXT]
        return _review_view(
            request, rec, current,
            error=f"{exc}；你刚才的编辑已保留，可直接再次保存。",
            status_code=409,
        )
    return RedirectResponse(f"/app/reviews/{review_id}?saved=1", status_code=303)


@app.get("/app/records/{record_id}", response_class=HTMLResponse)
def record_detail(request: Request, record_id: str):
    rec = _get_record(record_id)
    if rec is None:
        return PlainTextResponse("记录不存在", status_code=404)
    template = "mask_record.html" if rec["result"].get("kind") in {"mask-preview", "mask-copy"} else "record.html"
    pages = _preview_pages(rec)
    output_pages = rec["result"].get("output_preview", {}).get("pages", [])
    return TEMPLATES.TemplateResponse(request, template, {"rec": rec, "pages": pages, "output_pages": output_pages, "error": None})


def _markdown(rec: dict[str, Any]) -> str:
    lines = [f"# {rec['result']['title']}", "", rec["result"]["summary"], ""]
    for m in rec["result"].get("metrics", []):
        lines.append(f"- **{m['label']}**：{m['value']}")
    for section in rec["result"].get("sections", []):
        lines += ["", f"## {section['heading']}"]
        if section.get("type") == "table":
            lines.append("| " + " | ".join(section["columns"]) + " |")
            lines.append("| " + " | ".join("---" for _ in section["columns"]) + " |")
            for row in section["rows"]:
                lines.append("| " + " | ".join(str(v) for v in row) + " |")
        elif section.get("type") == "list":
            for item in section.get("items", []):
                lines.append(f"- {item}")
        else:
            lines.append(section.get("text", ""))
    return "\n".join(lines) + "\n"


@app.get("/app/assistant")
def assistant_page(request: Request):
    return TEMPLATES.TemplateResponse(request, "assistant.html", {"p": PRODUCT, "ai": settings_store.ai_view(), "text": "", "proposal": None, "draft_id": "", "error": ""})


@app.post("/app/assistant")
def assistant_run(request: Request, text: str = Form("")):
    ai = settings_store.ai_view()
    try:
        draft = _save_draft(text)
    except SettingsError as exc:
        return TEMPLATES.TemplateResponse(request, "assistant.html", {"p": PRODUCT, "ai": ai, "text": text, "proposal": None, "draft_id": "", "error": str(exc)})
    except ModelError as exc:
        return TEMPLATES.TemplateResponse(request, "assistant.html", {"p": PRODUCT, "ai": ai, "text": text, "proposal": None, "draft_id": "", "error": exc.message})
    return TEMPLATES.TemplateResponse(request, "assistant.html", {"p": PRODUCT, "ai": ai, "text": text, "proposal": draft, "draft_id": draft["draft_id"], "error": ""})


@app.get("/app/me", response_class=HTMLResponse)
def me(request: Request):
    return TEMPLATES.TemplateResponse(request, "me.html", {"settings": load_settings()})


@app.get("/app/settings")
def settings_page(request: Request):
    return TEMPLATES.TemplateResponse(request, "settings.html", {"p": PRODUCT, "settings": load_settings(), "ai": settings_store.ai_view()})


@app.post("/app/settings")
def save_profile(display_name: str = Form("本机用户"), unit: str = Form("件")):
    save_settings(display_name, unit)
    return RedirectResponse("/app/settings", status_code=303)


@app.get("/app/settings/ai")
def ai_settings_page(request: Request, saved: int = 0):
    return TEMPLATES.TemplateResponse(request, "settings_ai.html", {"p": PRODUCT, "ai": settings_store.ai_view(), "error": "", "saved": bool(saved)})


@app.post("/app/settings/ai")
def save_ai(base_url: str = Form(""), model: str = Form(""), api_key: str = Form("")):
    settings_store.save_ai(base_url, model, api_key)
    return RedirectResponse("/app/settings/ai?saved=1", status_code=303)


@app.post("/app/settings/ai/test")
def test_ai(request: Request):
    config = settings_store.ai_config()
    if config is None:
        return TEMPLATES.TemplateResponse(request, "settings_ai.html", {"p": PRODUCT, "ai": settings_store.ai_view(), "error": "先保存 Base URL、模型名和 Key，再测试", "saved": False})
    try:
        build_model_client(config).test_connection()
    except (ModelError, SettingsError) as exc:
        message = exc.message if isinstance(exc, ModelError) else str(exc)
        settings_store.mark_test(False, message)
        return TEMPLATES.TemplateResponse(request, "settings_ai.html", {"p": PRODUCT, "ai": settings_store.ai_view(), "error": message, "saved": False})
    settings_store.mark_test(True)
    return RedirectResponse("/app/settings/ai?saved=1", status_code=303)


@app.post("/app/settings/ai/delete-key")
def delete_ai_key():
    settings_store.delete_key()
    return RedirectResponse("/app/settings/ai?saved=1", status_code=303)


@app.get("/help", response_class=HTMLResponse)
def help_page(request: Request):
    return TEMPLATES.TemplateResponse(request, "help.html", {})
