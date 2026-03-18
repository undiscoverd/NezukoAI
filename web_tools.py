import requests
from bs4 import BeautifulSoup
from ddgs import DDGS

def get_stock_price(query):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        # Step 1: Search for the ticker symbol
        search_url = f"https://query2.finance.yahoo.com/v1/finance/search?q={query}"
        res = requests.get(search_url, headers=headers, timeout=5).json()
        
        if res.get("quotes") and len(res["quotes"]) > 0:
            ticker = res["quotes"][0]["symbol"]
            name = res.get("quotes")[0].get("shortname", ticker)
            
            # Step 2: Get live price
            price_url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
            price_res = requests.get(price_url, headers=headers, timeout=5).json()
            meta = price_res["chart"]["result"][0]["meta"]
            price = meta["regularMarketPrice"]
            currency = meta["currency"]
            return f"{name} ({ticker}) current price is {price} {currency}."
    except Exception as e:
        return None
    return None

def search_web(query, max_results=3):
    results = []
    
    # 1. Handle stock/price queries first for instant, accurate results
    lower_query = query.lower()
    if any(word in lower_query for word in ["share", "stock", "price", "rate", "gold"]):
        # Extract potential company name (extremely basic heuristic, just pass query without keywords)
        clean_query = lower_query.replace("share", "").replace("stock", "").replace("price", "").replace("rate", "").replace("today", "").strip()
        if clean_query:
            stock_info = get_stock_price(clean_query)
            if stock_info:
                results.append({
                    "title": f"Live Price for {clean_query}",
                    "url": f"https://finance.yahoo.com/quote/{clean_query}",
                    "body": stock_info
                })
                # if we have the precise price, reduce raw web results
                max_results = max(1, max_results - 1)

    # 2. Add News or Text web results
    try:
        with DDGS() as ddgs:
            is_news = "news" in lower_query
            
            if is_news:
                # Use news search
                for r in ddgs.news(query, max_results=max_results):
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("url", ""),
                        "body": r.get("body", "")
                    })
            else:
                # Normal search
                for r in ddgs.text(query, max_results=max_results):
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "body": r.get("body", "")
                    })
    except Exception as e:
        print(f"Web search error: {e}")

    return results

def extract_text(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(response.text, "html.parser")

        # Strip unneeded elements to reduce token bloat
        for script in soup(["script", "style", "nav", "footer", "header", "form"]):
            script.decompose()

        text = soup.get_text(separator="\n")
        
        # Clean up empty lines
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        cleaned_text = "\n".join(lines)
        return cleaned_text[:3000]
    except Exception as e:
        return ""
