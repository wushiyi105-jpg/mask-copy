"""生成 Mask Copy 的 4 页样例 PDF：旋转页、隐藏文字和附件。

样例只用于本地演示和自动测试，文件提交在 static/samples/mask-sample.pdf。
运行：uv run python scripts/make_sample_pdf.py
"""
from __future__ import annotations

from pathlib import Path

import pypdfium2 as pdfium
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "static" / "samples" / "mask-sample.pdf"


def top_y(top: float) -> float:
    return A4[1] - top - 20


def build() -> None:
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(TARGET), pagesize=A4)
    width, height = A4

    # 第 1 页：姓名、证件号、银行账号。
    c.setFont("Helvetica-Bold", 22)
    c.drawString(60, height - 90, "ACCOUNT OPENING RECORD")
    c.setFont("Helvetica", 12)
    c.drawString(60, height - 125, "Private and confidential · sample document")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(60, top_y(150), "FULL NAME")
    c.setFont("Helvetica", 18)
    c.drawString(60, top_y(150) - 22, "LIN ZHIYUAN")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(60, top_y(210), "IDENTITY NUMBER")
    c.setFont("Helvetica", 16)
    c.drawString(60, top_y(210) - 22, "110101199001011234")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(60, top_y(250), "BANK ACCOUNT")
    c.setFont("Helvetica", 16)
    c.drawString(60, top_y(250) - 22, "6222 0202 0000 9876 543")

    c.setFont("Helvetica", 10)
    c.drawString(60, 80, "Page 1 / 4 · account opening")
    c.showPage()

    # 第 2 页：联系人和电话；另有一行白色隐藏文字，仍然可被提取。
    c.setFont("Helvetica-Bold", 22)
    c.drawString(60, height - 90, "CONTACT SHEET")
    c.setFont("Helvetica", 12)
    c.drawString(60, height - 125, "Relationship manager copy")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(60, top_y(130), "CONTACT")
    c.setFont("Helvetica", 17)
    c.drawString(60, top_y(130) - 22, "MS. CHEN / WEALTH DESK")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(60, top_y(250), "PHONE")
    c.setFont("Helvetica", 18)
    c.drawString(60, top_y(250) - 22, "+86 138 0000 1234")

    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica", 11)
    c.drawString(60, top_y(330), "HIDDEN CODE 9988")
    c.setFillColorRGB(0, 0, 0)

    c.setFont("Helvetica", 10)
    c.drawString(60, 80, "Page 2 / 4 · contact sheet")
    c.showPage()

    # 第 3 页：真正带 /Rotate 90 的旋转页，框选时会看到竖排内容。
    c.setPageRotation(90)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(72, 72, "ROTATED PAGE · INTERNAL COPY")
    c.setFont("Helvetica", 12)
    c.drawString(72, 105, "ROTATED CODE 7788")
    c.showPage()
    c.setPageRotation(0)

    # 第 4 页：附件说明与嵌入的 settlement.csv。
    c.setFont("Helvetica-Bold", 22)
    c.drawString(60, height - 90, "SETTLEMENT ATTACHMENT")
    c.setFont("Helvetica", 12)
    c.drawString(60, height - 125, "The source PDF carries an embedded settlement.csv file.")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(60, top_y(130), "ATTACHMENT")
    c.setFont("Helvetica", 16)
    c.drawString(60, top_y(130) - 22, "settlement.csv · account 6222 0202 0000 9876 543")

    c.setFont("Helvetica", 10)
    c.drawString(60, 80, "Page 4 / 4 · attachment cover")
    c.showPage()
    c.save()

    doc = pdfium.PdfDocument(str(TARGET))
    attachment = doc.new_attachment("settlement.csv")
    attachment.set_data(b"account,amount\n6222020200009876543,1250.00\n")
    temp = TARGET.with_suffix(".tmp.pdf")
    doc.save(str(temp))
    doc.close()
    temp.replace(TARGET)


if __name__ == "__main__":
    build()
    print(TARGET)
