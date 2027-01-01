#!/usr/bin/env python3
"""blog.8ooc.cn 免费额度数据集 MCP 服务端（stdio，零依赖，单文件）。

把 pricing.json（192 行：主表 156 条免费额度/限时优惠/签到/重置，截至 2027-01-01 可用 105/待复核 25/已失效 26，另 verified_claims 已核实声明 36 条单列，不整体称已核实；CC BY 4.0，逐行官方来源
+核对日期）暴露成 MCP 工具，任何支持 MCP 的 Agent（Claude Code/Codex/Cursor/
本地 agent）挂上就能查「哪家有免费额度、截止哪天」，不用自己解析 JSON。
数据同源：优先读本地仓库 data/pricing.json（站内表格同一数据源），
没有本地仓库时拉公开版 https://blog.8ooc.cn/data/pricing.json（10 分钟缓存）。

工具:
  dataset_meta        数据集版本/条数/授权/字段释义
  search_free_quotas  按关键词/分类/周期/状态搜额度条目
  get_entry           按名称取单条完整记录
  list_expiring       列 N 天内到期的限时条目（到期提醒）

挂载示例（Claude Code / 通用 mcpServers 配置）:
  {"mcpServers": {"blog-8ooc-dataset": {
      "command": "python3", "args": ["/path/to/dataset_mcp.py"]}}}
环境变量 BLOG_PRICING_JSON 可指定本地 pricing.json 路径。
协议: MCP stdio JSON-RPC 2.0（initialize/tools/list/tools/call/ping）。
自测: python3 dataset_mcp.py --self-test
"""
import datetime, json, os, sys, time, urllib.request
from pathlib import Path

PUBLIC_URL = "https://blog.8ooc.cn/data/pricing.json"
LOCAL_CANDIDATES = [
    os.environ.get("BLOG_PRICING_JSON", ""),
    str(Path.home() / "workspace/blog-site1/data/pricing.json"),
    str(Path(__file__).resolve().parent / "pricing.json"),
]
SECTIONS = ["free_quotas", "limited_offers", "expiring_notices",
            "daily_checkin", "daily_reset", "verified_claims"]
_cache = {"at": 0, "data": None, "src": ""}


def load_data():
    if _cache["data"] and time.time() - _cache["at"] < 600:
        return _cache["data"], _cache["src"]
    for p in LOCAL_CANDIDATES:
        if p and Path(p).exists():
            data = json.loads(Path(p).read_text(encoding="utf-8"))
            _cache.update(at=time.time(), data=data, src=f"本地 {p}")
            return data, _cache["src"]
    req = urllib.request.Request(PUBLIC_URL, headers={"User-Agent": "blog-8ooc-dataset-mcp/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.loads(r.read().decode("utf-8"))
    _cache.update(at=time.time(), data=data, src=PUBLIC_URL)
    return data, _cache["src"]


def all_rows(data):
    for sec in SECTIONS:
        for row in data.get(sec, []):
            yield sec, row


def _brief(sec, r):
    return {"section": sec, "name": r.get("name"), "category": r.get("category"),
            "quota": r.get("quota"), "cycle": r.get("cycle"),
            "deadline": r.get("deadline"), "deadline_note": r.get("deadline_note"),
            "status": r.get("status"), "verified_at": r.get("verified_at"),
            "official_url": r.get("official_url"),
            "site_url": ("https://blog.8ooc.cn" + r["site_url"]) if r.get("site_url") else None}


def tool_dataset_meta(_args):
    data, src = load_data()
    m = data.get("meta", {})
    return {"title": m.get("title"), "updated_at": m.get("updated_at"),
            "version": m.get("version"), "counts": m.get("counts"),
            "total_rows": sum(len(data.get(s, [])) for s in SECTIONS),
            "license": m.get("license"), "attribution": m.get("attribution"),
            "source": src, "public_url": PUBLIC_URL,
            "fields": m.get("fields"),
            "note": "数字以各条 verified_at 当日官方口径为准，引用请署名并注明核对日期。"}


def tool_search(args):
    data, _ = load_data()
    q = (args.get("query") or "").lower()
    limit = max(1, min(50, int(args.get("limit") or 20)))
    out = []
    for sec, r in all_rows(data):
        if args.get("section") and sec != args["section"]:
            continue
        if args.get("category") and args["category"] not in (r.get("category") or ""):
            continue
        if args.get("cycle") and args["cycle"] not in (r.get("cycle") or ""):
            continue
        if args.get("status") and args["status"] not in (r.get("status") or ""):
            continue
        hay = " ".join(str(r.get(k) or "") for k in
                       ("name", "category", "quota", "conditions")).lower()
        if q and q not in hay:
            continue
        out.append(_brief(sec, r))
        if len(out) >= limit:
            break
    return {"count": len(out), "results": out,
            "dataset_updated_at": data.get("meta", {}).get("updated_at")}


def tool_get_entry(args):
    data, _ = load_data()
    name = (args.get("name") or "").lower()
    hits = [{"section": sec, **r} for sec, r in all_rows(data)
            if name and name in (r.get("name") or "").lower()]
    return {"count": len(hits), "results": hits[:10]}


def tool_list_expiring(args):
    data, _ = load_data()
    days = max(0, min(365, int(args.get("days") or 7)))
    today = datetime.date.today()
    out = []
    for sec, r in all_rows(data):
        dl = r.get("deadline")
        if not dl:
            continue
        try:
            d = datetime.date.fromisoformat(str(dl)[:10])
        except ValueError:
            continue
        if today <= d <= today + datetime.timedelta(days=days):
            out.append({**_brief(sec, r), "days_left": (d - today).days})
    out.sort(key=lambda x: x["days_left"])
    return {"count": len(out), "within_days": days, "results": out}


TOOLS = [
    {"name": "dataset_meta",
     "description": "blog.8ooc.cn 免费额度数据集元信息：版本、各类条数、授权（CC BY 4.0）、字段释义。查额度前先看数据新鲜度。",
     "inputSchema": {"type": "object", "properties": {}},
     "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
     "fn": tool_dataset_meta},
    {"name": "search_free_quotas",
     "description": "搜 AI 免费额度/限时优惠/签到/每日重置条目（逐行官方来源+核对日期）。query 匹配名称/额度/条件；可按 section/category/cycle/status 过滤。",
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string", "description": "关键词，如 Claude、搜索 API、免费"},
         "section": {"type": "string", "enum": SECTIONS},
         "category": {"type": "string", "description": "如 长期免费/限时活动/签到领取"},
         "cycle": {"type": "string", "description": "如 每天/每月/一次性/长期免费"},
         "status": {"type": "string", "description": "如 有效/限时有效/即将失效"},
         "limit": {"type": "integer", "default": 20, "maximum": 50}}},
     "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
     "fn": tool_search},
    {"name": "get_entry",
     "description": "按平台/活动名称取完整记录（含领取条件、官方链接、人民币折算、核对日期）。",
     "inputSchema": {"type": "object", "properties": {
         "name": {"type": "string"}}, "required": ["name"]},
     "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
     "fn": tool_get_entry},
    {"name": "list_expiring",
     "description": "列 N 天内到期的限时免费/优惠条目，按剩余天数排序，适合到期提醒。",
     "inputSchema": {"type": "object", "properties": {
         "days": {"type": "integer", "default": 7, "maximum": 365}}},
     "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
     "fn": tool_list_expiring},
]


