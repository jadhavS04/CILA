from fastapi.testclient import TestClient

def test_health_endpoints(monkeypatch, tmp_path):
    import cila.api as api
    from cila import storage
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    engine = create_engine(f"sqlite:///{tmp_path / 'api.db'}", connect_args={"check_same_thread":False})
    storage.engine = engine
    storage.SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    storage.init_db()
    client = TestClient(api.app)
    assert client.get("/health/live").json()["status"] == "ok"
