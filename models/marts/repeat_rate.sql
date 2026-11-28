{{ config(materialized='table') }}

select
    count(*)                                                          as customer_cnt,
    count(*) filter (where is_repeat)                                 as repeat_cnt,
    round(count(*) filter (where is_repeat)::numeric / count(*), 4)   as repeat_rate
from {{ ref('customer_profile') }}
