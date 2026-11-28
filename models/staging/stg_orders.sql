{{ config(materialized='view') }}

select
    order_id,
    customer_id,
    order_date,
    order_month,
    amount,
    status
from {{ source('raw', 'orders_clean') }}
