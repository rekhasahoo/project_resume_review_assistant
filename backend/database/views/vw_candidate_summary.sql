-- One row per resume, joined with its match result and parent job.
-- Equivalent to app/repository/resume_repository.py's get_resumes_for_jd()

CREATE VIEW IF NOT EXISTS vw_candidate_summary AS
SELECT
    r.id                    AS resume_id,
    r.jd_id                 AS jd_id,
    j.id                    AS job_id,
    j.title                 AS job_title,
    r.candidate_name        AS candidate_name,
    r.candidate_email       AS candidate_email,
    mr.match_score          AS match_score,
    mr.recommendation       AS recommendation,
    mr.experience_fit       AS experience_fit,
    mr.summary              AS summary,
    mr.matched_skills       AS matched_skills,
    mr.missing_skills       AS missing_skills,
    r.created_at            AS uploaded_at
FROM resumes r
JOIN match_results mr ON mr.resume_id = r.id
JOIN job_descriptions jd ON jd.id = r.jd_id
JOIN jobs j ON j.id = jd.job_id;

-- Usage: SELECT * FROM vw_candidate_summary WHERE job_id = 1 ORDER BY match_score DESC;
