-- Count each assigned user once, including those with no purchase.
WITH outcomes AS (
  SELECT a.user_id, a.variant,
         EXISTS (
           SELECT 1 FROM purchases AS p
           WHERE p.user_id = a.user_id
             AND p.day_after_assignment >= 0
             AND p.day_after_assignment < 7
         ) AS converted
  FROM assignments AS a
)
SELECT variant, COUNT(*) AS assigned, SUM(converted) AS converted
FROM outcomes GROUP BY variant ORDER BY variant;
