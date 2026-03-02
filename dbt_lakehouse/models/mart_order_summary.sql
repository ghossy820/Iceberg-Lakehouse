{{ config(
    materialized='table'
) }}

WITH raw_orders AS (
    SELECT * FROM iceberg_scan('s3://warehouse/ecommerce/orders')
),

aggregated_orders AS (
    SELECT 
        status,
        COUNT(order_id) as total_orders,
        MIN(created_at) as first_order_time,
        MAX(created_at) as last_order_time
    FROM raw_orders
    GROUP BY status
)

SELECT * FROM aggregated_orders