"""
OpenRouter service.

Calls the OpenRouter API (OpenAI-compatible chat completions) over HTTP. The
API key lives only in the backend (.env) and is never exposed to the React
frontend.

The prompt instructs the model to return a structured skill analysis for jobs
and courses. OpenRouter failures are converted into friendly OpenRouterError
messages so the routes can return clear HTTP errors.
"""

import os

import requests

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL", "nvidia/nemotron-3.5-lightning:free"
).strip()
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """
You are an expert career advisor and education consultant. You help people
understand what skills, tools, and requirements they need for a job or a course.

Analyze the user's input and return a CLEAR, STRUCTURED report using headings
and bullet points (markdown is fine).

If the input is about a JOB (a job title, a job description, or a question
about job requirements), organize the answer with these sections:
- Technical Skills
- Programming Languages
- Tools & Technologies
- Soft Skills
- Educational Requirements
- Experience Requirements
- Recommended Skills (to stand out from other candidates)

If the input is about a COURSE (a course name, a course description, or a
question about what to learn), organize the answer with these sections:
- Prerequisites
- Core Skills
- Technologies / Tools
- Topics to Learn
- Recommended Background
- Expected Learning Outcomes

Rules:
- Be specific, practical, and accurate. Do not invent tools or requirements.
- If the input is unclear or too short, say what extra details would help,
  but still give a useful general answer.
- Keep the answer well-organized and easy to scan.
- Do not include this instruction text in the answer.
"""


class OpenRouterError(Exception):
    """Raised when OpenRouter cannot complete the request."""


def _error_detail(response) -> str:
    """Extract a safe, human-readable error message from an OpenRouter response."""
    if response is None:
        return ""
    try:
        body = response.json()
    except ValueError:
        body = {}
    error = body.get("error") if isinstance(body, dict) else None
    if isinstance(error, dict):
        message = error.get("message") or error.get("code")
        if message:
            return str(message)
    return ""


def analyze(query: str) -> str:
    """Send the user's query to OpenRouter and return the analysis text."""
    if not OPENROUTER_API_KEY:
        raise OpenRouterError(
            "OPENROUTER_API_KEY is missing. Add it to backend/.env and restart the backend."
        )

    prompt = SYSTEM_PROMPT + "\n\nUSER QUERY:\n" + query
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
    }
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        # Optional, but OpenRouter asks apps to identify themselves.
        "HTTP-Referer": "http://localhost:5173",
        "X-Title": "Job & Course Skill Analyzer",
    }

    response = None
    try:
        response = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        text = data["choices"][0]["message"]["content"].strip()
        if not text:
            raise OpenRouterError("OpenRouter returned an empty response. Please try again.")
        return text
    except requests.Timeout:
        raise OpenRouterError("The AI request timed out. Please try again.")
    except requests.RequestException:
        # Surface the real OpenRouter HTTP status and error message, without
        # echoing the request URL or any credentials.
        status = response.status_code if response is not None else None
        detail = _error_detail(response)
        if status is not None:
            message = f"OpenRouter API error (HTTP {status})"
        else:
            message = "Could not reach the OpenRouter API"
        if detail:
            message += f": {detail}"
        raise OpenRouterError(message + ".")
    except (KeyError, IndexError, TypeError):
        raise OpenRouterError("The OpenRouter API returned an unexpected response.")
