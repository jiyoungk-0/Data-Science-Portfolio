"""가짜 데이터로 data/sample.db 를 만든다.

실제 서비스의 테이블 구조를 흉내 내되, 모델마다 컬럼 이름과 구성이
조금씩 다르게 만들어서 '모델별로 다른 컬럼' 문제를 재현한다.
"""
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "sample.db"
GAMES = ["game_a", "game_b"]
START = datetime(2026, 1, 1)


def rand_time(rng):
    return (START + timedelta(minutes=rng.randint(0, 60 * 24 * 30))).strftime("%Y-%m-%d %H:%M:%S")


def main():
    rng = random.Random(42)
    DB_PATH.parent.mkdir(exist_ok=True)
    DB_PATH.unlink(missing_ok=True)
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    cur.execute("CREATE TABLE users (game TEXT, user_id TEXT, account_created TEXT, region TEXT)")
    # 모델 A: 점수형
    cur.execute("CREATE TABLE model_a_result (game TEXT, user_id TEXT, detected_at_utc TEXT, score REAL)")
    # 모델 B: 룰 기반, 사용자 ID 컬럼 이름이 다름
    cur.execute("CREATE TABLE model_b_result (game TEXT, uid TEXT, event_time_utc TEXT, rule_id TEXT)")
    # 모델 C: 군집형, game_a 에만 적용됨
    cur.execute("CREATE TABLE model_c_result (game TEXT, user_id TEXT, detected_at_utc TEXT, cluster INTEGER, score REAL)")

    for game in GAMES:
        ids = [f"{game[-1].upper()}{i:04d}" for i in range(300)]
        for uid in ids:
            cur.execute("INSERT INTO users VALUES (?,?,?,?)",
                        (game, uid, rand_time(rng)[:10], rng.choice(["KR", "JP", "TW", "US"])))
        for uid in rng.sample(ids, 80):
            cur.execute("INSERT INTO model_a_result VALUES (?,?,?,?)",
                        (game, uid, rand_time(rng), round(rng.uniform(0.6, 1.0), 3)))
        for uid in rng.sample(ids, 80):
            cur.execute("INSERT INTO model_b_result VALUES (?,?,?,?)",
                        (game, uid, rand_time(rng), rng.choice(["R01", "R02", "R07"])))
        if game == "game_a":
            for uid in rng.sample(ids, 60):
                cur.execute("INSERT INTO model_c_result VALUES (?,?,?,?,?)",
                            (game, uid, rand_time(rng), rng.randint(1, 5), round(rng.uniform(0.5, 1.0), 3)))

    con.commit()
    con.close()
    print(f"created {DB_PATH}")


if __name__ == "__main__":
    main()
