import json
import re

from anthropic import Anthropic

from app.core.config import settings

_client = Anthropic(api_key=settings.anthropic_api_key)


def _call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 1500) -> str:
    """
    Low-level function that actually talks to Claude. Kept as the single
    point of contact with the provider — swapping providers later means
    rewriting this one function, not every caller.
    """
    response = _client.messages.create(
        model=settings.llm_model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )

    for block in response.content:
        if block.type == "text":
            return block.text
    return ""


def _parse_json_response(raw: str) -> dict:
    """
    Parses LLM output as JSON, stripping markdown code fences if present.
    Models sometimes wrap JSON in ```json ... ``` even when told not to.
    """
    cleaned = re.sub(r"```json\s*|```\s*", "", raw).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as err:
        raise ValueError(f"LLM did not return valid JSON: {err}") from err


def analyze_resume(resume_text: str) -> dict:
    """Analyzes resume text and returns structured feedback."""
    system_prompt = """You are an expert technical recruiter and resume reviewer, with additional expertise in
Applicant Tracking System (ATS) compatibility.
Analyze the resume text provided and respond with ONLY a JSON object, no preamble, no markdown fences.
The JSON must have exactly this shape:
{
  "extractedSkills": ["skill1", "skill2", ...],
  "experienceSummary": "2-4 sentence summary of the candidate's experience level and background",
  "strengths": ["strength1", "strength2", ...],
  "missingSkills": ["gap1", "gap2", ...],
  "suggestedImprovements": ["improvement1", "improvement2", ...],
  "resumeScore": <integer 0-100 reflecting overall resume quality (content, clarity, impact)>,
  "atsScore": <integer 0-100 reflecting specifically how well this resume would parse and rank in an
    Applicant Tracking System — consider use of standard section headers, absence of tables/columns/images
    that ATS parsers struggle with, keyword alignment with the candidate's apparent target roles, and
    standard file-friendly formatting (note: you are seeing extracted text, so infer likely formatting
    risk from structure/spacing artifacts in the text itself)>,
  "atsNotes": ["specific ATS-related observation 1", "specific ATS-related observation 2", ...]
}
atsScore and resumeScore measure different things and are often NOT the same number — a resume can be
well-written (high resumeScore) but ATS-unfriendly (low atsScore) due to formatting, or vice versa."""

    user_prompt = f"Resume text:\n\n{resume_text}"

    raw = _call_llm(system_prompt, user_prompt, max_tokens=1500)
    return _parse_json_response(raw)


def generate_interview_questions(resume_text: str, target_role: str) -> dict:
    """Generates interview questions based on resume content and a target role."""
    system_prompt = """You are an expert technical interviewer.
Based on the candidate's resume and their target role, generate interview questions.
Respond with ONLY a JSON object, no preamble, no markdown fences.
The JSON must have exactly this shape:
{
  "role": "the target role",
  "questions": [
    {
      "question": "the question text",
      "difficulty": "Easy" | "Medium" | "Hard",
      "category": "e.g. Technical, Behavioral, System Design",
      "modelAnswerOrHint": "a model answer or hint for the candidate to prepare with"
    }
  ]
}
Generate exactly 9 questions total: 3 Easy, 3 Medium, 3 Hard."""

    user_prompt = f"Target role: {target_role}\n\nResume text:\n\n{resume_text}"

    raw = _call_llm(system_prompt, user_prompt, max_tokens=2500)
    return _parse_json_response(raw)
