# -*- coding: utf-8 -*-
r"""
src/run_pipeline.py
作用：把 extract -> transform -> load 串成一条管道，并记一行运行日志。
以后定时运行、换数据源，都只改这个入口文件的上游，不破坏结构。
"""
from datetime import datetime

from config import OUTPUT_DIR
from extract import extract
from transform import transform
from load import load


def main() -> None:
    started = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"===== 管道开始 {started} =====")

    df = extract()
    df = transform(df)
    total = load(df)

    print(f"===== 管道结束，表内共 {total} 行 =====")

    # 留一份运行日志，排查"上次跑成功了吗"时有据可查
    OUTPUT_DIR.mkdir(exist_ok=True)
    with (OUTPUT_DIR / "pipeline.log").open("a", encoding="utf-8") as f:
        f.write(f"{started} ok loaded={len(df)} total={total}\n")


if __name__ == "__main__":
    main()
