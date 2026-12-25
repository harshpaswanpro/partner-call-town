SELECT
    '{topic}' AS topic,
    count(*) AS reviews,
    count(*) FILTER ({topic}) AS mentions,
    round(avg(score) FILTER ({topic}), 2) AS score_with,
    round(avg(score) FILTER (NOT {topic}), 2) AS score_without
FROM reviews
