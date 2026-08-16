import requests
import json

BASE_URL = "https://www.nseindia.com"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/137.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/option-chain",
}

session = requests.Session()
session.headers.update(headers)

print("TEST 1: Getting NIFTY expiry information...", flush=True)

expiry_url = (
    f"{BASE_URL}/api/option-chain-contract-info"
    "?symbol=NIFTY"
)

response = session.get(
    expiry_url,
    timeout=20
)

print(
    "Expiry API HTTP:",
    response.status_code,
    flush=True
)

print(
    "Expiry response:",
    response.text[:1000],
    flush=True
)

if response.status_code != 200:
    raise Exception(
        f"Expiry API failed: HTTP {response.status_code}"
    )

expiry_data = response.json()

expiry_dates = expiry_data.get("expiryDates", [])

print(
    "Available expiries:",
    expiry_dates[:5],
    flush=True
)

if not expiry_dates:
    raise Exception("No expiry dates returned by NSE.")

expiry = expiry_dates[0]

print(
    "Using nearest expiry:",
    expiry,
    flush=True
)


print("TEST 2: Requesting NIFTY option chain...", flush=True)

option_url = (
    f"{BASE_URL}/api/option-chain-v3"
    f"?type=Indices"
    f"&symbol=NIFTY"
    f"&expiry={expiry}"
)

option_response = session.get(
    option_url,
    timeout=20
)

print(
    "Option API HTTP:",
    option_response.status_code,
    flush=True
)

print(
    "Option response size:",
    len(option_response.text),
    flush=True
)

if option_response.status_code != 200:
    raise Exception(
        f"Option API failed: HTTP {option_response.status_code}"
    )

option_data = option_response.json()

print(
    "Top-level keys:",
    list(option_data.keys()),
    flush=True
)

records = option_data.get("records", {})

print(
    "Underlying value:",
    records.get("underlyingValue"),
    flush=True
)

rows = records.get("data", [])

print(
    "Number of option rows:",
    len(rows),
    flush=True
)

if not rows:
    raise Exception("NSE returned zero option-chain rows.")

print(
    "First strike:",
    rows[0].get("strikePrice"),
    flush=True
)

print(
    "SUCCESS: NIFTY option chain received!",
    flush=True
)
