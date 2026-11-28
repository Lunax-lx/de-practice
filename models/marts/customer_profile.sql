{{ config(materialized='table') }}

select
    customer_id,
    count(*)                                          as order_cnt,
    sum(amount)                                       as total_gmv,
    min(order_date)::date                             as first_order,
    max(order_date)::date                             as last_order,
    case when count(*) >= 2 then true else false end  as is_repeat
from {{ ref('stg_orders') }}
group by customer_id
