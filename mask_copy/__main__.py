"""CLI 入口：python -m mask_copy web / sample（旧 demo 保留兼容）。"""
import json

import typer
import uvicorn

from mask_copy.adapters.db import init_db
from mask_copy.app.service import execute
from mask_copy.iface.config import PRODUCT

app = typer.Typer(help="Mask Copy：采购遮挡副本")


@app.command()
def web(host: str = "127.0.0.1", port: int = 8000) -> None:
    """启动 Web 工作台。"""
    init_db()
    uvicorn.run("mask_copy.iface.web:app", host=host, port=port, reload=False)


@app.command()
def sample(json_out: bool = False) -> None:
    """用内置样例跑一次，输出结果。"""
    data = execute(PRODUCT["sample"])
    if json_out:
        typer.echo(json.dumps(data["result"], ensure_ascii=False, indent=2))
        return
    typer.echo(data["result"]["summary"])
    for section in data["result"]["sections"]:
        typer.echo(f"\n## {section['heading']}")
        if section.get("type") == "table":
            for row in section["rows"]:
                typer.echo(" | ".join(str(v) for v in row))
        elif section.get("type") == "list":
            for item in section["items"]:
                typer.echo(f"- {item}")


@app.command("demo", hidden=True)
def demo(json_out: bool = False) -> None:
    """已弃用兼容入口；等同 sample。新调用请用 sample。"""
    sample(json_out)


if __name__ == "__main__":
    app()
