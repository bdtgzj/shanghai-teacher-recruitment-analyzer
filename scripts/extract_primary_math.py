#!/usr/bin/env python3
"""Extract primary-school mathematics recruitment rows from CSV/XLSX/PDF-derived tables.

Usage examples:
  python scripts/extract_primary_math.py input.xlsx -o primary_math.csv
  python scripts/extract_primary_math.py input.csv -o primary_math.csv
  python scripts/extract_primary_math.py extracted_pdf_table.csv -o primary_math.csv

PDF support is best-effort. For reliable PDF extraction, first convert PDF tables to CSV/XLSX
with tools such as camelot, tabula, pdfplumber, or manual export, then run this script.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable

import pandas as pd

PRIMARY_TERMS = ["小学", "小学部", "小学段", "九年一贯制", "义务教育"]
MATH_TERMS = ["数学", "小学数学"]
EXCLUDE_TERMS = ["初中数学", "高中数学", "中学数学", "职校数学", "中职数学"]

COLUMN_ALIASES = {
    "district": ["区域", "区", "行政区"],
    "school": ["招聘单位", "用人单位", "学校", "学校名称", "单位名称", "单位"],
    "position": ["招聘岗位", "岗位名称", "岗位", "学科", "招聘学科", "需求学科", "任教学科"],
    "stage": ["学段", "任教学段", "岗位学段", "招聘学段"],
    "count": ["招聘人数", "人数", "计划数", "需求人数", "招聘计划", "岗位数"],
    "job_type": ["岗位性质", "编制属性", "类别", "人员性质", "备注"],
    "contact": ["联系人", "联系老师", "联系人姓名"],
    "phone": ["联系电话", "电话", "联系方式", "手机", "办公电话"],
    "email": ["邮箱", "电子邮箱", "Email", "E-mail"],
    "note": ["备注", "其他", "说明"],
}


def read_input(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix in [".xlsx", ".xls"]:
        sheets = pd.read_excel(path, sheet_name=None, dtype=str)
        frames = []
        for sheet_name, df in sheets.items():
            df = df.copy()
            df["__sheet"] = sheet_name
            frames.append(df)
        return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    if suffix in [".csv", ".txt"]:
        return pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    raise ValueError(f"Unsupported file type: {suffix}. Convert to CSV/XLSX first.")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename = {}
    clean_columns = {str(c).strip(): c for c in df.columns}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in clean_columns:
                rename[clean_columns[alias]] = canonical
                break
    out = df.rename(columns=rename).copy()
    return out


def row_text(row: pd.Series) -> str:
    return " ".join(str(v) for v in row.dropna().tolist())


def is_primary_math(row: pd.Series) -> tuple[bool, str]:
    text = row_text(row)
    if any(term in text for term in EXCLUDE_TERMS) and "小学数学" not in text:
        return False, "excluded_secondary_math"

    position = str(row.get("position", ""))
    stage = str(row.get("stage", ""))
    school = str(row.get("school", ""))
    note = str(row.get("note", ""))
    combined = " ".join([position, stage, school, note, text])

    has_math = any(term in combined for term in MATH_TERMS)
    if not has_math:
        return False, "no_math"

    if "小学数学" in combined:
        return True, "explicit_primary_math"

    has_primary_context = any(term in combined for term in PRIMARY_TERMS)
    if has_primary_context and "数学" in combined:
        return True, "primary_context_math"

    return False, "math_without_primary_context"


def detect_ambiguous_count(row: pd.Series) -> bool:
    text = row_text(row)
    count = str(row.get("count", ""))
    multi_subject = len(re.findall(r"语文|数学|英语|体育|科学|美术|音乐|信息|道法|心理", text)) >= 2
    return bool(count and multi_subject and "小学数学" in text and not re.search(r"小学数学\D{0,5}\d+|\d+\D{0,5}小学数学", text))


def extract(path: Path) -> pd.DataFrame:
    df = normalize_columns(read_input(path))
    if df.empty:
        return df
    flags = df.apply(is_primary_math, axis=1, result_type="expand")
    flags.columns = ["is_primary_math", "match_reason"]
    out = pd.concat([df, flags], axis=1)
    out = out[out["is_primary_math"]].copy()
    out["count_status"] = out.apply(lambda r: "计划数内统筹/需电话确认" if detect_ambiguous_count(r) else "明确或需按原表确认", axis=1)
    preferred_cols = [
        "district", "school", "position", "stage", "count", "count_status", "job_type",
        "contact", "phone", "email", "note", "match_reason", "__sheet"
    ]
    cols = [c for c in preferred_cols if c in out.columns] + [c for c in out.columns if c not in preferred_cols]
    return out[cols]


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract Shanghai primary-school mathematics teacher recruitment rows.")
    parser.add_argument("input", type=Path, help="Input CSV/XLSX table file")
    parser.add_argument("-o", "--output", type=Path, default=Path("primary_math.csv"), help="Output CSV file")
    args = parser.parse_args()

    result = extract(args.input)
    result.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(result)} rows to {args.output}")


if __name__ == "__main__":
    main()
