# Application Agent

A Python learning project for creating German cover letter drafts from an applicant profile and a job posting URL. The assistant uses a local language model through Ollama.

## Setup

1. Start Ollama and download `qwen3:4b-instruct` with `ollama pull qwen3:4b-instruct`.
2. Add your profile to `data/profile/profile.json` using `profile.example.json` as a guide.
3. Run the application from the project directory in PowerShell:

```powershell
$env:PYTHONPATH = "src"
.\.venv\bin\python.exe -m application_agent.cli --url "https://example.com/job"
```

The draft is displayed and saved to `output/cover_letter.txt`. Choose another file using `--output "output/company.txt"`. The destination directory must already exist. Existing files are not overwritten. Check the draft against your profile and the job posting before using it.

## Project structure

- `src/application_agent/cli.py` handles arguments and coordinates the workflow.
- `src/application_agent/profile.py` reads the applicant profile.
- `src/application_agent/job_analysis.py` fetches and extracts text from the job page.
- `src/application_agent/letter_draft.py` builds the model prompt.
- `src/application_agent/llm.py` sends the prompt to local Ollama.
- `tests/` contains automated tests.
- `output/` contains generated drafts and is excluded from Git.

Job sites may require JavaScript or block automated requests. The extracted page text can include navigation or related jobs, so verify the result. If the model or page cannot be reached, the CLI reports the error.

Run the tests with:

```powershell
.\.venv\bin\python.exe -m pytest
```
