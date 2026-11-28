-- 指标 3：月度经营指标
DROP VIEW IF EXISTS mart.monthly_metrics;
CREATE VIEW mart.monthly_metrics AS
SELECT
    order_month,
    count(*)                                            AS order_cnt,
    sum(amount)                                         AS gmv,
    round(sum(amount) / count(*), 2)                    AS aov,
    count(DISTINCT customer_id)                         AS active_customers
FROM staging.orders_clean
GROUP BY order_month
ORDER BY order_month;
