# -*- coding: utf-8 -*-
r"""
src/load.py
作用：把清洗后的数据写进 Postgres 的 staging 层。
关键设计：order_id 是主键，配合 ON CONFLICT DO UPDATE，
        同一份数据跑 10 次表里行数也不变，这就是幂等写入。
"""
import psycopg

from config import DB_CONFIG

DDL_SCHEMA = "CREATE SCHEMA IF NOT EXISTS staging;"

DDL_TABLE = """
CREATE TABLE IF NOT EXISTS staging.orders_clean (
    order_id    text PRIMARY KEY,
    customer_id text,
    order_date  timestamptz NOT NULL,
    order_month text,
    amount      numeric(12, 2) NOT NULL,
    status      text,
    loaded_at   timestamptz DEFAULT now()
);
"""

UPSERT = """
INSERT INTO staging.orders_clean
    (order_id, customer_id, order_date, order_month, amount, status)
VALUES (%s, %s, %s, %s, %s, %s)
ON CONFLICT (order_id) DO UPDATE SET
    customer_id = EXCLUDED.customer_id,
    order_date  = EXCLUDED.order_date,
    order_month = EXCLUDED.order_month,
    amount      = EXCLUDED.amount,
    status      = EXCLUDED.status,
    loaded_at   = now();
"""


def load(df) -> int:
    # pandas 的 Timestamp 和 numpy 数值，psycopg 不认，必须转成原生 Python 类型
    rows = [
        (
            r.order_id,
            r.customer_id,
            r.order_date.to_pydatetime(),
            r.order_month,
            float(r.amount),
            r.status,
        )
        for r in df.itertuples(index=False)
    ]

    # with 块正常结束自动 commit，异常自动 rollback，不会留下半截数据
    with psycopg.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute(DDL_SCHEMA)
            cur.execute(DDL_TABLE)
            cur.executemany(UPSERT, rows)
            cur.execute("SELECT count(*) FROM staging.orders_clean")
            total = cur.fetchone()[0]

    print(f"[load] 本次提交 {len(rows)} 行，表内现有 {total} 行")
    return total
