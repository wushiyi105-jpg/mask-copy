"""PDF 渲染与重建：pypdfium2 读页，Pillow 画覆盖框并输出图像层 PDF。"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pypdfium2 as pdfium
from PIL import Image, ImageDraw

# 预览缩放：1 PDF 点 = 2 像素；页面宽 595 点 → 1190 像素预览。
PREVIEW_SCALE = 2
REDACT_SCALE = 2


def inspect(path: str | Path) -> list[dict[str, Any]]:
    pdf_path = Path(path)
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise ValueError("PDF 文件为空或不存在")
    pdf = pdfium.PdfDocument(str(pdf_path))
    try:
        pages = []
        for index in range(len(pdf)):
            page = pdf[index]
            width, height = page.get_size()
            text = page.get_textpage().get_text_bounded() or ""
            pages.append({
                "number": index + 1,
                "w": int(round(width)),
                "h": int(round(height)),
                "rotation": int(page.get_rotation()),
                "chars": len(text.strip()),
                "text": text,
            })
        if not pages:
            raise ValueError("PDF 没有可读取的页面")
        return pages
    finally:
        pdf.close()


def document_info(path: str | Path) -> dict[str, Any]:
    """读取附件和文档元数据，用于验收源文件和导出副本的差异。"""
    pdf = pdfium.PdfDocument(str(path))
    try:
        attachments = []
        for index in range(pdf.count_attachments()):
            attachment = pdf.get_attachment(index)
            attachments.append({
                "name": attachment.get_name() or "",
                "bytes": len(attachment.get_data() or b""),
            })
        metadata = pdf.get_metadata_dict() or {}
        return {
            "pages": len(pdf),
            "attachments": attachments,
            "metadata": {str(k): str(v) for k, v in metadata.items() if v},
        }
    finally:
        pdf.close()


def render_preview(path: str | Path, page_number: int, out_path: str | Path) -> tuple[int, int]:
    pdf = pdfium.PdfDocument(str(path))
    try:
        page = pdf[page_number - 1]
        bitmap = page.render(scale=PREVIEW_SCALE)
        image = bitmap.to_pil().convert("RGB")
        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        image.save(out, format="PNG")
        return image.width, image.height
    finally:
        pdf.close()


def _rect(box: dict[str, Any], scale: float) -> tuple[int, int, int, int]:
    x = int(round(float(box["x"]) * scale))
    y = int(round(float(box["y"]) * scale))
    w = int(round(float(box["w"]) * scale))
    h = int(round(float(box["h"]) * scale))
    return x, y, x + w, y + h


def redact(path: str | Path, boxes: list[dict[str, Any]], out_path: str | Path) -> dict[str, Any]:
    """把每页渲染成图片，在图片上填黑框，再合成新的图像层 PDF。

    输出 PDF 不带原文字层，因此被遮挡文字无法被搜索、复制或提取；
    未遮挡页面同样变成图片，这是以“整份副本无文本层”换取脱敏确定性。
    """
    source = Path(path)
    destination = Path(out_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    pdf = pdfium.PdfDocument(str(source))
    pages: list[Image.Image] = []
    try:
        for index in range(len(pdf)):
            page = pdf[index]
            bitmap = page.render(scale=REDACT_SCALE)
            image = bitmap.to_pil().convert("RGB")
            draw = ImageDraw.Draw(image)
            for box in boxes:
                if int(box["page"]) != index + 1:
                    continue
                draw.rectangle(_rect(box, REDACT_SCALE), fill=(0, 0, 0))
            pages.append(image)
        if not pages:
            raise ValueError("PDF 没有页面")
        first, rest = pages[0], pages[1:]
        first.save(destination, format="PDF", save_all=True, append_images=rest, resolution=72 * REDACT_SCALE)
    finally:
        pdf.close()
        for image in pages:
            image.close()
    return {"bytes": destination.stat().st_size, "pages": len(pages)}


def extract_text(path: str | Path) -> str:
    pdf = pdfium.PdfDocument(str(path))
    try:
        chunks = []
        for index in range(len(pdf)):
            page = pdf[index]
            chunks.append(page.get_textpage().get_text_bounded() or "")
        return "\n".join(chunks)
    finally:
        pdf.close()


__all__ = ["inspect", "document_info", "render_preview", "redact", "extract_text", "PREVIEW_SCALE"]
