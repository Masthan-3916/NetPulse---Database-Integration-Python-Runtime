from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app import db
from app.db.database import Base, get_session
from app.main import app


@pytest.fixture
def test_engine(tmp_path, monkeypatch) -> Generator[Engine, None, None]:
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test_netpulse.db'}",
        connect_args={"check_same_thread": False},
    )
    monkeypatch.setattr(db.database, "engine", engine)
    yield engine
    engine.dispose()


@pytest.fixture
def client(test_engine: Engine) -> Generator[TestClient, None, None]:
    factory = sessionmaker(bind=test_engine, expire_on_commit=False)

    def override_session() -> Generator[Session, None, None]:
        session = factory()
        try:
            yield session
            session.commit()
        except BaseException:
            session.rollback()
            raise
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_session, None)


@pytest.fixture
def session_factory(test_engine: Engine):
    Base.metadata.create_all(bind=test_engine)
    return sessionmaker(bind=test_engine, expire_on_commit=False)