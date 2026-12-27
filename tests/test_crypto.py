from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app import crypto, llm
from app import db as db_module
from app.models import Settings


def _save_key(client, key):
    client.put(
        "/api/settings",
        json={
            "openai_base_url": "https://api.openai.com/v1",
            "openai_api_key": key,
            "llm_model": "gpt-4o-mini",
            "llm_vision_model": "gpt-4o-mini",
        },
    )


def test_api_key_is_stored_encrypted_and_still_masked(client, session):
    _save_key(client, "sk-real-secret")
    session.expire_all()
    stored = session.get(Settings, 1).openai_api_key
    assert stored.startswith(crypto.PREFIX)
    assert "sk-real-secret" not in stored
    assert crypto.reveal(stored) == "sk-real-secret"
    assert client.get("/api/settings").json()["openai_api_key"] == "••••••••"


def test_llm_client_gets_the_decrypted_key(client, session):
    _save_key(client, "sk-real-secret")
    session.expire_all()
    assert llm._client(session.get(Settings, 1)).api_key == "sk-real-secret"


def test_value_sealed_with_another_key_reveals_empty(monkeypatch):
    sealed = crypto.seal("sk-real-secret")
    monkeypatch.setenv(crypto.ENV_KEY, "a-different-key")
    assert crypto.reveal(sealed) == ""


def test_plaintext_and_empty_values_pass_through():
    assert crypto.reveal("typed-into-test-connection") == "typed-into-test-connection"
    assert crypto.seal("") == ""
    sealed = crypto.seal("x")
    assert crypto.seal(sealed) == sealed


def test_key_file_is_generated_once_with_owner_only_permissions(monkeypatch, tmp_path):
    monkeypatch.delenv(crypto.ENV_KEY)
    monkeypatch.setattr(crypto, "KEY_FILE", tmp_path / "secret.key")
    sealed = crypto.seal("sk-real-secret")
    assert (tmp_path / "secret.key").stat().st_mode & 0o777 == 0o600
    assert crypto.reveal(sealed) == "sk-real-secret"


def test_init_db_encrypts_a_plaintext_key_from_before(monkeypatch):
    old = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(old)
    with Session(old) as s:
        s.add(Settings(id=1, openai_api_key="sk-legacy-plaintext"))
        s.commit()
    monkeypatch.setattr(db_module, "engine", old)

    db_module.init_db()

    with Session(old) as s:
        stored = s.get(Settings, 1).openai_api_key
    assert stored.startswith(crypto.PREFIX)
    assert crypto.reveal(stored) == "sk-legacy-plaintext"
