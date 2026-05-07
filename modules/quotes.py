import logging
import asyncio
from modules import api_client

logger = logging.getLogger(__name__)

async def fetch_zenquotes():
    try:
        data = await api_client.get("https://zenquotes.io/api/random", timeout=3)
        if "error" not in data and isinstance(data, list) and len(data) > 0 and "q" in data[0]:
            q = data[0]
            if "Too many requests" in q["q"] or q["a"] == "zenquotes.io":
                return None
            return {"q": q["q"], "a": q["a"]}
    except Exception:
        pass
    return None

async def fetch_animechan():
    try:
        data = await api_client.get("https://api.animechan.io/v1/quotes/random", timeout=3)
        if "error" not in data and data.get("status") == "success" and "data" in data:
            d = data["data"]
            return {
                "q": d["content"],
                "a": f"{d['character']['name']} ({d['anime']['name']})",
            }
    except Exception:
        pass
    return None

async def fetch_breakingbad():
    try:
        data = await api_client.get("https://api.breakingbadquotes.xyz/v1/quotes", timeout=3)
        if "error" not in data and isinstance(data, list) and len(data) > 0 and "quote" in data[0]:
            return {"q": data[0]["quote"], "a": data[0]["author"]}
    except Exception:
        pass
    return None

async def fetch_got():
    try:
        data = await api_client.get("https://api.gameofthronesquotes.xyz/v1/random", timeout=3)
        if "error" not in data and "sentence" in data and "character" in data:
            return {"q": data["sentence"], "a": data["character"]["name"]}
    except Exception:
        pass
    return None

async def fetch_lucifer():
    try:
        data = await api_client.get("https://luciferquotes.shadowdev.xyz/api/quotes", timeout=3)
        if "error" not in data and isinstance(data, list) and len(data) > 0 and "quote" in data[0]:
            return {"q": data[0]["quote"], "a": data[0]["author"]}
    except Exception:
        pass
    return None

async def fetch_ron():
    try:
        data = await api_client.get("https://ron-swanson-quotes.herokuapp.com/v2/quotes", timeout=3)
        if "error" not in data and isinstance(data, list) and len(data) > 0 and isinstance(data[0], str):
            return {"q": data[0], "a": "Ron Swanson"}
    except Exception:
        pass
    return None

async def fetch_stranger():
    try:
        data = await api_client.get("https://strangerthingsquotes.shadowdev.xyz/api/quotes", timeout=3)
        if "error" not in data and isinstance(data, list) and len(data) > 0 and "quote" in data[0]:
            return {"q": data[0]["quote"], "a": data[0]["author"]}
    except Exception:
        pass
    return None

async def get_all_quotes():
    sources = [
        fetch_zenquotes(),
        fetch_animechan(),
        fetch_breakingbad(),
        fetch_got(),
        fetch_lucifer(),
        fetch_ron(),
        fetch_stranger(),
    ]

    results = await asyncio.gather(*sources, return_exceptions=True)
    return [r for r in results if r and not isinstance(r, Exception)]
