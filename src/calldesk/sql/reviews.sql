-- One row per review: which topics its "disliked" text mentions. The text itself is dropped here.
CREATE OR REPLACE TABLE reviews AS
WITH raw AS (
    SELECT
        accommodation_id AS source_id,
        accommodation_country AS country,
        accommodation_type AS kind,
        CAST(month AS INTEGER) AS month,
        CAST(review_score AS DOUBLE) AS score,
        lower(replace(replace(replace(coalesce(review_negative, ''), '&#47;', '/'), '&#39;', ''''), '’', '''')) AS words
    FROM read_csv_auto($file, sample_size = -1)
)
SELECT source_id, country, kind, month, score, length(words) > 12 AS has_dislike, {flags}
FROM raw;
