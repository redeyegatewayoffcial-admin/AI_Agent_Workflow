"""
Lightweight web search tool.
Tries DuckDuckGo Instant Answer; falls back to an offline stub when network is blocked.
"""

import httpx


async def web_search(params):
    query = (params or {}).get("query") or ""
    if not query:
        return "No query provided."

    try:
        async with httpx.AsyncClient(timeout=6) as client:
            resp = await client.get(
                "https://api.duckduckgo.com/",
                params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
            )
            data = resp.json()
            abstract = data.get("AbstractText") or ""
            related = data.get("RelatedTopics") or []
            snippet = ""
            for item in related:
                if isinstance(item, dict) and item.get("Text"):
                    snippet = item["Text"]
                    break
            summary = abstract or snippet or "No results"
            return f"Search summary: {summary[:400]}"
    except Exception as e:  # pragma: no cover - defensive for offline use
        return f"Search unavailable ({e}); query was: {query}"
