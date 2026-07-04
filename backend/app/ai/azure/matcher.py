import json
from app.ai.azure.client import call_llm_json
from app.ai.azure.prompts import MATCH_SCORING_PROMPT, MATCH_SCORING_WITH_EVIDENCE_PROMPT


def match_resume_to_jd(resume_data: dict, jd_data: dict) -> dict:
    user_prompt = (
        "CANDIDATE PROFILE:\n"
        f"{json.dumps(resume_data, indent=2)}\n\n"
        "JOB REQUIREMENTS:\n"
        f"{json.dumps(jd_data, indent=2)}"
    )
    return call_llm_json(MATCH_SCORING_PROMPT, user_prompt)


def match_resume_to_jd_with_evidence(
    resume_data: dict, jd_data: dict, evidence_chunks: list[dict]
) -> dict:
    user_prompt = (
        "CANDIDATE PROFILE:\n"
        f"{json.dumps(resume_data, indent=2)}\n\n"
        "JOB REQUIREMENTS:\n"
        f"{json.dumps(jd_data, indent=2)}\n\n"
        "RETRIEVED RESUME EVIDENCE CHUNKS:\n"
        f"{json.dumps(evidence_chunks, indent=2)}"
    )
    return call_llm_json(MATCH_SCORING_WITH_EVIDENCE_PROMPT, user_prompt)
