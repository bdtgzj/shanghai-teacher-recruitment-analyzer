---
name: shanghai-teacher-recruitment-analyzer
description: Analyze Shanghai district public teacher recruitment announcements and official attachments, especially primary-school mathematics jobs. Use when Codex needs to search, verify, compare, extract, or report Shanghai district teacher recruitment data, official announcement URLs, confirmed primary math counts, verification status, eligibility requirements, non-Shanghai hukou rules, recruitment schedules, contacts, and source attachments in the required Chinese table format.
---

# Shanghai Teacher Recruitment Analyzer

## Version

- Version: `0.8.11`
- Updated: `2026-06-16`
- Change note: Treat HTTP-200 but incomplete/static-fetch-missed configured entries, such as Putuo-style column pages, as in-app Browser capture targets before marking unresolved.

When using this skill, load this file and the live templates from disk. If the user asks for `reusable_prompt`, also load `templates/reusable_prompt.md` before answering or generating artifacts.

## Core Rule

Use the latest official announcement and official attachments as the source of truth. Every URL explicitly configured in `config/district_entry_urls.yaml` is an official/configured authoritative entry URL for this skill, regardless of its domain. Pages reached after opening a configured entry URL can still be classified by content; third-party repost pages outside the configured entry list are clues only.

Do not use broad/general search engines in the default workflow. The built-in district entry URLs are the search surface and must be treated as official/configured entry links. Only inspect configured entry URLs, pages linked from those entry URLs, original-source links found inside linked reposts, and attachments linked from those pages. If configured entries do not expose a verifiable source, mark the district with a precise unresolved status instead of expanding to general web search.

## Built-In Entry URL Config

Use `config/district_entry_urls.yaml` for Shanghai's 16 districts. It contains the district entry URLs supplied by the user and is part of this skill's execution contract. All URLs in that file are treated as official/configured authoritative entry links, including entries whose domain is not a government or education-bureau domain.

Use `config/district_sources.yaml` only as domain/source metadata for classifying or explaining a configured entry URL. Do not use it to discover extra sites or run fallback searches.

Use `config/district_search_overrides.yaml` only for district-specific candidate discovery compatibility. Currently, it may define `title_year_aliases` such as `徐汇区: "2026" -> ["2025"]`. These aliases only expand which teacher-recruitment announcement titles should be opened from the configured entry page; they do not confirm the recruitment year.

If the user supplies replacement or additional entry URLs, treat them as a temporary override or supplement for the named district, but keep the same entry-only workflow.

## File Output Requirements

For both single-district and all-district tasks, always create local report files in addition to answering in chat.

- Output directory: `reports/<YYYY-MM-DD>/`
- Single-district Markdown report: `reports/<YYYY-MM-DD>/<district>-teacher-recruitment.md`
- Single-district CSV table: `reports/<YYYY-MM-DD>/<district>-primary-math-jobs.csv`
- All-district Markdown report: `reports/<YYYY-MM-DD>/shanghai-all-districts-teacher-recruitment.md`
- All-district CSV table: `reports/<YYYY-MM-DD>/shanghai-all-districts-primary-math-jobs.csv`

The Markdown report must contain these two sections:

1. `一、各区汇总表`
2. `二、小学数学岗位明细`

The CSV file must contain the `二、小学数学岗位明细` table using the exact detail columns below. Use UTF-8 with BOM (`utf-8-sig`) for CSV when possible.

Use `examples/example_primary_math_output.csv` as the canonical CSV schema/example. Do not maintain duplicate blank CSV templates unless the schema changes.

## Required Output Template

## 一、各区汇总表

| 区域 | 招聘批次/发布日期 | 公告网址 | 小学数学确认人数 | 核验状态 | 备注 |
|---|---|---|---:|---|---|
|  |  |  |  |  |  |

## 二、小学数学岗位明细

