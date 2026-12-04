from app.config import Settings


def test_environment_overrides_default(monkeypatch) -> None:
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    monkeypatch.setenv("APP_MILVUS_URI", "storage/test.db")

    settings = Settings(_env_file=None)

    assert settings.environment == "test"
    assert settings.milvus_uri == "storage/test.db"
