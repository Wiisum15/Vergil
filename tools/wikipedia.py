import httpx

from urllib.parse import quote


HEADERS = {"User-Agent": "Vergil/0.1 (https://github.com/Wiisum15/Vergil)"}

def search_articles(query: str) -> list:
    """
        Fetches a list of Wikipedia articles for the given query.
    
        Use when you want to find relevant Wikipedia articles based on a search term. This function returns the titles and descriptions of the top 5 articles.
    
        Args:
            query: The search term to look up on Wikipedia.
        """

    with httpx.Client(headers=HEADERS, timeout=10.0) as client:
        response = client.get('https://en.wikipedia.org/w/rest.php/v1/search/page', params={"q": query, "limit": 5})
        response.raise_for_status()
        data = response.json()

    title_list = [{"title":article["title"], 
                   "key":article["key"],
                   "description": article.get("description") or "No description available."} for article in data.get("pages", [])]

    return title_list

def get_wikipedia_articles(query: str) -> str:
    """
    Fetches a list of Wikipedia articles for the given query.

    Formats into readable input for model.
    
    Args:
        query: The search term to look up on Wikipedia.
    """

    title_list = search_articles(query)

    if not title_list:
        return f"No Wikipedia articles found for '{query}'."
    return f"Wikipedia articles for '{query}':\n" + "\n".join([f"{title["title"]}: {title["description"]}. (https://en.wikipedia.org/wiki/{title["key"]})" for title in title_list])

def get_wikipedia_summary(title: str) -> str:
    """
    Fetches the summary of a Wikipedia article by its title.

    Use when you want a brief overview of a specific Wikipedia article. This function returns the summary text of the article.
    Use only after confirming the title with get_wikipedia_articles() to avoid ambiguity.

    Args:
        title: The title of the Wikipedia article.
    """

    with httpx.Client(headers=HEADERS, timeout=10.0) as client:
        response = client.get(f'https://en.wikipedia.org/api/rest_v1/page/summary/{quote(title, safe="")}')

        if response.status_code == 404:
            return f"No Wikipedia article found for '{title}'. Please check the title with get_wikipedia_articles()."
        
        response.raise_for_status()
        data = response.json()

        if data.get("type") == "disambiguation":
            return f"The title '{title}' is ambiguous. Please specify a more precise title."

    return data.get("extract", "No summary available.")