| 区域 | 招聘批次/发布日期 | 公告网址 | 学校 | 岗位性质 | 招聘人数（小学数学） | 招聘对象 | 最低学历 | 最低学位 | 专业要求 | 教师从业资格要求 | 外省市/非沪籍要求 | 政治面貌 | 其他条件 | 招聘流程 | 招聘安排 | 联系人 | 电话 | 邮箱 | 核验状态 | 来源附件 | 备注 |
|---|---|---|---|---|---:|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

## Entry-Only Workflow

For every new analysis request:

1. Confirm the requested scope: all 16 Shanghai districts unless the user narrows the scope.
2. Load `config/district_entry_urls.yaml`.
3. Load `config/district_search_overrides.yaml` if present. Apply overrides only to the configured district and target year. Do not infer previous-year matching for districts or years that are not explicitly configured.
4. For each district, inspect every configured `entry_urls` value. Multiple URLs for the same district must all be checked.
5. Classify each configured entry URL as `official/configured entry URL` plus a page type:
   - `official announcement page`
   - `official recruitment system`
   - `official list/column page`
   - `official search results page`
   - `configured repost/search entry`
   - `inaccessible or requires browser/manual interaction`
6. From each entry URL, follow only:
   - detail pages linked from the entry page or recruitment system,
   - pagination links or visible API endpoints discoverable from the entry page,
   - original-source links found in linked repost pages,
   - attachment URLs linked from the above pages.
7. Within configured entry pages, treat broad teacher-recruitment announcement titles as candidate hits even when the title does not contain `小学数学`. Use the target year or recruitment year stated in the user's prompt, not a hard-coded year. If `district_search_overrides.yaml` defines `title_year_aliases` for the current district and target year, also open teacher-recruitment candidates whose title contains an alias year. Examples include `目标年份上海市黄浦区教育系统公开招聘教师公告`, `上海市xx区教育系统公开招聘教师公告`, `xx区教育系统教师招聘公告`, `xx区教育局公开招聘教师`, `第一批/第二批教师招聘`, and `校园招聘/公开招聘/储备教师` announcements. Open those candidate announcements and inspect their正文 and attachments for小学数学.
   - Before marking an entry page as having no candidates, normalize decoded text and repair common mojibake where UTF-8 Chinese appears as Latin-1/Windows text, for example `å¾æ±åºæè²ç³»ç»2025å­¦å¹´æå¸æèå¬å`.
   - Use `scripts/discover_candidates.py` or equivalent logic to save candidate-link evidence under `data/<YYYY-MM-DD>/search/`. For Xuhui target `2026`, the configured entry page link titled `徐汇区教育系统2025学年教师招聘公告` must be extracted as a candidate and followed before Xuhui can be reported unresolved.
8. Do not require `小学数学` to appear in a list-page title or search-result snippet before opening a teacher-recruitment candidate. First identify district教育系统/教育局/学校教师招聘 announcements, then confirm小学数学 only from the announcement text or official attachments.
9. Do not run general web search, search-engine queries, or `site:` search as a fallback. Do not browse unrelated official columns outside the configured entry URLs.
10. Confirm announcement date, batch, source authority, actual recruitment year, and whether several entry URLs refer to the same recruitment.
11. Download and analyze attachments whenever school names, job counts, contacts, or detailed requirements are in attachments.
12. Save search evidence for each district under `data/<YYYY-MM-DD>/search/`: configured entry URLs, inspected URLs, entry classifications, title-year aliases applied, followed original links, attachment URLs, download status, merge decisions, rejected non-configured third-party clues, and final reason.
13. If a configured entry URL returns a防护脚本空壳, blank/near-empty HTML, JavaScript-only page, encoded challenge page, missing list content, a dynamic search page whose direct HTML does not expose results, or HTTP status is `200` but the downloaded/static HTML is only a column shell, stale/incomplete list, mojibake-only text, or otherwise missing links/content that a normal browser may render, use the in-app Browser dynamic-render capture workflow before marking it unresolved. This also applies when the site recognizes an ordinary automated browser and returns unusable content. This is allowed by default for configured entries and pages reached from configured entries.
14. If the configured entries and required browser fallback are exhausted and no verifiable source is found, stop and record a precise unresolved status. Do not expand to unconfigured websites or search engines.

