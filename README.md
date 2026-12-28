# exchange-rate-collector

Collect daily exchange rates from a public api and save them to csv.

I made this to get rates for a few currencies in one file instead of
checking them one by one. It uses the free Frankfurter api. No key is
needed and only Python standard library is used.

Each row has the date, base currency, currency code, rate and converted
amount.

## Usage

Save rates for some currencies:

    python3 rates.py --base USD --symbols EUR,GBP,INR,JPY --out rates.csv

Convert an amount at the same time:

    python3 rates.py --base USD --symbols EUR,GBP,INR --amount 100

If a currency is not available from the api the script prints a warning
and saves the rest. The base currency itself is saved with rate 1 if you
ask for it.

## Sample

See sample.csv for output with base USD and amount 100.
