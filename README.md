# AI Free-Tier Dataset & MCP Server

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-j8c2026-ai-free-tier-dataset-mcp-72ebdacd/badge.svg)](https://www.tensorblock.co/mcp/servers/github-j8c2026-ai-free-tier-dataset-mcp-72ebdacd)

<!-- mcp-name: io.github.j8c2026/ai-free-tier-dataset-mcp -->

[![Blog: AI薅羊毛实测](https://img.shields.io/badge/blog-blog.8ooc.cn-orange)](https://blog.8ooc.cn/)
[![Dataset: CC BY 4.0](https://img.shields.io/badge/dataset-CC%20BY%204.0-blue)](https://creativecommons.org/licenses/by/4.0/)
[![MCP Registry](https://img.shields.io/badge/MCP%20Registry-io.github.j8c2026%2Fai--free--tier--dataset--mcp-purple)](https://registry.modelcontextprotocol.io/v0/servers?search=ai-free-tier-dataset-mcp)
[![GitHub stars](https://img.shields.io/github/stars/j8c2026/ai-free-tier-dataset-mcp?style=social)](https://github.com/j8c2026/ai-free-tier-dataset-mcp/stargazers)
[![Glama MCP score](https://glama.ai/mcp/servers/j8c2026/ai-free-tier-dataset-mcp/badges/score.svg)](https://glama.ai/mcp/servers/j8c2026/ai-free-tier-dataset-mcp)

> 📝 Daily write-ups, verification notes and expiry alerts: **[blog.8ooc.cn](https://blog.8ooc.cn/)**
> (中文实测站「AI薅羊毛实测」) · [Free-quota table](https://blog.8ooc.cn/posts/cheap-api-price-summary/)
> · [Current limited offers](https://blog.8ooc.cn/posts/free-offers-current/)
> · [Changes log](https://blog.8ooc.cn/posts/changes/)
> · [About / contact](https://blog.8ooc.cn/about/)

A CC BY 4.0 dataset of **192 rows** for AI APIs and tools: a 156-row main
table (49 long-term free quotas, 84 limited-time offers, 1 expiring notice,
15 daily check-in and 7 daily-reset credits; as of 2027-01-01, 105 rows are
available, 25 are pending recheck and 26 have expired) plus a separate
36-row `verified_claims` section (34 available, 2 expired) — the 192 total
is **not** claimed as all verified. Every row carries its official source
URL and verification date — plus a zero-dependency MCP
server so Claude Code, Codex, Cursor and other MCP clients can query it
directly. No signup, no API key.

Listed on the [official MCP Registry](https://registry.modelcontextprotocol.io/v0/servers?search=ai-free-tier-dataset-mcp) as `io.github.j8c2026/ai-free-tier-dataset-mcp`.

Canonical, daily-updated source: **https://blog.8ooc.cn/posts/agent-access/**
(中文实测站「AI薅羊毛实测」). This repository is the open-source home of the
dataset snapshot (`pricing.json`) and the MCP server (`dataset_mcp.py`).

## What's in the dataset

Snapshot of 2027-01-01 (`pricing.json`, `meta.counts`):

| Section | Entries | What it covers |
|---|---:|---|
| `free_quotas` | 49 | Long-term free tiers of AI APIs/tools |
| `limited_offers` | 84 | Limited-time offers and trials |
| `expiring_notices` | 1 | Offers about to expire |
| `daily_checkin` | 15 | Daily check-in credits (manual claim) |
| `daily_reset` | 7 | Daily-reset credits (automatic) |
| `verified_claims` | 36 | Separately listed verified claims (not part of the free-tier table) |
| **Total** | **192** | Main table 156 (105 available / 25 pending recheck / 26 expired) + verified claims 36 (34 available / 2 expired), as of 2027-01-01 |

Each row includes: name, category, quota (plain text with amount/count/token
terms), conditions, deadline, official source URL, verification date
(`verified_at`), status, cycle (daily/weekly/monthly/one-time/limited), and a
link to the matching write-up on blog.8ooc.cn. Numbers the provider does not
publish are explicitly marked as unpublished — never filled in from
third-party aggregators.

Raw data without the MCP server:

- JSON: https://blog.8ooc.cn/data/pricing.json
- RSS (full text): https://blog.8ooc.cn/index.xml
- llms.txt index: https://blog.8ooc.cn/llms.txt

## MCP server

`dataset_mcp.py` is a single-file, zero-dependency Python MCP server
(stdio, JSON-RPC 2.0). It reads a local `pricing.json` when present and
otherwise fetches the canonical public copy (10-minute cache), so answers
stay current even from a stale checkout.

### Tools

| Tool | What it does |
|---|---|
| `dataset_meta` | Dataset version, entry counts, license, field definitions |
| `search_free_quotas` | Search entries by keyword, category, cycle or status |
| `get_entry` | Fetch one entry in full by name |
| `list_expiring` | List limited offers expiring within N days |

### Install

Clone and run the single file with any Python 3.10+ (the package is not
published on PyPI yet — checked 2027-01-01 — so there is no `uvx` install
path for now):

```bash
git clone https://github.com/j8c2026/ai-free-tier-dataset-mcp
python3 ai-free-tier-dataset-mcp/dataset_mcp.py --self-test
```

```json
{
  "mcpServers": {
    "ai-free-tier-dataset": {
      "command": "python3",
      "args": ["/path/to/ai-free-tier-dataset-mcp/dataset_mcp.py"]
    }
  }
}
```

Set `BLOG_PRICING_JSON` to point at a local `pricing.json` if you want to
pin a snapshot instead of fetching the canonical copy.

### Example queries for your agent

- "Which AI APIs have a permanent free tier with no credit card?"
- "What free credits reset daily, and how do I claim them?"
- "Which limited offers expire in the next 7 days?"

## Methodology

Numbers are checked against the provider's official pricing or activity
page and stamped with the verification date (`verified_at`); rows that could
not be re-confirmed are labelled pending recheck (`availability: 待复核`)
instead of being presented as verified, and expired rows stay listed as
expired; changes (quota cuts, ended
trials, expired offers) are logged on the
[changes page](https://blog.8ooc.cn/posts/changes/). Only legitimate free
tiers and official activities are listed — no paywall bypass, reverse-proxy
or bulk-registration schemes. Details:
https://blog.8ooc.cn/posts/methodology/

## Changelog

Dataset snapshots and MCP server changes are tracked in
[CHANGELOG.md](CHANGELOG.md) and GitHub Releases; quota changes
(cuts, ended trials, expiries) are logged daily on the blog
[changes page](https://blog.8ooc.cn/posts/changes/). The canonical
dataset at blog.8ooc.cn is updated daily — this repo syncs snapshots
from it, so star/watch this repo for release notifications.

## Keywords / 关键词

**EN:** free AI API, free LLM API, free API credits, no credit card free tier,
permanent free tier, daily reset credits, daily check-in credits, limited-time
AI offers, AI API pricing, LLM pricing dataset, open dataset, MCP server,
Model Context Protocol, AI agents, Claude Code, Codex, Cursor, Gemini API,
DeepSeek, Groq, OpenRouter free models, SiliconFlow, GLM free API, student
discounts, cloud credits, startup credits, free tokens, API quota tracker.

**中文：** 免费 AI API、免费大模型 API、免费额度、免绑卡免费、永久免费档、
每日重置积分、每日签到积分、限时优惠、AI API 价格、LLM 定价数据集、开放数据集、
MCP 服务端、AI Agent 工具、Claude Code 替代、Gemini 免费额度、DeepSeek 价格、
Groq 免费、OpenRouter 免费模型、硅基流动免费模型、智谱 GLM 免费 API、百炼免费额度、
火山引擎免费额度、学生认证优惠、云厂商免费额度、免费 Token、额度到期提醒。

## License

- Code (`dataset_mcp.py`): MIT, see [LICENSE](LICENSE).
- Dataset (`pricing.json`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) —
  free to copy, adapt and use commercially with attribution to
  「AI薅羊毛实测 blog.8ooc.cn」 and the verification date. Provider names and
  trademarks belong to their owners; quotas and prices follow each
  provider's current official pages.

## 中文说明

AI薅羊毛实测（blog.8ooc.cn）维护一份 AI 免费额度数据集：共 192 行——主表 156 条
（长期免费 49、限时优惠 84、即将失效 1、每日签到 15、每日重置 7；截至 2027-01-01
可用 105、待复核 25、已失效 26），另有已核实声明 verified_claims 36 条单列
（可用 34、已失效 2），不把 192 整体称已核实。逐行标注官方来源链接与核对日期，官方未公布
的数字明确标注、不编造。数据集以 pricing.json 形式按 CC BY 4.0 开放（署名即可
商用），并提供零依赖 MCP 服务端，Agent 可直接查询额度与即将到期的活动；另有
RSS 全文与 llms.txt 供订阅和机器读取。无需注册、无需 API Key。最新版以
https://blog.8ooc.cn/posts/agent-access/ 为准，本仓库为数据集快照与 MCP 服务端
的开源主页。
