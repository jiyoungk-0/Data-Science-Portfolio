"""Config-driven data extraction (models.json).

To add or remove a model, edit models.json only; this code does not change.
Runs without a UI (headless):

    python extract.py --service service_a --start 2026-01-05 --end 2026-01-10 \
        --models model_a model_b --mode or --tz KST --out result.xlsx
"""
import argparse
import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent
DB_PATH = BASE / "data" / "sample.db"
CONFIG_PATH = BASE / "models.json"
TZ_OFFSET = {"UTC": 0, "KST": 9}
# Every model's output is mapped to these common column names
COMMON_COLS = ["service", "user_id", "detected_at", "model"]


def load_config(path=CONFIG_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def to_utc_range(start, end, tz):
    """Convert dates picked in the user's time zone to a UTC query range. The end date is inclusive."""
    off = timedelta(hours=TZ_OFFSET[tz])
    s = datetime.strptime(start, "%Y-%m-%d") - off
    e = datetime.strptime(end, "%Y-%m-%d") + timedelta(days=1) - off
    fmt = "%Y-%m-%d %H:%M:%S"
    return s.strftime(fmt), e.strftime(fmt)


def build_query(name, cfg):
    """Build the SQL for one model from its config. Differences in column names are resolved here."""
    extras = "".join(f", {c}" for c in cfg["extra_cols"])
    return (
        f"SELECT service, {cfg['user_col']} AS user_id, {cfg['time_col']} AS detected_at, "
        f"'{name}' AS model{extras} "
        f"FROM {cfg['table']} "
        f"WHERE service = ? AND {cfg['time_col']} >= ? AND {cfg['time_col']} < ?"
    )


def extract(service, start, end, models, mode="or", tz="KST", db_path=DB_PATH, config=None):
    """Return results per model and a combined result using AND/OR."""
    config = config or load_config()
    s_utc, e_utc = to_utc_range(start, end, tz)
    con = sqlite3.connect(db_path)

    per_model = {}
    for name in models:
        cfg = config[name]
        if service not in cfg["services"]:
            continue  # skip models that do not apply to this service
        df = pd.read_sql_query(build_query(name, cfg), con, params=(service, s_utc, e_utc))
        df["detected_at"] = (pd.to_datetime(df["detected_at"]) + timedelta(hours=TZ_OFFSET[tz])).dt.strftime("%Y-%m-%d %H:%M:%S")
        per_model[name] = df

    users = pd.read_sql_query("SELECT * FROM users WHERE service = ?", con, params=(service,))
    con.close()

    combined = combine(per_model, mode)
    combined = combined.merge(users, on=["service", "user_id"], how="left")  # join user info
    return per_model, combined


def combine(per_model, mode):
    """AND: users flagged by every selected model / OR: users flagged by at least one."""
    if not per_model:
        return pd.DataFrame(columns=["service", "user_id", "models"])
    hits = pd.concat([df[["service", "user_id", "model"]] for df in per_model.values()]).drop_duplicates()
    grouped = hits.groupby(["service", "user_id"])["model"].agg(lambda m: ",".join(sorted(m))).reset_index(name="models")
    if mode == "and":
        need = len(per_model)
        grouped = grouped[grouped["models"].str.count(",") + 1 == need]
    return grouped.sort_values("user_id").reset_index(drop=True)


def save_excel(per_model, combined, out):
    with pd.ExcelWriter(out) as w:
        combined.to_excel(w, sheet_name="combined", index=False)
        for name, df in per_model.items():
            df.to_excel(w, sheet_name=name, index=False)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--service", required=True)
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--models", nargs="+", required=True)
    p.add_argument("--mode", choices=["and", "or"], default="or")
    p.add_argument("--tz", choices=list(TZ_OFFSET), default="KST")
    p.add_argument("--out", default="result.xlsx")
    a = p.parse_args()

    per_model, combined = extract(a.service, a.start, a.end, a.models, a.mode, a.tz)
    save_excel(per_model, combined, a.out)
    for name, df in per_model.items():
        print(f"{name}: {len(df)} rows")
    print(f"combined ({a.mode.upper()}): {len(combined)} users -> {a.out}")


if __name__ == "__main__":
    main()
