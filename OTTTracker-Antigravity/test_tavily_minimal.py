
import os
from app.config.settings import settings
from tavily import TavilyClient
import json

def test_tavily():
    api_key = settings.TAVILY_API_KEY
    print(f"API Key configured: {bool(api_key)}")
    client = TavilyClient(api_key=api_key)
    
    query = "The Intern 2026 OTT release"
    print(f"Testing query: {query}")
    
    try:
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=1,
            include_answer=False
        )
        print("Success!")
        print(json.dumps(response, indent=2))
    except Exception as e:
        print(f"Caught exception: {e}")
        # Try to print more detail if available
        if hasattr(e, 'response'):
             print(f"Response status: {e.response.status_code}")
             print(f"Response body: {e.response.text}")

if __name__ == "__main__":
    test_tavily()
