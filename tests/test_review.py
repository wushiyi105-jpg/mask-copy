from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from mask_copy.app.review import build_context, run_review
from mask_copy.iface import web
from mask_copy.iface.config import PRODUCT


def _fp() -> str:
    from mask_copy.iface import web
    return web.review_task.config_fingerprint(web.settings_store.ai_config() or {})

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_PDF = ROOT / "static" / "samples" / "mask-sample.pdf"


class FakeReviewModel:
    def plan_trace(self, context, history):
        last = history[-1]
        if last["tool"] == "record_context":
            if context["counts"]["problems"]:
                return {"action": "pending_items", "args": {}, "reason": "有待处理项，先读清单"}
            return {"action": "finish", "args": {}, "reason": "各页已确认"}
        if last["tool"] == "pending_items":
            if context["boxes"]:
                first = context["boxes"][0]
                return {
                    "action": "box_context",
                    "args": {"page": first["page"], "label": first["label"]},
                    "reason": "读取第一条框位",
                }
            return {"action": "coverage_basis", "args": {}, "reason": "读取覆盖依据"}
        if last["tool"] == "box_context":
            return {"action": "coverage_basis", "args": {}, "reason": "读取覆盖依据"}
        return {"action": "finish", "args": {}, "reason": "资料足够"}

    def judge_trace(self, context, history):
        first = context["boxes"][0] if context["boxes"] else None
        citations = [{"source": "metric:待处理", "label": "待处理"}]
        if first:
            citations.append({"source": f"box:{first['page']}:{first['label']}", "label": "框位"})
        return {
            "severity": "high",
            "categories": ["缺框页", "未确认框"],
            "rationale": "本次记录存在待处理项，不能直接对外发出脱敏副本。",
            "citations": citations,
            "uncertainties": ["框外文字与图片待人工目检"],
        }

    def explain_trace(self, context, history, judgment):
        return {
            "summary": "部分页或框未确认，先补齐并复核成品。",
            "points": ["缺框页先补画遮挡；未确认框复核坐标后再确认。"],
            "citations": [{"source": "metric:页数", "label": "页数"}],
            "uncertainty": "",
        }

    def generate_memo(self, context, history, judgment, explanation):
        if context["counts"]["problems"]:
            body = (
                "一、复核对象：本次脱敏记录。\n"
                "二、结果：存在待处理项，部分页或框未确认。\n"
                "三、阻断：缺框页补画遮挡，未确认框复核坐标后再确认。\n"
                "四、建议：导出后复核文本层、附件和元数据，再对外发出。"
            )
        else:
            body = "一、复核对象：本次脱敏记录。\n二、结果：各页框位已确认，建议抽查成品页图后再发出。"
        return {
            "title": "脱敏复核处置说明（草稿）",
            "body": body,
            "citations": [{"source": "metric:待处理", "label": "待处理"}],
        }

    def propose_fields(self, text):
        return {"fields": {}}

    def test_connection(self):
        return None


def _issues_record() -> dict:
    return {
        "id": "rec-issues",
        "kind": "mask-copy",
        "status": "partial",
        "fields": {
            "pdf_name": "sample.pdf",
            "boxes": "page,label,x,y,w,h,ok\n1,姓名,60,174,230,24,no",
        },
        "result": {
            "kind": "mask-copy",
            "status": "partial",
            "summary": "共 1 页、1 个框；0 个已确认，1 项待处理。",
            "pending": ["第 1 页「姓名」：框未确认"],
            "preview": {
                "pages": [{"number": 1, "w": 595, "h": 842, "chars": 12}],
                "page_status": {"1": {"boxes": 1, "confirmed": 0, "pending": 1, "status": "待确认"}},
            },
            "source_info": {"attachments": [], "metadata": {"Author": "x"}},
            "output_preview": {"pages": [], "info": {"attachments": [], "metadata": {}}},
        },
    }


def _clean_record() -> dict:
    return {
        "id": "rec-clean",
        "kind": "mask-copy",
        "status": "ok",
        "fields": {
            "pdf_name": "clean.pdf",
            "boxes": "page,label,x,y,w,h,ok\n1,姓名,60,174,230,24,yes",
        },
        "result": {
            "kind": "mask-copy",
            "status": "ok",
            "summary": "共 1 页、1 个框；1 个已确认，0 项待处理。",
            "pending": [],
            "preview": {
                "pages": [{"number": 1, "w": 595, "h": 842, "chars": 12}],
                "page_status": {"1": {"boxes": 1, "confirmed": 1, "pending": 0, "status": "可导出"}},
            },
            "source_info": {"attachments": [], "metadata": {}},
            "output_preview": {"pages": [{"number": 1}], "info": {"attachments": [], "metadata": {}}},
        },
    }


def test_build_context_counts_and_excludes_pdf_bytes():
    record = _issues_record()
    context = build_context(record)
    assert context["counts"]["problems"] == 1
    assert context["counts"]["box_count"] == 1
    dumped = str(context)
    assert "pdf_path" not in dumped
    assert "artifact_path" not in dumped


def test_run_review_uses_tool_results_and_injects_pending_notice():
    review = run_review(_issues_record(), FakeReviewModel(), model_label="fake")
    assert review["counts"]["problems"] == 1
    assert [step["tool"] for step in review["tool_trace"]] == [
        "record_context",
        "pending_items",
        "box_context",
        "coverage_basis",
        "finish",
    ]
    assert review["judgment"]["severity"] == "high"
    assert any(item["source"].startswith("box:") for item in review["judgment"]["citations"])
    assert "待核实" in review["memo"]["body"]
    assert "核验边界" in review["memo"]["body"]


