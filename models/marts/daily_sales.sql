{{ config(materialized='table') }}

select
    order_date::date       as order_day,
    count(*)               as order_cnt,
    sum(amount)            as gmv,
    round(avg(amount), 2)  as aov
from {{ ref('stg_orders') }}
group by order_date::date
