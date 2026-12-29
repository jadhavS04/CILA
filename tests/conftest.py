import os
import pytest
from pathlib import Path

@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    # Storage reads the DB URL at import time; tests use a temporary isolated SQLite database.
    import cila.storage as storage
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread":False})
    storage.engine = engine
    storage.SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    storage.Base.metadata.create_all(engine)
    yield storage
    engine.dispose()
