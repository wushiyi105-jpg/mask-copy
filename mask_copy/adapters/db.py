"""SQLite 适配器。业务层不导入这里。"""
from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import JSON, DateTime, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from mask_copy.ports.store import RevisionConflict

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.getenv("MASK_COPY_DB", str(ROOT / "data" / "mask-copy.db")))


class Base(DeclarativeBase):
    pass


class Record(Base):
    __tablename__ = "records"
    id: Mapped[str] = mapped_column(String(24), primary_key=True)
    kind: Mapped[str] = mapped_column(String(48), index=True)
    status: Mapped[str] = mapped_column(String(16), default="ok")
    fields: Mapped[dict[str, Any]] = mapped_column(JSON)
    result: Mapped[dict[str, Any]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now())


DB_PATH.parent.mkdir(parents=True, exist_ok=True)
engine = create_engine(f"sqlite:///{DB_PATH}", future=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False, class_=Session)


def init_db() -> None:
    Base.metadata.create_all(engine)


class SqlStore:
    def save(self, kind: str, status: str, fields: dict[str, Any], result: dict[str, Any], record_id: str) -> str:
        with SessionLocal.begin() as db:
            if db.get(Record, record_id) is not None:
                return record_id
            db.add(Record(id=record_id, kind=kind, status=status, fields=fields, result=result))
        return record_id

    def update(self, record_id: str, *, status: str | None = None, fields: dict[str, Any] | None = None,
               result: dict[str, Any] | None = None) -> str | None:
        """更新已有记录；用于页面上保存框位，不新建重复主键。"""
        with SessionLocal.begin() as db:
            row = db.get(Record, record_id)
            if row is None:
                return None
            if status is not None:
                row.status = status
            if fields is not None:
                row.fields = fields
            if result is not None:
                row.result = result
            row.updated_at = datetime.now()
        return record_id

    def get(self, record_id: str) -> dict[str, Any] | None:
        with SessionLocal() as db:
            row = db.get(Record, record_id)
            if row is None:
                return None
            return {"id": row.id, "kind": row.kind, "status": row.status, "fields": row.fields,
                    "result": row.result, "created_at": row.created_at.isoformat()}

    def list(self, kind: str, limit: int = 20) -> list[dict[str, Any]]:
        with SessionLocal() as db:
            rows = db.scalars(select(Record).where(Record.kind == kind).order_by(Record.created_at.desc()).limit(limit)).all()
            return [{"id": r.id, "status": r.status, "summary": r.result.get("summary", ""),
                     "created_at": r.created_at.isoformat(), "result": r.result} for r in rows]

    def update_review(
        self, record_id: str, expected_revision: int, fields: dict[str, Any], result: dict[str, Any],
    ) -> int:
        """在 SQLite IMMEDIATE 锁内比较 revision，再写整个快照；旧页面返回 409。"""
        conn = sqlite3.connect(str(DB_PATH), timeout=8, isolation_level=None)
        try:
            conn.row_factory = sqlite3.Row
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT fields FROM records WHERE id = ?", (record_id,)).fetchone()
            if row is None:
                conn.rollback()
                raise KeyError(record_id)
            current_fields = json.loads(row["fields"])
            current = int(current_fields.get("revision", 0))
            if current != expected_revision:
                conn.rollback()
                raise RevisionConflict(current)
            next_fields = dict(fields)
            next_fields["revision"] = current + 1
            conn.execute(
                "UPDATE records SET status = ?, fields = ?, result = ? WHERE id = ?",
                ("draft", json.dumps(next_fields, ensure_ascii=False), json.dumps(result, ensure_ascii=False), record_id),
            )
            conn.commit()
            return current + 1
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


store = SqlStore()
