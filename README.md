# Application Agent

A learning project for a personal assistant that helps analyze job postings and prepare applications.

## Project structure

- `data/profile/` contains the applicant profile.
- `data/job_descriptions/` contains job postings.
- `src/application_agent/` contains the Python code.
- `tests/` is reserved for automated tests.
- `output/` is reserved for generated drafts.

The program currently reads the profile and displays its skills and a job description. From the project directory, run the following in PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m application_agent.cli
```

To load a job posting from a link, pass the URL in quotes:

```powershell
python -m application_agent.cli --url "https://example.com/job"
```

The program extracts text from the HTML page. Some sites require JavaScript or block automated requests, so their job descriptions may not be available this way.

Choose either `--url` or `--file`. If neither is provided, the program uses the example job description.

Use `--show-job` to display the job text used for the analysis. Without this flag, the text is still analyzed but is not printed.

Skill matching is case-insensitive and uses aliases defined in `SKILL_ALIASES` in `job_analysis.py`. Store alias keys in case-folded form, for example `data analysis`. The profile skill `Data analysis` also matches `Datenanalyse`.

To save an analysis to a specific file, use `--output`:

```powershell
python -m application_agent.cli --file "data/job_descriptions/example.txt" --output "output/example-analysis.json"
```

Without `--output`, the program writes to `output/analysis.json`. The output directory must already exist. If the output file already exists, the program leaves it unchanged and reports an error. Use `--output` with a different filename for another analysis.

The saved analysis includes the source and a `created_at` timestamp in ISO 8601 format using UTC.

`data/profile/profile.example.json` shows the profile format using placeholders. Your personal profile is stored in `data/profile/profile.json` and is excluded from Git by `.gitignore`.
