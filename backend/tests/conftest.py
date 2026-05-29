from typing import Generator

import pytest
from fastapi.testclient import TestClient
from main import app

try:
    from sqlmodel import Session
    from core.db import engine, init_db
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False


@pytest.fixture(scope="session", autouse=True)
def db() -> Generator:
    if not DB_AVAILABLE:
        yield
        return
    with Session(engine) as session:
        init_db(session)
        yield session


@pytest.fixture(scope="module")
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as c:
        yield c
