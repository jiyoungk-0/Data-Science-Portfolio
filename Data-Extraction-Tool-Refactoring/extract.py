"""설정 파일(models.json) 기반 데이터 추출.

모델을 추가하거나 뺄 때 이 코드는 고치지 않고 models.json 만 바꾼다.
화면 없이 실행할 수 있다(Headless):

    python extract.py --game game_a --start 2026-01-05 --end 2026-01-10 \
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
# 모든 모델 결과를 이 공통 컬럼 이름으로 맞춘다
COMMON_COLS = ["game", "user_id", "detected_at", "model"]


def load_config(path=CONFIG_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def to_utc_range(start, end, tz):
    """사용자가 고른 날짜(해당 시간대 기준)를 UTC 조회 구간으로 바꾼다. end 는 그 날 끝까지 포함."""
    off = timedelta(hours=TZ_OFFSET[tz])
    s = datetime.strptime(start, "%Y-%m-%d") - off
    e = datetime.strptime(end, "%Y-%m-%d") + timedelta(days=1) - off
    fmt = "%Y-%m-%d %H:%M:%S"
    return s.strftime(fmt), e.strftime(fmt)


def build_query(name, cfg):
    """모델 설정 하나로 SQL 을 만든다. 컬럼 이름 차이는 여기서 공통 이름으로 맞춘다."""
    extras = "".join(f", {c}" for c in cfg["extra_cols"])
    return (
        f"SELECT game, {cfg['user_col']} AS user_id, {cfg['time_col']} AS detected_at, "
        f"'{name}' AS model{extras} "
        f"FROM {cfg['table']} "
        f"WHERE game = ? AND {cfg['time_col']} >= ? AND {cfg['time_col']} < ?"
    )


def extract(game, start, end, models, mode="or", tz="KST", db_path=DB_PATH, config=None):
    """모델별 결과와, AND/OR 조건으로 합친 결과를 돌려준다."""
    config = config or load_config()
    s_utc, e_utc = to_utc_range(start, end, tz)
    con = sqlite3.connect(db_path)

    per_model = {}
    for name in models:
        cfg = config[name]
        if game not in cfg["games"]:
            continue  # 이 게임에 적용되지 않는 모델은 건너뛴다
        df = pd.read_sql_query(build_query(name, cfg), con, params=(game, s_utc, e_utc))
        df["detected_at"] = (pd.to_datetime(df["detected_at"]) + timedelta(hours=TZ_OFFSET[tz])).dt.strftime("%Y-%m-%d %H:%M:%S")
        per_model[name] = df

    users = pd.read_sql_query("SELECT * FROM users WHERE game = ?", con, params=(game,))
    con.close()

    combined = combine(per_model, mode)
    combined = combined.merge(users, on=["game", "user_id"], how="left")  # 사용자 정보 JOIN
    return per_model, combined


def combine(per_model, mode):
    """AND: 고른 모델 모두에 걸린 사용자 / OR: 하나라도 걸린 사용자."""
    if not per_model:
        return pd.DataFrame(columns=["game", "user_id", "models"])
    hits = pd.concat([df[["game", "user_id", "model"]] for df in per_model.values()]).drop_duplicates()
    grouped = hits.groupby(["game", "user_id"])["model"].agg(lambda m: ",".join(sorted(m))).reset_index(name="models")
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
    p.add_argument("--game", required=True)
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--models", nargs="+", required=True)
    p.add_argument("--mode", choices=["and", "or"], default="or")
    p.add_argument("--tz", choices=list(TZ_OFFSET), default="KST")
    p.add_argument("--out", default="result.xlsx")
    a = p.parse_args()

    per_model, combined = extract(a.game, a.start, a.end, a.models, a.mode, a.tz)
    save_excel(per_model, combined, a.out)
    for name, df in per_model.items():
        print(f"{name}: {len(df)} rows")
    print(f"combined ({a.mode.upper()}): {len(combined)} users -> {a.out}")


if __name__ == "__main__":
    main()
