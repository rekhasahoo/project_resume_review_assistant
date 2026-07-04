

from app.ai.azure.client import call_llm_json
from app.ai.azure.prompts import RESUME_EXTRACTION_PROMPT


def extract_resume_data(resume_text: str) -> dict:
    return call_llm_json(RESUME_EXTRACTION_PROMPT, resume_text)


