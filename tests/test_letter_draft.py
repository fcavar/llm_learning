import json

from application_agent.letter_draft import create_cover_letter


# Tests for create_cover_letter
def test_create_cover_letter_passes_profile_and_job_to_model(monkeypatch):
    captured_prompts = []

    def fake_ask_model(prompt):
        captured_prompts.append(prompt)
        return "Sehr geehrte Damen und Herren, ..."

    monkeypatch.setattr("application_agent.letter_draft.ask_model", fake_ask_model)
    profile = {"name": "Beispiel", "skills": ["Python"], "experience": "Prüfen"}
    job_text = "Python-Entwicklung für Industrieanlagen"

    result = create_cover_letter(profile, job_text)

    assert result == "Sehr geehrte Damen und Herren, ..."
    assert json.dumps(profile, ensure_ascii=False, indent=2) in captured_prompts[0]
    assert job_text in captured_prompts[0]
    assert "Do not invent qualifications" in captured_prompts[0]
