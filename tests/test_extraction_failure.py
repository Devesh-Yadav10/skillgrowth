"""An LLM failure during skill extraction must not turn an already-saved
record into an error response: the entry is committed before the LLM is
called, so a 502 made clients retry and file duplicates (and left an orphan
feed entry with no owning Education/Employment/Project/LearningActivity row)."""

from pathlib import Path

import pytest

from app import llm
from app.llm import LLMRequestError


def _enable_failing_extraction(client, monkeypatch):
    client.put(
        "/api/settings",
        json={
            "openai_base_url": "http://127.0.0.1:9/v1",
            "openai_api_key": "",
            "llm_model": "m",
            "llm_vision_model": "m",
            "skill_extraction_enabled": True,
        },
    )

    def boom(*args, **kwargs):
        raise LLMRequestError("connection refused")

    monkeypatch.setattr(llm, "extract_and_match_text", boom)


def test_checkin_is_saved_and_reports_extraction_error(client, monkeypatch):
    _enable_failing_extraction(client, monkeypatch)
    resp = client.post("/api/evidence/text", json={"source_type": "checkin", "text": "did Python"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["linked_skills"] == []
    assert "connection refused" in body["extraction_error"]
    assert len(client.get("/api/evidence").json()) == 1


@pytest.mark.parametrize(
    ("path", "payload", "key"),
    [
        ("/api/profile/education", {"school": "Example University", "start_date": "2015-04-01"}, "education"),
        ("/api/profile/employment", {"company": "Example Corp", "start_date": "2019-04-01"}, "employment"),
        ("/api/learning", {"activity_type": "reading", "title": "A book"}, "activity"),
    ],
)
def test_owned_records_are_created_despite_extraction_error(client, monkeypatch, path, payload, key):
    _enable_failing_extraction(client, monkeypatch)
    resp = client.post(path, json=payload)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body[key]["evidence_id"]
    assert body["extraction_error"]
    # The feed entry is owned by the new row, not an orphan.
    entries = client.get("/api/evidence").json()
    assert [e["deletable"] for e in entries] == [False]


def test_successful_extraction_has_no_error(client):
    resp = client.post("/api/evidence/text", json={"source_type": "checkin", "text": "x"})
    assert resp.status_code == 200
    assert resp.json()["extraction_error"] is None


def test_image_is_saved_and_reports_extraction_error(client, monkeypatch):
    _enable_failing_extraction(client, monkeypatch)

    def boom(*args, **kwargs):
        raise LLMRequestError("no vision model")

    monkeypatch.setattr(llm, "extract_and_match_image", boom)
    resp = client.post(
        "/api/evidence/image",
        files={"file": ("cert.png", b"\x89PNG\r\n\x1a\n", "image/png")},
        data={"source_type": "certification"},
    )
    assert resp.status_code == 200
    body = resp.json()
    Path(body["evidence"]["file_path"]).unlink(missing_ok=True)
    assert "no vision model" in body["extraction_error"]
    assert len(client.get("/api/evidence").json()) == 1
