"""
services/groq_service.py
--------------------------
Thin, defensive wrapper around the Groq chat-completions API.
Every public function returns a parsed Python dict/str and raises a
GroqServiceError with a friendly message on failure, so UI code never
has to deal with raw exceptions or malformed JSON.
"""

import json
import os
import re

from groq import Groq, APIError, APIConnectionError, APITimeoutError

from prompts import prompt_templates as pt

DEFAULT_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


class GroqServiceError(Exception):
    """Raised for any recoverable Groq failure; message is user-friendly."""


def _client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise GroqServiceError(
            "Groq API key is missing. Add GROQ_API_KEY to your .env file."
        )
    return Groq(api_key=api_key)


def _extract_json(text: str) -> dict:
    """Groq sometimes wraps JSON in prose or code fences — recover it robustly."""
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text.strip(), flags=re.IGNORECASE).strip()
    text = re.sub(r"```$", "", text.strip()).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError as e:
            raise GroqServiceError(f"Could not parse AI response as JSON: {e}")
    raise GroqServiceError("AI response did not contain valid JSON.")


def _chat(system_prompt: str, user_prompt: str, temperature: float = 0.7,
          max_tokens: int = 2000, json_mode: bool = True) -> str:
    client = _client()
    try:
        kwargs = dict(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        completion = client.chat.completions.create(**kwargs)
        return completion.choices[0].message.content
    except APITimeoutError:
        raise GroqServiceError("Groq API timed out. Please try again.")
    except APIConnectionError:
        raise GroqServiceError("Could not connect to Groq. Check your network connection.")
    except APIError as e:
        raise GroqServiceError(f"Groq API error: {getattr(e, 'message', str(e))}")
    except Exception as e:  # noqa: BLE001 - surfaced to the UI as a friendly message
        raise GroqServiceError(f"Unexpected error calling Groq: {e}")


def analyze_requirements(form_data: dict) -> dict:
    raw = _chat(
        pt.REQUIREMENT_ANALYSIS_SYSTEM,
        pt.requirement_analysis_user_prompt(form_data),
        temperature=0.4,
    )
    return _extract_json(raw)


def generate_blueprint_prompt(analysis: dict, form_data: dict) -> str:
    raw = _chat(
        pt.BLUEPRINT_PROMPT_SYSTEM,
        pt.blueprint_prompt_user_prompt(analysis, form_data),
        temperature=0.6,
    )
    data = _extract_json(raw)
    prompt = data.get("blueprint_prompt")
    if not prompt:
        raise GroqServiceError("AI did not return a blueprint prompt.")
    return prompt


def generate_interior_prompts(analysis: dict, form_data: dict) -> dict:
    raw = _chat(
        pt.INTERIOR_PROMPTS_SYSTEM,
        pt.interior_prompts_user_prompt(analysis, form_data),
        temperature=0.7,
        max_tokens=2500,
    )
    data = _extract_json(raw)
    rooms = data.get("rooms")
    if not rooms or not isinstance(rooms, dict):
        raise GroqServiceError("AI did not return interior prompts.")
    return rooms


def generate_design_report(analysis: dict, form_data: dict) -> dict:
    raw = _chat(
        pt.DESIGN_REPORT_SYSTEM,
        pt.design_report_user_prompt(analysis, form_data),
        temperature=0.6,
        max_tokens=3000,
    )
    return _extract_json(raw)


def chat_with_assistant(context: dict, history: list[dict], user_message: str) -> str:
    """history: list of {'role': 'user'|'assistant', 'content': str}"""
    client = _client()
    messages = [{"role": "system", "content": pt.CHAT_ASSISTANT_SYSTEM}]
    messages.append({
        "role": "system",
        "content": f"Project context JSON:\n{json.dumps(context, indent=2)[:4000]}",
    })
    messages.extend(history[-10:])
    messages.append({"role": "user", "content": user_message})
    try:
        completion = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=messages,
            temperature=0.8,
            max_tokens=800,
        )
        return completion.choices[0].message.content
    except (APITimeoutError, APIConnectionError, APIError) as e:
        raise GroqServiceError(f"Chat assistant is unavailable right now: {e}")
