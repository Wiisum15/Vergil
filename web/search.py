import httpx
import urllib.parse

def search(query: str, limit: int = 5, categories: str = "general", time_range: str | None = None) -> list[dict]:
    """
    Search for a query using the SearXNG.

    Args:
        query (str): The search query.
        limit (int): The maximum number of results to return.
        categories (str): The categories to search in. e.g., "general", "news", "images", etc.
        time_range (str | None): The time range for the search in format (day,month,year).

    Returns:
        list[dict]: A list of search results, each represented as a dictionary.
    """
    url = "http://localhost:8080/search"
    params = {
        "q": query,
        "format": "json",
        "categories": categories,
    }

    if time_range is not None:
        params["time_range"] = time_range

    
    response = httpx.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    if not data["results"] and data["unresponsive_engines"]:
        raise RuntimeError(
            f"Search engine(s) unresponsive: {', '.join(str(engine) for engine in data['unresponsive_engines'])}"
        )
    site_results = {}
    for result in data["results"]:
        site = urllib.parse.urlparse(result["url"]).netloc
        if site in site_results:
            continue
        else:
            site_results[site] = {"title": result.get("title", ""), "url": result.get("url", ""), "snippet": result.get("content", ""), "date": result.get("publishedDate", ""), "engines": result.get("engines", "")}

        if len(site_results) >= limit:
            break

    return list(site_results.values())
       