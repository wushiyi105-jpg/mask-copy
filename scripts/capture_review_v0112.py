"""Capture Mask Copy v0.1.12 AI review UI evidence with local stub + Chromium.

Starts the app and scripts/local_openai_stub.py, then drives the real HTTP
adapter, tool planning, judgment, explanation, memo save and 409 conflict.

    uv run python scripts/capture_review_v0112.py
"""
from __future__ import annotations

import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
from cryptography.fernet import Fernet
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "assets" / "shots"
EVIDENCE = ROOT / "assets" / "evidence"
SAMPLE_PDF = ROOT / "static" / "samples" / "mask-sample.pdf"


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_app(proc: subprocess.Popen, base: str) -> None:
    deadline = time.time() + 30
    while time.time() < deadline:
        if proc.poll() is not None:
            raise SystemExit(f"server exited early: {proc.returncode}")
        try:
            if httpx.get(f"{base}/app", timeout=1).status_code == 200:
                return
        except httpx.HTTPError:
            time.sleep(0.5)
    raise SystemExit("server did not become healthy")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def shot(page, name: str) -> dict:
    path = SHOTS / f"mask-copy-v0.1.12-{name}.png"
    page.wait_for_timeout(500)
    page.screenshot(path=str(path), full_page=True, animations="disabled")
    box = page.evaluate(
        "() => ({w: window.innerWidth, h: document.documentElement.scrollHeight, "
        "dw: document.documentElement.scrollWidth, bw: document.body.scrollWidth, "
        "cw: document.documentElement.clientWidth})"
    )
    return {
        "name": name,
        "file": str(path.relative_to(ROOT)).replace("\\", "/"),
        "width": box["w"],
        "height": box["h"],
        "doc_scroll_width": box["dw"],
        "body_scroll_width": box["bw"],
        "client_width": box["cw"],
        "no_horizontal_overflow": box["dw"] <= box["cw"] and box["bw"] <= box["cw"],
        "bytes": path.stat().st_size,
        "sha256": _sha(path),
    }


