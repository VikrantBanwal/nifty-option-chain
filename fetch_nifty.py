import json
import os
from datetime import datetime, timezone

from nselib import derivatives


def main():
    print("Fetching NIFTY option chain...")

    df = derivatives.nse_live_option_chain(
        symbol="NIFTY",
        oi_mode="compact"
    )

    print("Rows received:", len(df))
    print(df.head())

    # Convert dataframe to JSON-friendly records
    records = df.to_dict(orient="records")

    output = {
        "symbol": "NIFTY",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "rows": records
    }

    os.makedirs("data", exist_ok=True)

    with open("data/nifty.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, default=str)

    print("Saved data/nifty.json")


if __name__ == "__main__":
    main()
