# -*- coding: utf-8 -*-
r"""
src/test_conn.py
用途：验证 Python -> Postgres 链路是否打通，并写入几条测试数据。
运行：在 D:\de-practice 下，激活 .venv 后执行  python src\test_conn.py
"""

import psycopg
from datetime import datetime, timezone

# 连接参数，与 docker-compose.yml 里的 environment 一一对应
DB_CONFIG = {
    "host": "localhost",      # 容器端口映射到宿主机 5432
    "port": 5432,
    "dbname": "de_db",
    "user": "de_user",
    "password": "de_pass",
}

# 建表语句：IF NOT EXISTS 保证重复运行不会报错（幂等的第一步）
DDL = """
CREATE TABLE IF NOT EXISTS test (
    id         serial PRIMARY KEY,
    name       text        NOT NULL,
    amount     numeric(10, 2),
    created_at timestamptz DEFAULT now()
);
"""

# 插入语句用占位符 %s，不要把值拼进 SQL 字符串（防注入 + 让驱动处理类型）
INSERT = "INSERT INTO test (name, amount, created_at) VALUES (%s, %s, %s);"

# 本次要写入的三条模拟数据
ROWS = [
    ("order_A", 129.90, datetime(2026, 11, 20, 9, 30, tzinfo=timezone.utc)),
    ("order_B", 88.00, datetime(2026, 11, 21, 14, 5, tzinfo=timezone.utc)),
    ("order_C", 450.50, datetime(2026, 11, 22, 20, 45, tzinfo=timezone.utc)),
]


def main() -> None:
    # with 语句会在结束时自动 commit（成功）或 rollback（异常）
    with psycopg.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            # 1. 建表
            cur.execute(DDL)

            # 2. 批量插入，一条 SQL 发多条数据，比循环单条快得多
            cur.executemany(INSERT, ROWS)

            # 3. 查回最新 5 条，确认数据真的落库了
            cur.execute(
                "SELECT id, name, amount, created_at FROM test ORDER BY id DESC LIMIT 5;"
            )
            rows = cur.fetchall()

            # 4. 统计总行数，验证插入次数
            cur.execute("SELECT count(*) FROM test;")
            total = cur.fetchone()[0]

    print("连接成功，最新 5 条记录：")
    for r in rows:
        print("  ", r)
    print(f"表中共 {total} 行")


if __name__ == "__main__":
    main()
