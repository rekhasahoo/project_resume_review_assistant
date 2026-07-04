from app.ai.azure.client import call_llm_json
from app.ai.azure.prompts import JD_EXTRACTION_PROMPT


def extract_jd_data(jd_text: str) -> dict:
    return call_llm_json(JD_EXTRACTION_PROMPT, jd_text)