import requests

SYMBOL = "NIFTY"

url = (
    "https://www.nseindia.com/api/option-chain-v3"
    "?type=Indices"
    "&symbol=NIFTY"
)

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/137.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.nseindia.com/option-chain",
}

print("Testing NSE v3 endpoint...", flush=True)

response = requests.get(
    url,
    headers=headers,
    timeout=20
)

print("HTTP:", response.status_code, flush=True)
print("Size:", len(response.text), flush=True)
print(response.text[:500], flush=True)
