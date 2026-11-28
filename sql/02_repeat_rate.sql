-- 指标 2：客户分层与复购率
DROP VIEW IF EXISTS mart.repeat_rate;
DROP VIEW IF EXISTS mart.customer_profile;
CREATE VIEW mart.customer_profile AS
SELECT
    customer_id,
    count(*)                                    AS order_cnt,
    sum(amount)                                 AS total_gmv,
    min(order_date)::date                       AS first_order,
    max(order_date)::date                       AS last_order,
    CASE WHEN count(*) >= 2 THEN true ELSE false END AS is_repeat
FROM staging.orders_clean
GROUP BY customer_id;

-- 复购率 = 下过 2 单及以上的客户数 / 总客户数
CREATE VIEW mart.repeat_rate AS
SELECT
    count(*)                                          AS customer_cnt,
    count(*) FILTER (WHERE is_repeat)                 AS repeat_cnt,
    round(count(*) FILTER (WHERE is_repeat)::numeric / count(*), 4) AS repeat_rate
FROM mart.customer_profile;
