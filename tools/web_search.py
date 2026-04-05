from dotenv import load_dotenv
import os

load_dotenv()
import os
import requests

SERPER_API_KEY = os.getenv("SERPER_API_KEY")

def web_search(query):
    try:
        url = "https://google.serper.dev/search"

        headers = {
            "X-API-KEY": SERPER_API_KEY,
            "Content-Type": "application/json"
        }

        payload = {"q": query}

        res = requests.post(url, headers=headers, json=payload).json()

        results = res.get("organic", [])[:3]

        if not results:
            return "❌ No results found."

        output = "📰 Latest Results:\n\n"

        for r in results:
            title = r.get("title", "")
            snippet = r.get("snippet", "")
            link = r.get("link", "")

            output += f"🔹 {title}\n{snippet}\n{link}\n\n"

        return output

    except Exception as e:
        return f"❌ Web search error: {str(e)}"
