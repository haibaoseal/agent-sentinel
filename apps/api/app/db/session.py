from collections.abc import Generator

from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.db.models import Base, User


def _connect_args() -> dict[str, bool]:
    if settings.database_url.startswith("sqlite"):
        return {"check_same_thread": False}
    return {}


engine = create_engine(settings.database_url, connect_args=_connect_args())
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    _ensure_phase4_columns()
    with SessionLocal() as session:
        existing = session.scalar(select(User).where(User.email == "demo@agentsentinel.local"))
        if existing is None:
            session.add(
                User(
                    email="demo@agentsentinel.local",
                    name="Demo Operator",
                    role="admin",
                )
            )
            session.commit()


def _ensure_phase4_columns() -> None:
    if not settings.database_url.startswith("sqlite"):
        return
    inspector = inspect(engine)
    if "approval_requests" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("approval_requests")}
    statements: list[str] = []
    if "risk_level" not in columns:
        statements.append(
            "ALTER TABLE approval_requests "
            "ADD COLUMN risk_level VARCHAR(50) NOT NULL DEFAULT 'high'"
        )
    if "risk_reasons_json" not in columns:
        statements.append(
            "ALTER TABLE approval_requests "
            "ADD COLUMN risk_reasons_json JSON NOT NULL DEFAULT '[]'"
        )
    if not statements:
        return
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