## Candidate Announcement Detection

When inspecting list pages, search-result pages, recruitment systems, or configured repost/search entries, use two stages:

1. Candidate announcement discovery: first derive the target year or recruitment year from the user's prompt, then open links whose title or surrounding text indicates a matching district teacher recruitment announcement, even if the subject is broad and does not name小学数学. Match titles containing combinations such as target year, district name, `教育系统`, `教育局`, `公开招聘教师`, `招聘教师`, `教师招聘`, `校园招聘`, `储备教师`, `第一批`, `第二批`, `补充招聘`, or `专项招聘`.
2. District-specific title-year aliases: by default, do not open previous-year teacher recruitment announcements solely because they are close in time. Only when `config/district_search_overrides.yaml` configures `title_year_aliases` for the current district and target year should alias years be added to candidate-title matching. For example, for `徐汇区` target `2026`, also open matching teacher-recruitment titles containing `2025` because the configured alias is `"2026": ["2025"]`.
3. Alias years are discovery-only. A `2025`-titled candidate can be included in a `2026` report only if the announcement正文, official attachments, job table, recruitment plan, registration schedule, or other official content clearly confirms the actual recruitment year is `2026`. If the actual recruitment year cannot be confirmed, mark `需人工核验` or `未检索到目标年份公告`; do not guess.
4. Primary-math extraction: after opening the candidate announcement, inspect the正文 and all official attachments to determine whether小学数学 appears and whether the count is confirmed.

Do not discard a candidate only because the list title is broad, for example `目标年份上海市黄浦区教育系统公开招聘教师公告`. Such pages are often the canonical announcement and the小学数学 rows may exist only in an attachment.

For Xuhui-style year mismatch, preserve the distinction in output. Example `招聘批次/发布日期`: `2026招聘年度，公告标题为2025年，发布日期 YYYY-MM-DD`. In `备注`, state `标题年份为2025，按正文/附件确认为2026招聘年度`.

## Browser Dynamic-Render Capture

Use this workflow only for configured entry URLs or pages reached from configured entry URLs. Do not use it as permission to broaden the search surface. When a configured page is known or detected to be dynamic-rendered, or when direct/static capture returns HTTP `200` but misses the user-visible announcement list or detail links, in-app Browser capture is not an optional last resort; it is the normal next step for data capture.

Trigger the in-app Browser capture when direct HTTP fetch, headless browser, or ordinary automated browser evidence indicates one of these states:

- HTTP status such as `403`, `412`, or repeated redirects caused by site protection.
- HTML contains mostly obfuscated JavaScript, encoded `meta content`, challenge scripts, or functions such as `_$...`, with no normal公告列表, no article links, and no candidate text.
- HTML is blank or near-empty, or a dynamic recruitment/search page loads data only after JavaScript execution.
- HTTP `200` static capture succeeds but the saved HTML/text is a shell, stale list, incomplete list, encoding-damaged page, or lacks candidate links that are expected from the visible栏目/list page. Putuo's configured entry `https://www.shpt.gov.cn/zhengwu/jszp-jyjjsgl/index.html` is a known example: static capture can miss the rendered `关于普陀区教育系统2026年公开招聘教师的公告`, while in-app Browser exposes the official detail link and attachment.
- The site appears to detect automation and returns an empty body, protection shell, blocked/challenge page, or content materially different from what a user can see in a normal browser.
- The configured entry is a recruitment system whose route, filters, or job/proclamation results are populated after JavaScript execution. Changning's configured entries `https://jszp.chneic.sh.cn/web/job/proclamation` and `https://jszp.chneic.sh.cn/web/job/job-list?Stage=3` are known examples: use in-app Browser to capture rendered job/proclamation data, links, and visible same-site APIs.