def main() -> dict:
    SHOTS.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    app_port = _free_port()
    stub_port = _free_port()
    base = f"http://127.0.0.1:{app_port}"
    temp_dir = Path(tempfile.mkdtemp(prefix="mask-copy-review-"))
    env = os.environ.copy()
    env["MASK_COPY_DB"] = str(temp_dir / "review.db")
    env["MASK_COPY_SECRET"] = Fernet.generate_key().decode("utf-8")

    app_proc = subprocess.Popen(
        [sys.executable, "-m", "mask_copy", "web", "--port", str(app_port)],
        cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    stub_log = EVIDENCE / "mask-copy-v0.1.12-stub-trace.jsonl"
    stub_proc = subprocess.Popen(
        [sys.executable, str(ROOT / "scripts" / "local_openai_stub.py"),
         "--port", str(stub_port), "--log", str(stub_log)],
        cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    checks: dict = {}
    shots: list[dict] = []
    try:
        _wait_app(app_proc, base)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            desktop = browser.new_context(viewport={"width": 1280, "height": 900})
            page = desktop.new_page()

            page.goto(f"{base}/app/settings/ai")
            page.locator("input[name=base_url]").fill(f"http://127.0.0.1:{stub_port}/v1")
            page.locator("input[name=model]").fill("stub-model")
            page.locator("input[name=api_key]").fill("sk-test-ui")
            with page.expect_navigation():
                page.locator("button:has-text('保存配置')").click()
            page.wait_for_load_state("networkidle")
            checks["model_configured"] = "未验证" in page.locator("body").inner_text()

            # 上传样例 PDF；再把第一条框改为未确认，制造待处理项供复核台演示。
            sample_boxes = (
                "page,label,x,y,w,h,ok\n1,姓名,60,174,230,24,yes\n1,证件号,60,234,230,24,yes\n"
                "1,银行账号,60,274,390,24,yes\n1,空白备注,60,320,240,28,yes\n"
                "2,联系人,60,158,260,24,yes\n2,电话,60,278,300,24,yes\n"
                "3,旋转页内部编号,100,65,25,135,yes\n4,附件说明,60,158,430,24,yes"
            )
            client = httpx.Client(base_url=base, follow_redirects=False)
            upload = client.post(
                "/app/preview",
                data={"boxes": sample_boxes},
                files={"pdf": (SAMPLE_PDF.name, SAMPLE_PDF.read_bytes(), "application/pdf")},
            )
            checks["upload_status"] = upload.status_code
            record_id = upload.headers["location"].rsplit("/", 1)[-1]
            pending_boxes = sample_boxes.replace("1,姓名,60,174,230,24,yes", "1,姓名,60,174,230,24,no")
            client.post(f"/app/records/{record_id}/boxes", data={"boxes": pending_boxes})
            checks["record_id"] = record_id

            page.goto(f"{base}/app/records/{record_id}/review")
            checks["consent_visible"] = "复核前确认" in page.locator("body").inner_text()
            checks["consent_has_scope"] = "源 PDF 字节" in page.locator("body").inner_text()
            shots.append(shot(page, "review-consent-1280"))

            page.locator("input[name=confirm_send]").check()
            with page.expect_navigation():
                page.locator("button:has-text('开始 AI 复核')").click()
            page.wait_for_load_state("networkidle")
            review_url = page.url
            review_id = review_url.split("/app/reviews/")[1].split("?")[0]
            body = page.locator("body").inner_text()
            checks["review_url"] = review_url
            checks["risk_high"] = "高风险" in body
            checks["has_judgment"] = "判断" in body
            checks["has_explanation"] = "解释" in body
            checks["has_tool_trace"] = "工具轨迹" in body
            checks["has_pending_items"] = "pending_items" in body
            checks["has_box_context"] = "box_context" in body
            checks["has_coverage_basis"] = "coverage_basis" in body
            checks["has_memo"] = "处置说明" in body
            checks["pending_notice"] = "待核实" in body
            checks["tool_step_count"] = page.locator(".review-table.trace tbody tr").count()
            shots.append(shot(page, "review-1280"))

            stale = desktop.new_page()
            stale.goto(review_url)
            checks["stale_initial_revision"] = stale.locator("input[name=expected_revision]").get_attribute("value")

            memo = page.locator("textarea[name=memo_body]")
            original = memo.input_value()
            memo.fill(original + "\n\n人工复核：先补齐缺框页，再确认框位后导出。")
            with page.expect_navigation():
                page.locator("button:has-text('保存处置说明')").click()
            page.wait_for_load_state("networkidle")
            checks["saved_banner"] = "处置说明已保存" in page.locator("body").inner_text()
            checks["saved_body"] = "人工复核" in page.locator("textarea[name=memo_body]").input_value()
            shots.append(shot(page, "review-saved-1280"))

            stale.locator("textarea[name=memo_body]").fill("旧页面这次编辑不能丢。")
            with stale.expect_navigation() as nav:
                stale.locator("button:has-text('保存处置说明')").click()
            response = nav.value
            stale.wait_for_load_state("networkidle")
            checks["conflict_http_status"] = response.status if response else None
            checks["conflict_preserved_input"] = "旧页面这次编辑不能丢" in stale.locator("textarea[name=memo_body]").input_value()
            checks["conflict_message"] = "可直接再次保存" in stale.locator("body").inner_text()
            checks["conflict_current_revision"] = stale.locator("input[name=expected_revision]").get_attribute("value")
            shots.append(shot(stale, "review-conflict-409-1280"))

            with stale.expect_navigation():
                stale.locator("button:has-text('保存处置说明')").click()
            stale.wait_for_load_state("networkidle")
            checks["recovered_saved_banner"] = "处置说明已保存" in stale.locator("body").inner_text()
            checks["recovered_body"] = "旧页面这次编辑不能丢" in stale.locator("textarea[name=memo_body]").input_value()
            shots.append(shot(stale, "review-recovered-1280"))

            mobile = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
            mp = mobile.new_page()
            mp.goto(review_url)
            checks["mobile_pending_notice"] = "待核实" in mp.locator("body").inner_text()
            shots.append(shot(mp, "review-390"))

            exported = client.get(f"/app/reviews/{review_id}.md")
            assert exported.status_code == 200, exported.status_code
            (EVIDENCE / "mask-copy-v0.1.12-review.md").write_bytes(exported.content)
            checks["review_md_status"] = exported.status_code
            checks["review_md_bytes"] = len(exported.content)
            checks["review_md_sha256"] = hashlib.sha256(exported.content).hexdigest()
            checks["review_md_has_body"] = "旧页面这次编辑不能丢" in exported.text
            checks["review_md_has_source"] = "metric:待处理" in exported.text

            browser.close()

        out = {
            "version": "v0.1.12",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "base_url": base,
            "record_id": record_id,
            "review_id": review_id,
            "checks": checks,
            "shots": shots,
            "shot_count": len(shots),
        }
        (EVIDENCE / "mask-copy-v0.1.12-review-ui.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return out
    finally:
        stub_proc.terminate()
        app_proc.terminate()
        try:
            stub_proc.wait(timeout=8)
            app_proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            stub_proc.kill()
            app_proc.kill()


if __name__ == "__main__":
    result = main()
    print(json.dumps({k: v for k, v in result.items() if k not in {"shots", "checks"}}, ensure_ascii=False, indent=2))
    print(json.dumps(result["checks"], ensure_ascii=False, indent=2))