def test_clean_record_finishes_after_context_without_pending_notice():
    review = run_review(_clean_record(), FakeReviewModel(), model_label="fake")
    assert [step["tool"] for step in review["tool_trace"]] == ["record_context", "finish"]
    assert review["counts"]["problems"] == 0
    assert "待核实：" not in review["memo"]["body"]
    assert "核验边界" in review["memo"]["body"]


def test_review_page_save_conflict_and_markdown(monkeypatch):
    web.settings_store.save_ai("https://example.com/v1", "fake-model", "sk-test-1234")
    monkeypatch.setattr(web, "build_model_client", lambda config: FakeReviewModel())
    client = TestClient(web.app)

    saved = client.post(
        "/app/preview",
        data={"boxes": PRODUCT["sample"]["boxes"]},
        files={"pdf": (SAMPLE_PDF.name, SAMPLE_PDF.read_bytes(), "application/pdf")},
        follow_redirects=False,
    )
    assert saved.status_code == 303
    record_id = saved.headers["location"].rsplit("/", 1)[-1]

    consent = client.get(f"/app/records/{record_id}/review")
    assert consent.status_code == 200
    assert "复核前确认" in consent.text

    response = client.post(
        f"/app/records/{record_id}/review",
        data={"confirm_send": "1", "config_fingerprint": _fp()},
        follow_redirects=False,
    )
    assert response.status_code == 303
    review_id = response.headers["location"].rsplit("/", 1)[-1]

    page = client.get(f"/app/reviews/{review_id}")
    assert page.status_code == 200
    assert "工具轨迹" in page.text
    assert "处置说明" in page.text

    body = "人工复核：先补齐缺框页，再确认框位后导出。"
    memo = client.post(
        f"/app/reviews/{review_id}/memo",
        data={
            "memo_body": body,
            "expected_revision": "1",
        },
        follow_redirects=False,
    )
    assert memo.status_code == 303
    page = client.get(f"/app/reviews/{review_id}?saved=1")
    assert "处置说明已保存" in page.text
    assert body in page.text

    stale = client.post(
        f"/app/reviews/{review_id}/memo",
        data={
            "memo_body": "旧页面这次编辑不能丢。",
            "expected_revision": "1",
        },
        follow_redirects=False,
    )
    assert stale.status_code == 409
    assert "旧页面这次编辑不能丢" in stale.text
    assert "可直接再次保存" in stale.text
    assert 'name="expected_revision" value="2"' in stale.text

    recovered = client.post(
        f"/app/reviews/{review_id}/memo",
        data={
            "memo_body": "旧页面这次编辑不能丢。",
            "expected_revision": "2",
        },
        follow_redirects=False,
    )
    assert recovered.status_code == 303

    exported = client.get(f"/app/reviews/{review_id}.md")
    assert exported.status_code == 200
    assert "旧页面这次编辑不能丢" in exported.text
    assert "metric:待处理" in exported.text


class FeedbackModel(FakeReviewModel):
    """同一条记录里按上一步工具的真实返回值改选动作。"""

    def plan_trace(self, context, history):
        last = history[-1]
        if last["tool"] == "record_context":
            return {"action": "pending_items", "args": {}, "reason": "先读待处理清单"}
        if last["tool"] == "pending_items":
            if last.get("error"):
                return {"action": "finish", "args": {}, "reason": "待处理清单读取失败，停止并请人工确认"}
            items = last.get("result", {}).get("items") or []
            if items:
                box = context["boxes"][0]
                return {
                    "action": "box_context",
                    "args": {"page": box["page"], "label": box["label"]},
                    "reason": "读到待处理项，核对第一条框位",
                }
            return {"action": "coverage_basis", "args": {}, "reason": "工具返回无待处理，改看覆盖依据"}
        return {"action": "finish", "args": {}, "reason": "资料足够"}


def test_same_planner_branches_on_controlled_tool_result(monkeypatch):
    import mask_copy.app.review as review_mod

    record = _issues_record()
    real = review_mod.execute_tool
    mode = {"value": "dirty"}

    def controlled(name, args, context):
        if name == "pending_items":
            if mode["value"] == "error":
                raise review_mod.ReviewError("待处理清单暂时不可读")
            if mode["value"] == "clean":
                return {"items": [], "count": 0, "page_status": {}, "summary": "没有待处理项"}
        return real(name, args, context)

    monkeypatch.setattr(review_mod, "execute_tool", controlled)
    model = FeedbackModel()

    dirty = run_review(record, model, model_label="fake-model")
    assert dirty["tool_trace"][1]["tool"] == "pending_items"
    assert dirty["tool_trace"][2]["tool"] == "box_context"
    assert dirty["tool_trace"][2]["args"] == {"page": 1, "label": "姓名"}

    mode["value"] = "clean"
    clean = run_review(record, model, model_label="fake-model")
    assert clean["tool_trace"][1]["result"]["items"] == []
    assert clean["tool_trace"][2]["tool"] == "coverage_basis"

    mode["value"] = "error"
    failed = run_review(record, model, model_label="fake-model")
    assert "不可读" in failed["tool_trace"][1]["error"]
    assert failed["tool_trace"][2]["tool"] == "finish"
    assert "读取失败" in failed["tool_trace"][2]["summary"]