def handle(req):
    method, rid = req.get("method", ""), req.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": req.get("params", {}).get("protocolVersion", "2024-11-05"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "blog-8ooc-dataset", "version": "1.0.0"}}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "tools": [{k: t[k] for k in ("name", "description", "inputSchema", "annotations") if k in t}
                      for t in TOOLS]}}
    if method == "tools/call":
        p = req.get("params", {})
        tool = next((t for t in TOOLS if t["name"] == p.get("name")), None)
        if not tool:
            return {"jsonrpc": "2.0", "id": rid, "error": {
                "code": -32602, "message": f"unknown tool {p.get('name')}"}}
        try:
            result = tool["fn"](p.get("arguments") or {})
            return {"jsonrpc": "2.0", "id": rid, "result": {
                "content": [{"type": "text",
                             "text": json.dumps(result, ensure_ascii=False, indent=1)}],
                "isError": False}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid, "result": {
                "content": [{"type": "text", "text": f"error: {type(e).__name__} {e}"}],
                "isError": True}}
    if rid is None:
        return None  # notification，不回
    return {"jsonrpc": "2.0", "id": rid, "error": {
        "code": -32601, "message": f"method not found {method}"}}


def serve():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            resp = handle(json.loads(line))
        except Exception as e:
            resp = {"jsonrpc": "2.0", "id": None, "error": {
                "code": -32700, "message": f"parse error {e}"}}
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


def self_test():
    meta = tool_dataset_meta({})
    assert meta["total_rows"] > 100, meta
    r = tool_search({"query": "免费", "limit": 5})
    assert r["count"] > 0 and r["results"][0]["verified_at"], r
    name = r["results"][0]["name"]
    g = tool_get_entry({"name": name[:4]})
    assert g["count"] >= 1, g
    e = tool_list_expiring({"days": 365})
    assert all(x["days_left"] >= 0 for x in e["results"])
    # 协议层：initialize/tools/list/tools/call/未知工具
    assert handle({"method": "initialize", "id": 1, "params": {}})["result"]["serverInfo"]
    assert len(handle({"method": "tools/list", "id": 2})["result"]["tools"]) == 4
    call = handle({"method": "tools/call", "id": 3, "params": {
        "name": "search_free_quotas", "arguments": {"query": "API", "limit": 3}}})
    assert not call["result"]["isError"]
    assert handle({"method": "tools/call", "id": 4, "params": {"name": "nope"}})["error"]
    print(f"dataset_mcp self-test ok: {meta['total_rows']}行 src={meta['source']} "
          f"search命中{r['count']} 365天内到期{e['count']} 协议4工具全通")
    return True


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(0 if self_test() else 1)
    serve()
