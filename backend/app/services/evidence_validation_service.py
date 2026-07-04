def validate_match_evidence(match_data: dict, retrieved_evidence: list[dict]) -> dict:
    allowed_by_id = {
        item.get("resume_chunk_id"): item
        for item in retrieved_evidence
        if item.get("resume_chunk_id") is not None
    }
    if not allowed_by_id:
        match_data["evidence"] = []
        return match_data

    validated: list[dict] = []
    for item in match_data.get("evidence", []) or []:
        chunk_id = item.get("resume_chunk_id")
        source = allowed_by_id.get(chunk_id)
        if source is None:
            continue

        snippet = (item.get("snippet") or source.get("snippet") or "").strip()
        if not snippet:
            continue

        validated.append(
            {
                "skill": item.get("skill") or source.get("requirement"),
                "resume_chunk_id": chunk_id,
                "snippet": snippet[:900],
                "confidence": item.get("confidence"),
                "requirement": source.get("requirement"),
                "requirement_type": source.get("requirement_type"),
                "similarity": source.get("similarity"),
            }
        )

    if not validated:
        validated = [
            {
                "skill": item.get("requirement"),
                "resume_chunk_id": item.get("resume_chunk_id"),
                "snippet": (item.get("snippet") or "")[:900],
                "confidence": "retrieved",
                "requirement": item.get("requirement"),
                "requirement_type": item.get("requirement_type"),
                "similarity": item.get("similarity"),
            }
            for item in retrieved_evidence
            if item.get("resume_chunk_id") is not None and item.get("snippet")
        ]

    match_data["evidence"] = validated
    return match_data