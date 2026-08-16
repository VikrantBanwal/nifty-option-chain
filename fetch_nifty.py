import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

import gspread
import requests

BASE_URL = "https://www.nseindia.com"

# How many strikes to show on each side of the ATM strike (2 -> 5 rows total)
ROWS_EACH_SIDE = 2

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/137.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/option-chain",
}


def fetch_option_chain(session):
    expiry_url = f"{BASE_URL}/api/option-chain-contract-info?symbol=NIFTY"
    response = session.get(expiry_url, timeout=20)
    print("Expiry API HTTP:", response.status_code, flush=True)
    if response.status_code != 200:
        raise Exception(f"Expiry API failed: HTTP {response.status_code}")

    expiry_dates = response.json().get("expiryDates", [])
    if not expiry_dates:
        raise Exception("No expiry dates returned by NSE.")
    expiry = expiry_dates[0]
    print("Using nearest expiry:", expiry, flush=True)

    option_url = (
        f"{BASE_URL}/api/option-chain-v3"
        f"?type=Indices&symbol=NIFTY&expiry={expiry}"
    )
    option_response = session.get(option_url, timeout=20)
    print("Option API HTTP:", option_response.status_code, flush=True)
    if option_response.status_code != 200:
        raise Exception(f"Option API failed: HTTP {option_response.status_code}")

    records = option_response.json().get("records", {})
    rows = records.get("data", [])
    underlying = records.get("underlyingValue")
    print("Underlying value:", underlying, flush=True)
    print("Number of option rows:", len(rows), flush=True)
    if not rows or underlying is None:
        raise Exception("NSE returned no usable option-chain data.")
    return rows, underlying, expiry


def pick_atm_window(rows, underlying):
    rows = sorted(rows, key=lambda r: r.get("strikePrice", 0))
    strikes = [r["strikePrice"] for r in rows]
    atm_strike = min(strikes, key=lambda s: abs(s - underlying))
    i = strikes.index(atm_strike)
    lo = max(i - ROWS_EACH_SIDE, 0)
    hi = min(i + ROWS_EACH_SIDE + 1, len(rows))
    print("ATM strike:", atm_strike, flush=True)
    return rows[lo:hi], atm_strike


def val(side, *keys):
    for key in keys:
        value = side.get(key)
        if value is not None:
            return value
    return ""


def build_sheet_rows(window, atm_strike, underlying, expiry):
    ist_now = datetime.now(ZoneInfo("Asia/Kolkata"))

    rows = [
        [
            "NIFTY", underlying,
            "Expiry", expiry,
            "Updated (IST)", ist_now.strftime("%d-%b-%Y %H:%M:%S"),
        ],
        [],
        ["CALLS", "", "", "", "", "", "", "", "", "", "STRIKE",
         "PUTS", "", "", "", "", "", "", "", ""],
        [
            "OI", "CHNG IN OI", "VOLUME", "IV", "LTP", "CHNG",
            "BID QTY", "BID", "ASK", "ASK QTY",
            "STRIKE",
            "BID QTY", "BID", "ASK", "ASK QTY",
            "CHNG", "LTP", "IV", "VOLUME", "CHNG IN OI", "OI",
        ],
    ]

    for r in window:
        ce = r.get("CE", {}) or {}
        pe = r.get("PE", {}) or {}
        strike = r.get("strikePrice", "")
        rows.append([
            val(ce, "openInterest"),
            val(ce, "changeinOpenInterest"),
            val(ce, "totalTradedVolume"),
            val(ce, "impliedVolatility"),
            val(ce, "lastPrice"),
            val(ce, "change"),
            val(ce, "bidQty"),
            val(ce, "bidprice", "bidPrice"),
            val(ce, "askPrice", "askprice"),
            val(ce, "askQty"),
            f"{strike} (ATM)" if strike == atm_strike else strike,
            val(pe, "bidQty"),
            val(pe, "bidprice", "bidPrice"),
            val(pe, "askPrice", "askprice"),
            val(pe, "askQty"),
            val(pe, "change"),
            val(pe, "lastPrice"),
            val(pe, "impliedVolatility"),
            val(pe, "totalTradedVolume"),
            val(pe, "changeinOpenInterest"),
            val(pe, "openInterest"),
        ])
    return rows


def push_to_sheet(sheet_rows):
    credentials = json.loads(os.environ["GSHEET_CREDENTIALS"])
    sheet_id = os.environ["GSHEET_ID"]

    gc = gspread.service_account_from_dict(credentials)
    worksheet = gc.open_by_key(sheet_id).sheet1
    worksheet.update(range_name="A1", values=sheet_rows, value_input_option="RAW")
    print("Google Sheet updated.", flush=True)


def main():
    session = requests.Session()
    session.headers.update(HEADERS)

    rows, underlying, expiry = fetch_option_chain(session)
    window, atm_strike = pick_atm_window(rows, underlying)
    sheet_rows = build_sheet_rows(window, atm_strike, underlying, expiry)
    push_to_sheet(sheet_rows)
    print("SUCCESS: NIFTY option chain pushed to Google Sheets.", flush=True)


if __name__ == "__main__":
    main()
