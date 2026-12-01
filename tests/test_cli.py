import json
import sys

from urllib.error import URLError

from application_agent.cli import main


# Tests for main
def test_main_creates_draft_from_profile_and_url(tmp_path, monkeypatch, capsys):
    profile_dir = tmp_path / "data" / "profile"
    profile_dir.mkdir(parents=True)
    profile = {"name": "Example", "skills": ["Python"]}
    (profile_dir / "profile.json").write_text(json.dumps(profile), encoding="utf-8")
    output = tmp_path / "draft.txt"
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["app", "--url", "https://example.com/job", "--output", str(output)])
    monkeypatch.setattr("application_agent.cli.read_job_description_from_url", lambda url: "Python developer")
    calls = []

    def generate(received_profile, job_text):
        calls.append((received_profile, job_text))
        return "Application draft"

    monkeypatch.setattr("application_agent.cli.create_cover_letter", generate)
    assert main() == 0
    assert calls == [(profile, "Python developer")]
    assert output.read_text(encoding="utf-8") == "Application draft\n"
    assert "Application draft" in capsys.readouterr().out


def test_main_preserves_existing_draft(tmp_path, monkeypatch, capsys):
    profile_dir = tmp_path / "data" / "profile"
    profile_dir.mkdir(parents=True)
    (profile_dir / "profile.json").write_text(json.dumps({"name": "Example"}), encoding="utf-8")
    output = tmp_path / "draft.txt"
    output.write_text("original", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["app", "--url", "https://example.com/job", "--output", str(output)])
    monkeypatch.setattr("application_agent.cli.read_job_description_from_url", lambda url: "Job")
    monkeypatch.setattr("application_agent.cli.create_cover_letter", lambda profile, job: "New draft")
    assert main() == 1
    assert output.read_text(encoding="utf-8") == "original"
    assert "--output" in capsys.readouterr().err


def test_main_reports_unavailable_model(tmp_path, monkeypatch, capsys):
    profile_dir = tmp_path / "data" / "profile"
    profile_dir.mkdir(parents=True)
    (profile_dir / "profile.json").write_text(json.dumps({"name": "Example"}), encoding="utf-8")
    output = tmp_path / "draft.txt"
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["app", "--url", "https://example.com/job", "--output", str(output)])
    monkeypatch.setattr("application_agent.cli.read_job_description_from_url", lambda url: "Job")

    def unavailable(profile, job):
        raise URLError("connection refused")

    monkeypatch.setattr("application_agent.cli.create_cover_letter", unavailable)
    assert main() == 1
    assert "Could not generate" in capsys.readouterr().err
    assert not output.exists()
