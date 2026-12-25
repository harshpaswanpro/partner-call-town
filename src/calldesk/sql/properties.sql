-- One row per property, split into the months we learn from and the months we check.
CREATE OR REPLACE TABLE properties AS
SELECT
    source_id,
    any_value(country) AS country,
    any_value(kind) AS kind,
    count(*) FILTER (month <= $split) AS learn,
    count(*) FILTER (month > $split) AS later,
    round(avg(score) FILTER (month <= $split), 1) AS score,
    {counts}
FROM reviews
GROUP BY source_id;
