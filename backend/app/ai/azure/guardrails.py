from app.ai.azure.client import call_llm_json, ChatModelConfigurationError
from app.ai.azure.prompts import RESUME_GUARDRAIL_PROMPT, JD_GUARDRAIL_PROMPT


def _safe_guardrail_result(
    result: dict, valid_decision: str, warning_title: str, warning_message: str
) -> dict:
    """Fill in any missing/invalid fields so the caller always gets a complete,
    predictable guardrail object regardless of what the LLM returned."""
    decision = result.get("file_type_decision")
    if decision not in (valid_decision, "irrelevant_file_uploaded"):
        decision = "irrelevant_file_uploaded"

    is_valid = decision == valid_decision
    confidence = result.get("confidence")
    if confidence not in ("high", "medium", "low"):
        confidence = "medium"

    return {
        "file_type_decision": decision,
        "confidence": confidence,
        "reason": result.get("reason") or (
            "The document appears valid." if is_valid else "The document does not appear to be valid."
        ),
        "warning_required": False if is_valid else True,
        "warning_type": "none" if is_valid else "error",
        "warning_title": "" if is_valid else (result.get("warning_title") or warning_title),
        "warning_message": "" if is_valid else (result.get("warning_message") or warning_message),
    }


def validate_resume_document(resume_text: str) -> dict:
    """Runs the resume guardrail LLM check. On LLM/config failure, fails open
    (treats the document as a valid resume) so the guardrail never blocks the
    existing flow due to infrastructure issues rather than actual content."""
    try:
        result = call_llm_json(RESUME_GUARDRAIL_PROMPT, resume_text)
    except ChatModelConfigurationError:
        return _safe_guardrail_result({"file_type_decision": "resume"}, "resume", "", "")
    return _safe_guardrail_result(
        result,
        valid_decision="resume",
        warning_title="Invalid Resume Uploaded",
        warning_message=(
            "The uploaded file does not appear to be a valid resume/CV. "
            "Please upload a proper candidate resume document and try again."
        ),
    )


def validate_jd_document(jd_text: str) -> dict:
    """Runs the job description guardrail LLM check. Fails open on LLM/config
    errors for the same reason as validate_resume_document."""
    try:
        result = call_llm_json(JD_GUARDRAIL_PROMPT, jd_text)
    except ChatModelConfigurationError:
        return _safe_guardrail_result({"file_type_decision": "job_description"}, "job_description", "", "")
    return _safe_guardrail_result(
        result,
        valid_decision="job_description",
        warning_title="Invalid Job Description",
        warning_message=(
            "The uploaded content does not appear to be a valid job description. "
            "Please upload or enter a proper job description and try again."
        ),
    )
