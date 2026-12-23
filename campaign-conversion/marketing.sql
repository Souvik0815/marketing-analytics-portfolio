-- One row per assigned user. A nonbuyer contributes zero margin.
WITH outcomes AS (
 SELECT a.id, a.week, a.channel, a.arm, a.contact_cost,
        COUNT(p.id) AS orders, COALESCE(SUM(p.margin),0) AS margin
 FROM assignments a LEFT JOIN purchases p
   ON p.id=a.id AND p.day BETWEEN 0 AND 6
 GROUP BY a.id
)
SELECT week, channel, arm, COUNT(*) AS users, SUM(orders>0) AS buyers,
       SUM(orders) AS orders, SUM(margin-contact_cost) AS net_cents,
       SUM((margin-contact_cost)*(margin-contact_cost)) AS net_squared
FROM outcomes GROUP BY week, channel, arm ORDER BY week, channel, arm;
