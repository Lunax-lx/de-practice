# -*- coding: utf-8 -*-
r"""
src/transform.py
作用：把脏数据洗干净。每条规则单独打印丢弃行数，
      跑完能清楚回答"读进来几条、因为什么原因丢几条、剩几条"。
"""
import pandas as pd


def transform(df: pd.DataFrame) -> pd.DataFrame:
    print(f"[transform] 输入 {len(df)} 行")
    df = df.copy()

    # 规则 1：金额必须能转成数字。"N/A"、空值、乱码都转成 NaN 后剔除
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    before = len(df)
    df = df[df["amount"].notna()]
    print(f"[transform] 金额无法解析，丢弃 {before - len(df)} 行")

    # 规则 2：日期必须可解析。format="mixed" 同时兼容 2026-11-20 和 2026/11/20
    df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
    before = len(df)
    df = df[df["order_date"].notna()]
    print(f"[transform] 日期无法解析，丢弃 {before - len(df)} 行")

    # 规则 3：金额小于等于 0 的不是有效销售额（退款单、测试单）
    before = len(df)
    df = df[df["amount"] > 0]
    print(f"[transform] 金额<=0，丢弃 {before - len(df)} 行")

    # 规则 4：同一订单号只保留最新一条（先按日期排序，再取最后一条）
    before = len(df)
    df = df.sort_values("order_date").drop_duplicates(subset="order_id", keep="last")
    print(f"[transform] 重复订单，丢弃 {before - len(df)} 行")

    # 派生列：订单所属月份，后面算月度指标要用
    df["order_month"] = df["order_date"].dt.strftime("%Y-%m")

    # 固定字段顺序，写库时按位置取值不会错位
    df = df[["order_id", "customer_id", "order_date", "order_month", "amount", "status"]]

    print(f"[transform] 输出 {len(df)} 行")
    return df
