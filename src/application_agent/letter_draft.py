import json

from .llm import ask_model


def create_cover_letter(profile: dict, job_text: str) -> str:
    """Create a German cover letter based on a profile and a job posting."""
    profile_text = json.dumps(profile, ensure_ascii=False, indent=2)

    prompt = f"""
        Write a professional cover letter in German for this job posting.

        Use only facts from the applicant profile.
        Connect relevant skills and experience to the job requirements.
        Do not invent qualifications, experience, dates, or achievements.
        If information is missing, do not guess.
        Return only the cover letter.

        Applicant profile:
        {profile_text}

        Job posting:
        {job_text}
    """

    return ask_model(prompt)
