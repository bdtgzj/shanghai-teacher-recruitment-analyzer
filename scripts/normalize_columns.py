#!/usr/bin/env python3
"""Normalize common Chinese teacher recruitment table columns."""

from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd

ALIASES = {
    "区域": ["区域", "区", "行政区"],
    "招聘单位": ["招聘单位", "用人单位", "学校", "学校名称", "单位名称", "单位"],
    "岗位名称": ["招聘岗位", "岗位名称", "岗位", "学科", "招聘学科", "需求学科", "任教学科"],
    "学段": ["学段", "任教学段", "岗位学段", "招聘学段"],
    "招聘人数": ["招聘人数", "人数", "计划数", "需求人数", "招聘计划", "岗位数"],
    "岗位性质": ["岗位性质", "编制属性", "类别", "人员性质"],
    "联系人": ["联系人", "联系老师", "联系人姓名"],
    "联系电话": ["联系电话", "电话", "联系方式", "手机", "办公电话"],
    "邮箱": ["邮箱", "电子邮箱", "Email", "E-mail"],
    "备注": ["备注", "其他", "说明"],
}


def normalize(df: pd.DataFrame) -> pd.DataFrame:
    rename = {}
    for canonical, aliases in ALIASES.items():
        for col in df.columns:
            if str(col).strip() in aliases:
                rename[col] = canonical
                break
    return df.rename(columns=rename)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("normalized.csv"))
    args = parser.parse_args()
    if args.input.suffix.lower() in [".xlsx", ".xls"]:
        df = pd.read_excel(args.input, dtype=str)
    else:
        df = pd.read_csv(args.input, dtype=str, encoding="utf-8-sig")
    normalize(df).to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Wrote {args.output}")

if __name__ == "__main__":
    main()