Capture steps:

1. Prefer Codex's Browser plugin / in-app Browser over generic Playwright, headless Chrome, or ad hoc browser automation. The in-app Browser is the default capture method when a configured entry is dynamic-rendered, blocks HTTP fetches, or recognizes ordinary automated browsers.
2. Before navigating, respect Browser Use security policy. If the Browser tool reports a domain as denied/blocked/disallowed, do not bypass it. Check the current Browser permission state, ask the user to clear the deny or allow the site, and record the blocker. A known local place to inspect is `C:/Users/<user>/.codex/browser/sessions/<thread-id>.toml` plus `C:/Users/<user>/.codex/browser/config.toml`.
3. Open the same configured URL in the in-app Browser. Do not switch to search engines or unrelated pages.
4. Wait for page load and any visible list/search result area to render. If the site requires normal user interaction such as clicking a search button, selecting a stage/filter, pagination, tab, or disclosure control already present on the configured page, perform that interaction.
5. Extract the rendered DOM text and links. Search the rendered result for target year plus any district-configured title-year aliases, then `教育系统`, `教育局`, `公开招聘教师`, `招聘教师`, `教师招聘`, `储备教师`, `第一批`, `第二批`, `补充招聘`, and小学数学 candidate terms.
6. For candidate announcement detail pages and official attachments reached from the rendered entry page, continue in the same entry-only workflow. Download and analyze attachments when possible.
7. Observe browser network requests when possible. If a stable same-site JSON/list API is visible from the configured page, record that endpoint, request method, query/body parameters, and response sample path. Use that endpoint only inside the same configured entry workflow.
8. Save evidence under `data/<YYYY-MM-DD>/search/`: browser URL, screenshot path if captured, rendered DOM/text path, extracted candidate links, relevant same-site API endpoints, Browser permission state or policy errors, and final reason.
9. If in-app Browser rendering still produces no usable list or requires login/captcha/non-public access, do not attempt to bypass it. Mark the district as `需浏览器核验` or `需人工核验` with the exact blocker.

## Same-Recruitment Merge Rules

When multiple entry URLs for one district produce overlapping results:

1. Treat pages as the same recruitment when they share the same district, batch label, publication date, title, recruitment system ID, announcement URL, attachment filename, or attachment URL.
2. Merge same-recruitment evidence into one district result instead of creating duplicate summary rows.
3. Prefer the official announcement page as the canonical `公告网址`. Keep alternate entry URLs and mirrored/repost URLs in evidence or notes.
4. Combine attachments from all matching entry URLs before extracting counts. If one entry exposes the announcement and another exposes the岗位表 or contact sheet, merge them as one source chain.
5. When same-recruitment pages disagree, prefer official attachments over announcement prose, announcement prose over third-party repost text, and newer official revisions over older copies. Record the conflict in `备注`.
6. Do not merge distinct recruitment units. Different batches, school standalone recruitment, special programs, reserve-teacher programs, campus direct recruitment, supplementary recruitment, or different announcement titles must each have their own summary row and detail rows.
7. The summary table may contain multiple rows for the same district when those rows represent distinct recruitment units. Count each unit separately and identify the unit clearly in `招聘批次/发布日期` and `备注`.
8. Only label an older batch as `参考` when the user explicitly asks for latest-batch-only output. Otherwise, separately summarize every distinct recruitment unit found through the configured entries.

## Attachment Rules

After finding a candidate announcement:

