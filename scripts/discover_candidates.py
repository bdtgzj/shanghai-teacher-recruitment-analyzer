#!/usr/bin/env python3
"""Discover teacher-recruitment candidate links from configured entry HTML.

Run this after configured entry URLs are downloaded and before deciding a
district is unresolved. The helper also repairs the common mojibake shape where
UTF-8 Chinese was decoded as Latin-1 or a Windows code page before matching.
"""

from __future__ import annotations

import argparse
import csv
import html
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urljoin


DEFAULT_TERMS = [
    "教师招聘",
    "招聘教师",
    "公开招聘教师",
    "教育系统",
    "教育局",
    "校园招聘",
    "储备教师",
    "补充招聘",
    "专项招聘",
]


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[dict[str, str]] = []
        self._current: dict[str, str] | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        attr = {k.lower(): v or "" for k, v in attrs}
        self._current = {"href": attr.get("href", ""), "title": attr.get("title", "")}
        self._text = []

    def handle_data(self, data: str) -> None:
        if self._current is not None:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() != "a" or self._current is None:
            return
        item = self._current.copy()
        item["text"] = "".join(self._text)
        self.links.append(item)
        self._current = None
        self._text = []


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def repair_mojibake(value: str) -> str:
    candidates = [value]
    for source_encoding in ("latin1", "cp1252"):
        try:
            candidates.append(value.encode(source_encoding).decode("utf-8"))
        except UnicodeError:
            pass
    def score(text: str) -> tuple[int, int]:
        mojibake_markers = sum(text.count(ch) for ch in "åæçèéäöã")
        replacement_markers = text.count("\ufffd") + text.count("?")
        cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
        return (replacement_markers + mojibake_markers, -cjk_chars)

    return min(candidates, key=score)


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for encoding in ("utf-8", "utf-8-sig", "gb18030"):
        try:
            return repair_mojibake(raw.decode(encoding))
        except UnicodeDecodeError:
            continue
    return repair_mojibake(raw.decode("utf-8", errors="replace"))


def load_alias_years(path: Path | None, district: str, target_year: str) -> list[str]:
    if path is None or not path.exists():
        return []
    text = read_text(path)
    block_match = re.search(rf"^{re.escape(district)}:\s*(.*?)(?=^\S|\Z)", text, flags=re.M | re.S)
    if not block_match:
        return []
    year_match = re.search(
        rf'["\']?{re.escape(target_year)}["\']?:\s*\n((?:\s+-\s+["\']?\d{{4}}["\']?\s*\n?)+)',
        block_match.group(1),
    )
    if not year_match:
        return []
    return re.findall(r"\d{4}", year_match.group(1))


def parse_links(path: Path) -> list[dict[str, str]]:
    parser = LinkParser()
    parser.feed(read_text(path))
    return parser.links


def is_candidate(label: str, district: str, years: set[str]) -> bool:
    if not label:
        return False
    has_year = any(year in label for year in years)
    has_recruitment_term = any(term in label for term in DEFAULT_TERMS)
    district_ok = district in label or "教育系统" in label or "教育局" in label
    is_passed_list = "通过人员名单" in label or "拟录用人员名单" in label
    return has_year and has_recruitment_term and district_ok and not is_passed_list


def discover(
    entry_html: Path,
    district: str,
    target_year: str,
    entry_url: str,
    overrides: Path | None,
) -> list[dict[str, str]]:
    alias_years = load_alias_years(overrides, district, target_year)
    years = {target_year, *alias_years}
    rows: list[dict[str, str]] = []
    for link in parse_links(entry_html):
        label = normalize_space(repair_mojibake(link.get("title") or link.get("text") or ""))
        if not is_candidate(label, district, years):
            continue
        href = link.get("href", "")
        rows.append(
            {
                "district": district,
                "target_year": target_year,
                "alias_years": ";".join(alias_years),
                "entry_file": str(entry_html),
                "entry_url": entry_url,
                "candidate_url": urljoin(entry_url, href),
                "title": label,
                "matched_years": ";".join(year for year in sorted(years) if year in label),
                "status": "candidate_found",
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("entry_html", type=Path)
    parser.add_argument("--district", required=True)
    parser.add_argument("--target-year", required=True)
    parser.add_argument("--entry-url", required=True)
    parser.add_argument("--overrides", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()

    rows = discover(args.entry_html, args.district, args.target_year, args.entry_url, args.overrides)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "district",
        "target_year",
        "alias_years",
        "entry_file",
        "entry_url",
        "candidate_url",
        "title",
        "matched_years",
        "status",
    ]
    with args.output.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} candidates to {args.output}")


if __name__ == "__main__":
    main()
