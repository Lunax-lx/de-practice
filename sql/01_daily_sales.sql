-- 指标 1：每日销售额、订单数、客单价
-- 做成分层结构里的视图：每次查询都基于最新 staging 数据，不用手动刷新
CREATE SCHEMA IF NOT EXISTS mart;

DROP VIEW IF EXISTS mart.daily_sales;
CREATE VIEW mart.daily_sales AS
SELECT
    order_date::date          AS order_day,   -- 只要日期，去掉时分秒
    count(*)                  AS order_cnt,
    sum(amount)               AS gmv,         -- 成交总额
    round(avg(amount), 2)     AS aov          -- 客单价 average order value
FROM staging.orders_clean
GROUP BY order_date::date
ORDER BY order_day;
