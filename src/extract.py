# -*- coding: utf-8 -*-
r"""
src/extract.py
作用：只负责把原始文件读进内存，不做任何判断和类型转换。
脏数据原样保留，这样出问题能追溯到源文件，而不是在读取环节被悄悄改掉。
"""
import pandas as pd

from config import RAW_CSV


def extract() -> pd.DataFrame:
    # dtype=str：所有列先按文本读，避免 pandas 自作主张把 "001" 变成 1
    # keep_default_na=False：空值保持空字符串，不自动变成 NaN
    df = pd.read_csv(RAW_CSV, dtype=str, keep_default_na=False)
    print(f"[extract] 读到 {len(df)} 行，列：{list(df.columns)}")
    return df
