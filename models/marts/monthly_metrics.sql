{{ config(materialized='table') }}

select
    order_month,
    count(*)                               as order_cnt,
    sum(amount)                            as gmv,
    round(sum(amount) / count(*), 2)       as aov,
    count(distinct customer_id)            as active_customers
from {{ ref('stg_orders') }}
group by order_month
