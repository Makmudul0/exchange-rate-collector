import argparse
import csv
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.frankfurter.dev/v1/latest"


def fetch_rates(base, symbols):
    query = urllib.parse.urlencode({"base": base, "symbols": ",".join(symbols)})
    request = urllib.request.Request(
        API + "?" + query,
        headers={"User-Agent": "exchange-rate-collector"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description="Save exchange rates to a csv file")
    parser.add_argument("--base", default="USD", help="base currency code")
    parser.add_argument(
        "--symbols",
        default="EUR,GBP,INR,JPY,AUD,CAD",
        help="currency codes separated by comma",
    )
    parser.add_argument("--amount", type=float, default=1.0, help="amount to convert")
    parser.add_argument("--out", default="rates.csv", help="output csv file")
    args = parser.parse_args()

    base = args.base.strip().upper()
    symbols = [s.strip().upper() for s in args.symbols.split(",") if s.strip()]
    if not symbols:
        print("no currency given", file=sys.stderr)
        return 2

    try:
        data = fetch_rates(base, symbols)
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        print("could not fetch rates:", error, file=sys.stderr)
        return 1

    rates = data.get("rates", {})
    # the api does not return the base currency itself
    rates.setdefault(base, 1.0)
    rows = []
    missing = []
    for code in symbols:
        if code not in rates:
            missing.append(code)
            continue
        rate = rates[code]
        rows.append(
            {
                "date": data.get("date", ""),
                "base": data.get("base", base),
                "currency": code,
                "rate": rate,
                "converted": round(args.amount * rate, 4),
            }
        )
    if missing:
        print("not available from the api:", ", ".join(missing), file=sys.stderr)
    if not rows:
        print("no rates found", file=sys.stderr)
        return 1

    with open(args.out, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=["date", "base", "currency", "rate", "converted"]
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"saved {len(rows)} rates to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
