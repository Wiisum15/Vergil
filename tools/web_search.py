from web.search import search
from web.fetch import fetch
from web.extract import extract_notes

def web_search(query:str, question:str, category:str="general") -> str:
    """
    Search the web and return notes from one page that answers the question, with its source URL.

    Use for anything that may have changed since your training, even if you think you know it: who currently holds a job
    or office, release dates, prices, news, current events, product details. For encyclopedic topics, try Wikipedia first.
    Base your answer only on the returned notes, and name the source. Check current date when prompting to confirm recency, if needed.

    Args:
    query: Short search keywords, like you would type into a search engine. Do not add a year unless the user gave one.
    question: The full question to answer from the page.
    category: "news" for recent events, otherwise "general".
    """

    cursory_results = search(query, limit=3, categories=category)

    for result in cursory_results:
        try:
            page = fetch(result["url"])
            notes = extract_notes(question, page)
            if notes:
                return f"Source: {page['url']}\nPublished: {page['date']}\n\n{notes}"
        except Exception as e:
            print(f"Error processing {result['url']}: {e}")
            continue

    return f"No answer found in the top results for '{query}'. Try different keywords, or tell the user you couldn't find it."
   

    