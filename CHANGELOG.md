# Changelog

<!-- 用途：数据集仓版本日志，GitHub Release 引用本文件对应段落 -->
<!-- 输入：blog.8ooc.cn pricing.json 每日同步；输出：Release 说明与 README 变更入口 -->
<!-- 谁调用：维护者手动发 Release 时复制；怎么停：删文件即可，不影响数据集与 MCP 服务 -->

All notable changes to the dataset snapshot and MCP server.
Daily quota changes are logged at https://blog.8ooc.cn/posts/changes/ .

## Unreleased

- Dataset snapshot sync to 2027-01-01 version: 192 rows total — main table
  156 (49 long-term free quotas, 84 limited offers, 1 expiring notice,
  15 daily check-in, 7 daily-reset; 105 available, 25 pending recheck,
  26 expired) plus `verified_claims` 36 listed separately (34 available,
  2 expired). The 192 total is not claimed as all verified. Up from
  136 on 2026-12-31. Rows whose deadline passed before 2027-01-01 are
  now marked ended/expired (kept, not deleted).
- README install path corrected: the package is not on PyPI yet
  (404 checked 2027-01-01), so the `uvx` instructions were removed;
  clone + `python3 dataset_mcp.py` is the working path.
- New fields: `access_tier` / `card_required` (no-card vs card-required
  vs student-verification tiers, added 2026-12-31) and `recheck_by`
  (next verification date per entry).
- README: blog links and badges (blog, CC BY 4.0, MCP Registry, Glama).

## 1.0.0 — 2026-12-31

- First public release: 123 entries (free quotas, limited-time offers,
  daily check-in and daily-reset credits (snapshot 2026-12-29),
  every row with official source URL and verification date.
- Zero-dependency single-file MCP server (`dataset_mcp.py`) with
  `dataset_meta`, `search_free_quotas`, `get_entry`, `list_expiring`.
- Published on the official MCP Registry as
  `io.github.j8c2026/ai-free-tier-dataset-mcp`; dataset CC BY 4.0,
  code MIT. Canonical daily-updated source: https://blog.8ooc.cn/
