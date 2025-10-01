import os
from typing import Any, Dict, List

try:
    from tavily import TavilyClient  # type: ignore
except Exception:
    TavilyClient = None  # type: ignore


def web_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """Search the web via Tavily and return a list of {file,page,text,url} dicts compatible with synthesis.
    If no API key or client missing, return empty list.
    """
    api_key = os.getenv("TAVILY_API_KEY", "").strip()
    if not api_key or TavilyClient is None:
        return []
    try:
        client = TavilyClient(api_key=api_key)
        resp = client.search(
            query=query,
            search_depth="basic",
            max_results=max_results,
            include_domains=None,  # later: restrict if needed
        )
        results = []
        for r in resp.get("results", [])[:max_results]:
            url = r.get("url", "")
            title = r.get("title", "") or url
            content = r.get("content", "") or ""
            # Map to our common schema used by synthesis
            results.append({
                "file": title,
                "page": 0,
                "text": content,
                "url": url,
            })
        return results
    except Exception:
        return []
