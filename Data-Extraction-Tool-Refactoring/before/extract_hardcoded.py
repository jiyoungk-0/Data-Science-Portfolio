"""The "before" version, kept for comparison.

Each model has its own if-branch with its own SQL and post-processing.
Adding a model D means adding another branch here, and the list of
services each model applies to is scattered through the code.
"""
import sqlite3
from datetime import timedelta

import pandas as pd

from extract import DB_PATH, TZ_OFFSET, combine, to_utc_range


def extract_hardcoded(service, start, end, models, mode="or", tz="KST", db_path=DB_PATH):
    s_utc, e_utc = to_utc_range(start, end, tz)
    con = sqlite3.connect(db_path)
    per_model = {}

    for name in models:
        if name == "model_a":
            df = pd.read_sql_query(
                "SELECT service, user_id, detected_at_utc AS detected_at, 'model_a' AS model, score "
                "FROM model_a_result WHERE service = ? AND detected_at_utc >= ? AND detected_at_utc < ?",
                con, params=(service, s_utc, e_utc))
        elif name == "model_b":
            df = pd.read_sql_query(
                "SELECT service, uid AS user_id, event_time_utc AS detected_at, 'model_b' AS model, rule_id "
                "FROM model_b_result WHERE service = ? AND event_time_utc >= ? AND event_time_utc < ?",
                con, params=(service, s_utc, e_utc))
        elif name == "model_c":
            if service != "service_a":
                continue
            df = pd.read_sql_query(
                "SELECT service, user_id, detected_at_utc AS detected_at, 'model_c' AS model, cluster, score "
                "FROM model_c_result WHERE service = ? AND detected_at_utc >= ? AND detected_at_utc < ?",
                con, params=(service, s_utc, e_utc))
        else:
            raise ValueError(f"unknown model: {name}")

        df["detected_at"] = (pd.to_datetime(df["detected_at"]) + timedelta(hours=TZ_OFFSET[tz])).dt.strftime("%Y-%m-%d %H:%M:%S")
        per_model[name] = df

    users = pd.read_sql_query("SELECT * FROM users WHERE service = ?", con, params=(service,))
    con.close()
    combined = combine(per_model, mode).merge(users, on=["service", "user_id"], how="left")
    return per_model, combined
