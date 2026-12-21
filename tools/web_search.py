from web.search import search
from web.fetch import fetch
from web.extract import extract_notes
from .wikipedia import search_articles
from urllib.parse import quote

def web_search(query:str, question:str, category:str="general") -> str:
    """
    Search the web and return notes from one page and wikipedia that answers the question, with its source URL.

    Use for anything that may have changed since your training, even if you think you know it: who currently holds a job
    or office, release dates, prices, news, current events, product details.
    Base your answer only on the returned notes, and name the source. Check current date when prompting to confirm recency, if needed.

    Args:
    query: Short search keywords, like you would type into a search engine. Do not add a year unless the user gave one.
    question: The full question to answer from the page.
    category: "news" for recent events, otherwise "general".
    """

    wiki_block = ""
    web_block = ""
    if category == "general":
        try:
            wiki_arts = search_articles(query)
            for article in wiki_arts[:2]:
                try:
                    url = f"https://en.wikipedia.org/wiki/{quote(article["key"], safe="")}"
                    page = fetch(url)
                    notes = extract_notes(question, page)
                    if notes:
                        wiki_block = f"Source: {page['url']}\n\n{notes}"
                        break
                except Exception as g:
                    print(f"Error processing {url}: {g}")
                    continue
        except Exception as e:
            print(f"Could not access wikipedia")

    try:
        cursory_results = search(query, limit=6, categories=category)
        for result in cursory_results:
            try:
                page = fetch(result["url"])
                notes = extract_notes(question, page)
                if notes:
                    web_block = f"Source: {page['url']}\nPublished: {page['date']}\n\n{notes}"
                    break
            except Exception as e:
                print(f"Error processing {result['url']}: {e}")
                continue
    except Exception as t:
        print(f"Failed to search with SearchXNG: {t}")
        
    if not web_block and not wiki_block:       
        return f"No answer found in the top results for '{query}'. Try different keywords, or tell the user you couldn't find it."

    return f"{wiki_block}\n\n{web_block}"

   

    