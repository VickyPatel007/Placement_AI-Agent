import google.generativeai as genai
import json
import time
import re

def setup_gemini(api_key: str):
    """Configures the Gemini API."""
    genai.configure(api_key=api_key)

def _extract_json(text: str):
    """
    Robustly extracts a JSON object or array from a response string.
    Handles Gemini responses that wrap JSON in markdown code fences.
    """
    # Strip markdown code fences if present: ```json ... ```  or ``` ... ```
    text = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", text)
    if fence_match:
        text = fence_match.group(1).strip()

    # Try to find the first { or [ and parse from there
    for start_char, end_char in [('{', '}'), ('[', ']')]:
        start = text.find(start_char)
        end   = text.rfind(end_char)
        if start != -1 and end != -1 and end > start:
            candidate = text[start:end+1]
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                continue

    # Last resort: try parsing the whole text
    return json.loads(text)

def call_gemini(model_name: str, prompt: str, max_retries: int = 3) -> str:
    """
    Calls Gemini and returns raw text. Retries on rate-limit errors.
    Does NOT use response_mime_type (unsupported in older SDK versions).
    """
    model = genai.GenerativeModel(model_name)
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            err = str(e)
            if "429" in err or "quota" in err.lower() or "rate" in err.lower():
                wait = 5 * (attempt + 1)
                time.sleep(wait)
                continue
            raise e
    raise Exception(f"Gemini request failed after {max_retries} retries.")

def parse_resume_to_json(resume_text: str, api_key: str) -> dict:
    """Step 1: Parse resume text into structured JSON."""
    setup_gemini(api_key)

    prompt = f"""
Analyze the following resume and extract the candidate's information.

Resume Text:
---
{resume_text[:4000]}
---

Return ONLY a valid JSON object (no markdown, no explanation) with this exact structure:
{{
    "role": "most suitable job role string",
    "skills": ["skill1", "skill2", "skill3"],
    "experience_level": "Entry / Mid-Level / Senior / Lead"
}}
"""
    try:
        raw = call_gemini("gemini-1.5-flash", prompt)
        return _extract_json(raw)
    except Exception as e:
        return {
            "role": "Software Engineer",
            "skills": ["Python", "Communication", "Problem Solving"],
            "experience_level": "Mid-Level",
            "error": str(e)
        }

def discover_opportunities(role: str, location: str, api_key: str) -> list:
    """Step 2: Discover 3 mock job opportunities."""
    setup_gemini(api_key)

    prompt = f"""
Simulate finding exactly 3 mock tech job opportunities for the role '{role}' near '{location}'.
Use realistic but fictional company names (like TechNova, DataFlow Innovations, Acme Systems).

Return ONLY a valid JSON array (no markdown, no explanation) with this exact structure:
[
    {{
        "company_name": "Company Name",
        "job_title": "Job Title",
        "contact_email": "hr@company.com"
    }}
]
"""
    try:
        raw = call_gemini("gemini-1.5-flash", prompt)
        result = _extract_json(raw)
        # Ensure it's a list
        if isinstance(result, dict):
            result = [result]
        return result
    except Exception as e:
        return [
            {"company_name": "TechNova Solutions",      "job_title": role,            "contact_email": "hr@technovasolutions.mock"},
            {"company_name": "DataFlow Innovations",    "job_title": f"Senior {role}", "contact_email": "recruiting@dataflow.mock"},
            {"company_name": "Acme Systems",            "job_title": f"Lead {role}",   "contact_email": "careers@acmesystems.mock"},
        ]

def generate_cover_letter(role: str, company: str, skills: list, api_key: str) -> str:
    """Step 3: Generate a personalized cover letter."""
    setup_gemini(api_key)
    skills_str = ", ".join(skills[:10])  # cap to avoid prompt overflow

    prompt = f"""
Write a highly professional and compelling cover letter for the position of {role} at {company}.
Organically mention these skills: {skills_str}.
Write only the body of the letter — no salutation placeholders, just clean professional prose.
Keep it under 300 words.
"""
    try:
        return call_gemini("gemini-1.5-pro", prompt)
    except Exception:
        # Fallback template
        return (
            f"I am writing to express my strong interest in the {role} position at {company}. "
            f"With expertise in {skills_str}, I am confident I can contribute meaningfully to your team. "
            f"I look forward to discussing how my background aligns with your goals."
        )

def generate_interview_questions(role: str, skills: list, api_key: str) -> str:
    """Step 4: Generate tailored interview prep questions."""
    setup_gemini(api_key)
    skills_str = ", ".join(skills[:8])

    prompt = f"""
Generate exactly 10 tailored interview preparation questions for a {role} position.
Tailor some questions to these skills: {skills_str}.
Format as a numbered markdown list. Be specific and technical where appropriate.
"""
    try:
        return call_gemini("gemini-1.5-flash", prompt)
    except Exception as e:
        return f"Could not generate interview questions: {e}"
