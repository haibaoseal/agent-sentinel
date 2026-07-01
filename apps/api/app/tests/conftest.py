import pytest
from app.db.models import AgentTask, Base
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


@pytest.fixture
def session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as db:
        yield db


@pytest.fixture
def task(session: Session) -> AgentTask:
    record = AgentTask(title="Test task", user_request="Handle email safely", status="pending")
    session.add(record)
    session.flush()
    return record
