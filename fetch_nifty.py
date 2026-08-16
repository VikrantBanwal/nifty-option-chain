import requests
import json
import time

print("TEST 1: Python started", flush=True)

url = "https://www.nseindia.com/"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/149.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

print("TEST 2: Requesting NSE homepage...", flush=True)

session = requests.Session()

response = session.get(
    url,
    headers=headers,
    timeout=20
)

print(
    "TEST 3: NSE response:",
    response.status_code,
    flush=True
)

print(
    "TEST 4: Response size:",
    len(response.text),
    flush=True
)

print(
    "TEST 5: Cookies:",
    session.cookies.get_dict(),
    flush=True
)

print("TEST 6: Requesting option-chain API...", flush=True)

api_url = "https://www.nseindia.com/api/option-chain-indices?symbol=NIFTY"

api_headers = {
    **headers,
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.nseindia.com/option-chain",
}

api_response = session.get(
    api_url,
    headers=api_headers,
    timeout=20
)

print(
    "TEST 7: API response:",
    api_response.status_code,
    flush=True
)

print(
    "TEST 8: API response size:",
    len(api_response.text),
    flush=True
)

print(
    "TEST 9: First 200 characters:",
    api_response.text[:200],
    flush=True
)

if api_response.status_code != 200:
    raise Exception(
        f"NSE API failed with HTTP {api_response.status_code}"
    )

data = api_response.json()

print("TEST 10: JSON parsed successfully", flush=True)

print(
    "Underlying:",
    data.get("records", {}).get("underlyingValue"),
    flush=True
)

print(
    "Number of option rows:",
    len(data.get("records", {}).get("data", [])),
    flush=True
)

print("SUCCESS: NSE is reachable from GitHub Actions.", flush=True)
