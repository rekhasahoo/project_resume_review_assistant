-- Equivalent to app/repository/dashboard_repository.py's get_dashboard_summary_for_user()
-- One row per job, with candidate_count aggregated via LEFT JOIN.

CREATE VIEW IF NOT EXISTS vw_dashboard AS
SELECT
    j.id            AS job_id,
    j.user_id       AS user_id,
    j.title         AS title,
    j.status        AS status,
    j.created_at    AS created_at,
    COUNT(r.id)     AS candidate_count
FROM jobs j
LEFT JOIN job_descriptions jd ON jd.job_id = j.id
LEFT JOIN resumes r ON r.jd_id = jd.id
GROUP BY j.id;

-- Usage: SELECT * FROM vw_dashboard WHERE user_id = 1 ORDER BY created_at DESC;
