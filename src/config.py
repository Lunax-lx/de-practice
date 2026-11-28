# -*- coding: utf-8 -*-
r"""
src/config.py
作用：全项目只在这一处写数据库地址、端口、密码和文件路径。
换机器或改密码时只改这里，其它文件不用动。
"""
from pathlib import Path

# 项目根目录 = src 的上一级，也就是 D:\de-practice
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"

RAW_CSV = DATA_DIR / "orders_raw.csv"

# 必须与 docker-compose.yml 里的 environment 完全对应
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "de_db",
    "user": "de_user",
    "password": "de_pass",
}
