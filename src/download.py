from pathlib import Path
from datetime import date
import requests
import pandas as pd

root = Path(__file__).resolve().parent.parent
raw_data_target = root / "data" / "raw"
raw_data_target.mkdir(parents=True, exist_ok=True)

today = date.today().isoformat()
brent_path = raw_data_target / f"brent_data_{today}.csv"

brent_url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILBRENTEU"
brent_resp = requests.get(brent_url, timeout=10)
brent_resp.raise_for_status()
brent_path.write_bytes(brent_resp.content)

brent = pd.read_csv(brent_path)
brent = brent.rename(columns={"observation_date": "date", "DCOILBRENTEU": "price"})
brent["date"] = pd.to_datetime(brent["date"])
brent["price"] = pd.to_numeric(brent["price"])
brent = brent.set_index("date")
print(brent.isna().sum())
print()


brent_missing = brent[brent["price"].isna()]
brent_missing = brent_missing.assign(
    year=brent_missing.index.year,
    weekday=brent_missing.index.day_name(),
    is_weekend=brent_missing.index.day_of_week >= 5
)
print(brent_missing.year.value_counts().sort_index())
print()
print(brent_missing.is_weekend.value_counts())
