"""AI-powered IELTS analysis tools — requires Azure OpenAI to be configured."""

from typing import Literal

from ..config import settings


def _get_openai_client():
    """Return a configured AsyncAzureOpenAI client, or raise if not configured."""
    if not settings.has_openai:
        raise RuntimeError(
            "Azure OpenAI is not configured. "
            "Set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY in .env"
        )
    from openai import AsyncAzureOpenAI
    return AsyncAzureOpenAI(
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_key=settings.AZURE_OPENAI_KEY,
        api_version=settings.AZURE_OPENAI_API_VERSION,
    )


async def analyze_text(text: str) -> dict:
    """Analyze a text passage for IELTS band level and key features.

    Args:
        text: The English text to analyze (passage, essay, etc.)
    """
    try:
        client = _get_openai_client()
    except RuntimeError as e:
        return {"error": str(e)}

    prompt = f"""Analyze this text for IELTS relevance. Return JSON:
{{
  "estimated_band": 7.0,
  "vocabulary_level": "C1",
  "complexity": "academic|general|simple",
  "key_features": ["feature1", "feature2"],
  "suggestions": ["suggestion1"]
}}

Text:
{text[:2000]}"""

    response = await client.chat.completions.create(
        model=settings.AZURE_OPENAI_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=400,
    )

    import json
    return json.loads(response.choices[0].message.content)


async def generate_questions(
    passage: str,
    question_type: Literal["multiple_choice", "true_false_not_given", "fill_blank"] = "multiple_choice",
    count: int = 4,
) -> dict:
    """Generate IELTS-style practice questions from a passage.

    Args:
        passage: The reading passage to generate questions from.
        question_type: IELTS question format to use.
        count: Number of questions to generate (1–10).
    """
    try:
        client = _get_openai_client()
    except RuntimeError as e:
        return {"error": str(e)}

    count = max(1, min(count, 10))

    prompt = f"""Generate {count} IELTS Reading questions of type '{question_type}' from this passage.
Return JSON:
{{
  "questions": [
    {{
      "id": 1,
      "question": "...",
      "options": ["A. ...", "B. ...", "C. ...", "D. ..."],
      "answer": "A",
      "explanation": "..."
    }}
  ]
}}

Passage:
{passage[:3000]}"""

    response = await client.chat.completions.create(
        model=settings.AZURE_OPENAI_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=800,
    )

    import json
    return json.loads(response.choices[0].message.content)


async def extract_vocabulary(text: str, min_band: float = 6.5, count: int = 8) -> dict:
    """Extract IELTS-relevant vocabulary with definitions and examples.

    Args:
        text: Source text to extract vocabulary from.
        min_band: Minimum IELTS band level for vocabulary (default 6.5).
        count: Number of vocabulary items to return (default 8).
    """
    try:
        client = _get_openai_client()
    except RuntimeError as e:
        return {"error": str(e)}

    prompt = f"""Extract {count} IELTS-relevant vocabulary words (band {min_band}+) from this text.
Return JSON:
{{
  "words": [
    {{
      "word": "...",
      "pos": "noun|verb|adj|adv",
      "definition": "...",
      "example": "...",
      "band": "7",
      "synonyms": ["...", "..."]
    }}
  ]
}}

Text:
{text[:2000]}"""

    response = await client.chat.completions.create(
        model=settings.AZURE_OPENAI_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=800,
    )

    import json
    return json.loads(response.choices[0].message.content)
