import argparse
import json
import pytest
import sys

from datetime import datetime, timezone

from application_agent.cli import main, parse_arguments, read_job_description


# Tests for main
@pytest.mark.parametrize("show_job", [False, True])
def test_main_displays_job_only_when_requested(tmp_path, monkeypatch, capsys, show_job):
    profile_dir = tmp_path / "data" / "profile"
    profile_dir.mkdir(parents=True)
    (profile_dir / "profile.json").write_text(
        json.dumps({"name": "Example", "skills": ["Python"]}), encoding="utf-8"
    )
    job_file = tmp_path / "job.txt"
    job_text = "Unique job description: Python experience."
    job_file.write_text(job_text, encoding="utf-8")
    output_file = tmp_path / "result.json"
    args = ["application_agent", "--file", str(job_file), "--output", str(output_file)]
    if show_job:
        args.append("--show-job")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", args)

    main()

    assert (job_text in capsys.readouterr().out) is show_job
    result = json.loads(output_file.read_text(encoding="utf-8"))
    assert result["matched_skills"] == ["Python"]


def test_main_preserves_existing_output_and_explains_options(tmp_path, monkeypatch, capsys):
    profile_dir = tmp_path / "data" / "profile"
    profile_dir.mkdir(parents=True)
    (profile_dir / "profile.json").write_text(
        json.dumps({"name": "Example", "skills": ["Python"]}), encoding="utf-8"
    )
    job_file = tmp_path / "job.txt"
    job_file.write_text("Python experience", encoding="utf-8")
    output_file = tmp_path / "result.json"
    output_file.write_text("original", encoding="utf-8")
    args = ["application_agent", "--file", str(job_file), "--output", str(output_file)]
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", args)

    main()

    output = capsys.readouterr().out
    assert "already exists" in output
    assert "--output" in output
    assert output_file.read_text(encoding="utf-8") == "original"


def test_main_saves_analysis_to_requested_path(tmp_path, monkeypatch):
    profile_dir = tmp_path / "data" / "profile"
    profile_dir.mkdir(parents=True)
    profile = {"name": "Example", "skills": ["Python", "SQL"]}
    (profile_dir / "profile.json").write_text(json.dumps(profile), encoding="utf-8")
    job_file = tmp_path / "job.txt"
    job_file.write_text("Python experience", encoding="utf-8")
    output_file = tmp_path / "result.json"
    args = ["application_agent", "--file", str(job_file), "--output", str(output_file)]
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        args,
    )

    before = datetime.now(timezone.utc)
    main()
    after = datetime.now(timezone.utc)

    result = json.loads(output_file.read_text(encoding="utf-8"))
    assert result["matched_skills"] == ["Python"]
    assert result["unmatched_skills"] == ["SQL"]
    assert result["source"] == str(job_file)
    created_at = datetime.fromisoformat(result["created_at"])
    assert created_at.utcoffset() == timezone.utc.utcoffset(created_at)
    assert before <= created_at <= after


# Tests for parse_arguments
@pytest.mark.parametrize(
    ("arguments", "expected_url", "expected_file"),
    [
        ([], None, None),
        (["--url", "https://example.com/job"], "https://example.com/job", None),
        (["--file", "job.txt"], None, "job.txt"),
    ],
)
def test_parse_arguments_accepts_one_or_no_source(
    monkeypatch, arguments, expected_url, expected_file
):
    monkeypatch.setattr(sys, "argv", ["application_agent", *arguments])

    args = parse_arguments()

    assert args.url == expected_url
    assert args.file == expected_file


def test_parse_arguments_rejects_multiple_sources(monkeypatch, capsys):
    monkeypatch.setattr(
        sys, "argv", ["application_agent", "--url", "https://example.com/job", "--file", "job.txt"]
    )

    with pytest.raises(SystemExit) as error:
        parse_arguments()

    assert error.value.code == 2
    assert "not allowed with argument" in capsys.readouterr().err


# Tests for read_job_description
def test_read_job_description_from_file(tmp_path):
    job_file = tmp_path / "job.txt"
    job_text = "We are looking for Python experience."
    job_file.write_text(job_text, encoding="utf-8")
    args = argparse.Namespace(url=None, file=str(job_file))

    result = read_job_description(args)

    assert result == (job_text, str(job_file))
