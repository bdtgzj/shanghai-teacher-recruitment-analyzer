# shanghai-teacher-recruitment-analyzer

A reusable skill package for analyzing Shanghai district public-school teacher recruitment announcements, with special focus on primary-school mathematics roles.

## Version

- Version: `0.8.11`
- Updated: `2026-06-16`
- Change note: Entry-only workflow; dynamic-rendered and HTTP-200-but-incomplete configured entries, including Changning and Putuo examples, now use in-app Browser capture before unresolved status.

## Directory Roles

- `SKILL.md`: Main workflow, source rules, extraction rules, merge rules, verification labels, and required output tables.
- `config/district_entry_urls.yaml`: Built-in 16-district official/configured entry URLs. This is the default discovery surface, and every URL in it is treated as authoritative for entry discovery.
- `config/district_search_overrides.yaml`: Narrow district-specific candidate discovery overrides, such as Xuhui `2026 -> 2025` title-year alias. Aliases only open candidates; they do not confirm recruitment year.
- `config/district_sources.yaml`: Source metadata for classifying configured entry URLs; not a fallback search list.
- `scripts/`: Helper scripts for extracting and merging primary math recruitment rows.
- `templates/`: Reusable prompt and report templates.
- `examples/`: Filled sample outputs used as schema references.

## Search Policy

Default runs are entry-only:

1. Load `config/district_entry_urls.yaml`.
2. Inspect all configured entry URLs for the requested district(s). Treat all configured URLs as official/configured entry links regardless of domain.
3. Follow only linked detail pages, visible pagination/API endpoints, original-source links from linked reposts, and attachments.
4. Load `config/district_search_overrides.yaml` if present. By default, do not open previous-year teacher recruitment details. Only configured districts and target years receive title-year aliases.
5. When inspecting entry results, derive the target year from the user's prompt and open broad teacher-recruitment candidate announcements such as `目标年份上海市黄浦区教育系统公开招聘教师公告`; do not require小学数学 to appear in the list title before opening the announcement.
6. For Xuhui target `2026`, also open configured-entry candidates titled with `2025` because `district_search_overrides.yaml` defines `title_year_aliases`. Include such pages in the 2026 report only when正文, attachments, job table, schedule, or recruitment plan confirms the actual recruitment year.
7. Before reporting no candidates from a downloaded entry page, normalize text encoding and repair mojibake. Use `scripts/discover_candidates.py` or equivalent logic; for the Xuhui configured entry, the link `徐汇区教育系统2025学年教师招聘公告` must be extracted and followed.
8. If direct HTTP fetch returns a protection shell, empty HTML, JavaScript-only/dynamic page, HTTP `200` but incomplete/static-fetch-missed list content, or the site detects ordinary automated browsing, use Codex in-app Browser on the same configured URL before marking unresolved. For known dynamic-rendered or browser-visible/static-missed configured entries, this is the default data-capture path, not merely a last resort.
9. Changning's configured recruitment-system entries `https://jszp.chneic.sh.cn/web/job/proclamation` and `https://jszp.chneic.sh.cn/web/job/job-list?Stage=3` are known dynamic-render examples. Putuo's configured column entry `https://www.shpt.gov.cn/zhengwu/jszp-jyjjsgl/index.html` is a known HTTP-200/static-missed example where in-app Browser exposes the official announcement link. Capture rendered DOM, links, screenshots when useful, and visible same-site APIs/network evidence under `data/<YYYY-MM-DD>/search/`.
10. Do not use search engines, broad search, `site:` queries, or unrelated official columns as fallback.
11. If configured entries and required browser capture do not confirm a source, keep an explicit unresolved status.

For multiple entries in one district, merge results only when they refer to the same recruitment by matching batch, title, publication date, announcement URL, system ID, attachment name, or attachment URL. Different batches, school standalone recruitment, reserve-teacher programs, special programs, campus direct recruitment, and supplementary recruitment should each get separate summary rows.

## Required Output

The skill outputs these two tables by default:

1. `一、各区汇总表`
2. `二、小学数学岗位明细`

For both single-district and all-district tasks, the skill also generates local files:

- `reports/<YYYY-MM-DD>/<区名>-teacher-recruitment.md`
- `reports/<YYYY-MM-DD>/<区名>-primary-math-jobs.csv`
- `reports/<YYYY-MM-DD>/shanghai-all-districts-teacher-recruitment.md`
- `reports/<YYYY-MM-DD>/shanghai-all-districts-primary-math-jobs.csv`

Use `examples/example_primary_math_output.csv` as the canonical CSV schema/example.

## Usage Examples

### Full-City Run

```text
使用 shanghai-teacher-recruitment-analyzer 的 reusable_prompt，
目标：目标年份上海各区小学数学教师编制岗位，
范围：全市16区。
```

Expected behavior:

- Load `SKILL.md`, `templates/reusable_prompt.md`, report templates, and `config/district_entry_urls.yaml` from disk.
- Inspect only configured entry URLs.
- Generate:
  - `reports/<YYYY-MM-DD>/shanghai-all-districts-teacher-recruitment.md`
  - `reports/<YYYY-MM-DD>/shanghai-all-districts-primary-math-jobs.csv`

### Single-District Run

```text
使用 shanghai-teacher-recruitment-analyzer 的 reusable_prompt，
目标：目标年份浦东新区小学数学教师编制岗位，
范围：浦东新区。
```

Expected behavior:

- Inspect all configured浦东新区 entry URLs.
- Merge duplicate entries that refer to the same recruitment.
- Separately summarize distinct recruitment units, such as区统一、自主考核、校园直通车.
- Generate:
  - `reports/<YYYY-MM-DD>/浦东新区-teacher-recruitment.md`
  - `reports/<YYYY-MM-DD>/浦东新区-primary-math-jobs.csv`

### Temporary Entry Override

```text
使用 shanghai-teacher-recruitment-analyzer 的 reusable_prompt，
目标：目标年份崇明区小学数学教师编制岗位，
范围：崇明区。
临时入口：https://example.gov.cn/chongming/teacher-target-year.html
```

Expected behavior:

- Treat the supplied URL as an official/configured entry for this run.
- Do not use broad search or `site:` search.
- If the temporary entry and configured entry refer to the same recruitment, merge them.

### Attachment-Focused Review

```text
使用 shanghai-teacher-recruitment-analyzer，
复核 reports/<YYYY-MM-DD>/shanghai-all-districts-primary-math-jobs.csv 中所有“来源附件”，
确认每行都包含本地附件路径。
```

Expected behavior:

- Check that every downloaded attachment row has `来源附件` with filename, sheet/page, official URL when available, and local path.
- Use a path format like:
  `本地附件：D:/tmp/yxd/teacher-recruitment/data/<YYYY-MM-DD>/attachments/<filename>`

### Distinct Recruitment Units

```text
使用 shanghai-teacher-recruitment-analyzer 的 reusable_prompt，
目标：目标年份嘉定区小学数学教师编制岗位，
范围：嘉定区。
不同批次、公开招聘教师、储备教师分别汇总，不要合并。
```

Expected behavior:

- Merge only duplicate entry hits for the same recruitment.
- Keep separate summary rows for first batch, second batch, public teacher recruitment, reserve teacher recruitment, school standalone recruitment, and special programs.