1. Extract every link to `.xlsx`, `.xls`, `.csv`, `.pdf`, `.doc`, `.docx`, `.zip`, `.rar`, and HTML attachment pages.
2. Resolve relative URLs against the announcement page.
3. Check link text and surrounding text for `附件`, `岗位`, `岗位表`, `简章`, `需求`, `咨询电话`, `联系方式`, `时间安排`, `报名方式`.
4. If an attachment link is generated by JavaScript or a download endpoint, inspect page HTML for IDs, file paths, encoded URLs, or visible API requests before giving up.
5. Prefer Excel/CSV over PDF/Word for counts; still keep all official attachments as source evidence.
6. In every detail-row `来源附件` cell, include the source filename plus sheet/page and the local downloaded attachment path when a local file exists. Use a stable absolute or workspace-rooted path such as `本地附件：D:/tmp/yxd/teacher-recruitment/data/<YYYY-MM-DD>/attachments/<filename>`.
7. Record attachment failure precisely: inaccessible URL, unsupported file, parse error, image-only PDF, password-protected archive, or missing link.

## Primary Math Extraction Rules

Count as a primary-math match only when the context confirms primary school:

- `小学数学`
- `小学部数学`
- `九年一贯制小学数学`
- `义务教育小学数学`
- `小学段数学`
- English wording like `primary school math teacher` when the stage is clearly primary school.

Do not count unless primary school is confirmed:

- `初中数学`
- `高中数学`
- `中学数学`
- `数学教师` without stage
- `小学科学`
- `小学信息科技`

If a row lists a pooled total across multiple subjects, do not assign the total to小学数学. Use `计划数内统筹`, set `核验状态` to `计划数内统筹`, and explain that the exact小学数学人数 cannot be confirmed without phone/manual verification.

## Field Rules

For `各区汇总表`:

- `区域`: district name.
- `招聘批次/发布日期`: recruitment unit plus exact publication date, such as `第二批，目标年份-03-18`, `某学校单独招聘，目标年份-04-02`, or `储备教师第二批，目标年份-03-09`.
- `公告网址`: canonical official announcement URL when confirmed. If no canonical announcement page is confirmed, write the actual configured entry URL(s) checked for that district, separated by spaces when there are multiple URLs. Do not write only a path to `district_entry_urls.yaml` in report table cells.
- `小学数学确认人数`: sum only confirmed小学数学 counts in official announcement text or official attachments. Use `需人工核验` when counts are not confirmed.
- `核验状态`: use a standard label below.
- `备注`: state major uncertainty, inaccessible attachments, missing contacts, duplicate-entry merge decisions, or why the count cannot be confirmed.

For `小学数学岗位明细`, keep wording close to the source. If a field is not available, write `未注明`, `需电话确认`, or a more specific unresolved status. Do not guess.

## Standard Verification Labels

Use these labels consistently:

- `已核验`
- `部分核验`
- `未检索到目标年份公告`
- `找到公告但附件未下载`
- `找到附件但无法解析`
- `找到岗位表但无小学数学`
- `未见小学数学`
- `计划数内统筹`
- `附件未解析`
- `需浏览器核验`
- `需人工核验`
- `转载待核验`

## Search Evidence Requirements

For each district in an all-district report, keep enough evidence to explain the result:

- configured entry URLs checked
- entry URL classifications
- inspected detail URLs
- followed official original-source URLs from reposts
- latest official announcement URL, or why none was confirmed
- attachment URLs and local filenames, or why attachments were unavailable
- same-recruitment merge decisions
- rejected third-party clues when they influenced the search
- final verification status and reason

## Shanghai District Coverage

When the user asks for 上海各区 or 全市, cover these 16 districts:

浦东新区、黄浦区、徐汇区、长宁区、静安区、普陀区、虹口区、杨浦区、闵行区、宝山区、嘉定区、金山区、松江区、青浦区、奉贤区、崇明区。

## Output Discipline

- Prefer official attachments and exact counts over narrative summaries.
- Preserve explicit uncertainty instead of guessing.
- If an announcement has attachments, download and analyze them by default.
- `来源附件` must be directly useful for review: include filename, sheet/page, official URL when available, and local attachment path when downloaded.
- If a source is blocked, JavaScript-rendered, or requires manual interaction, record that exact state.
- In the final response, include clickable paths to generated `.md` and `.csv` artifacts.
