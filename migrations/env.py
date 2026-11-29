import os
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, inspect, pool

from mask_copy.adapters.db import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

DEFAULT_DB = Path(__file__).resolve().parents[1] / "data" / "mask-copy.db"
DB = Path(os.getenv("MASK_COPY_DB", str(DEFAULT_DB)))
config.set_main_option("sqlalchemy.url", f"sqlite:///{DB}")
target_metadata = Base.metadata

LEGACY_COLUMNS = {"id", "kind", "status", "fields", "result", "created_at", "updated_at"}


def _stamp_legacy_database(connection) -> None:
    """v0.1.2 的库有 records 表但没有 alembic_version。

    v0.1.2 的表结构与 0001 一致。先核对列，再补写 0001 版本记录，
    让正式 `alembic upgrade head` 继续执行 0002；不改旧记录字节。
    """
    tables = set(inspect(connection).get_table_names())
    if "records" not in tables or "alembic_version" in tables:
        return
    columns = {column["name"] for column in inspect(connection).get_columns("records")}
    if not LEGACY_COLUMNS <= columns:
        raise RuntimeError("旧库 records 表结构与 0001 不一致，拒绝自动盖章")
    connection.exec_driver_sql(
        "CREATE TABLE alembic_version ("
        "version_num VARCHAR(32) NOT NULL, "
        "CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num))"
    )
    connection.exec_driver_sql("INSERT INTO alembic_version (version_num) VALUES ('0001')")
    connection.commit()


def run_migrations_offline() -> None:
    context.configure(url=config.get_main_option("sqlalchemy.url"), target_metadata=target_metadata,
                      literal_binds=True, dialect_opts={"paramstyle": "named"})
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(config.get_section(config.config_ini_section, {}),
                                     prefix="sqlalchemy.", poolclass=pool.NullPool)
    with connectable.connect() as connection:
        _stamp_legacy_database(connection)
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()
        connection.commit()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
