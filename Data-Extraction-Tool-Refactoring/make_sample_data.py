"""Create data/sample.db with synthetic data.

Each model table uses slightly different column names and extra columns,
to reproduce the "every model looks different" problem.
"""
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "sample.db"
SERVICES = ["service_a", "service_b"]
START = datetime(2026, 1, 1)


def rand_time(rng):
    return (START + timedelta(minutes=rng.randint(0, 60 * 24 * 30))).strftime("%Y-%m-%d %H:%M:%S")


def main():
    rng = random.Random(42)
    DB_PATH.parent.mkdir(exist_ok=True)
    DB_PATH.unlink(missing_ok=True)
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    cur.execute("CREATE TABLE users (service TEXT, user_id TEXT, account_created TEXT, region TEXT)")
    # Model A: score-based
    cur.execute("CREATE TABLE model_a_result (service TEXT, user_id TEXT, detected_at_utc TEXT, score REAL)")
    # Model B: rule-based, with a different user ID column name
    cur.execute("CREATE TABLE model_b_result (service TEXT, uid TEXT, event_time_utc TEXT, rule_id TEXT)")
    # Model C: cluster-based, applies to service_a only
    cur.execute("CREATE TABLE model_c_result (service TEXT, user_id TEXT, detected_at_utc TEXT, cluster INTEGER, score REAL)")

    for service in SERVICES:
        ids = [f"{service[-1].upper()}{i:04d}" for i in range(300)]
        for uid in ids:
            cur.execute("INSERT INTO users VALUES (?,?,?,?)",
                        (service, uid, rand_time(rng)[:10], rng.choice(["KR", "JP", "TW", "US"])))
        for uid in rng.sample(ids, 80):
            cur.execute("INSERT INTO model_a_result VALUES (?,?,?,?)",
                        (service, uid, rand_time(rng), round(rng.uniform(0.6, 1.0), 3)))
        for uid in rng.sample(ids, 80):
            cur.execute("INSERT INTO model_b_result VALUES (?,?,?,?)",
                        (service, uid, rand_time(rng), rng.choice(["R01", "R02", "R07"])))
        if service == "service_a":
            for uid in rng.sample(ids, 60):
                cur.execute("INSERT INTO model_c_result VALUES (?,?,?,?,?)",
                            (service, uid, rand_time(rng), rng.randint(1, 5), round(rng.uniform(0.5, 1.0), 3)))

    con.commit()
    con.close()
    print(f"created {DB_PATH}")


if __name__ == "__main__":
    main()
