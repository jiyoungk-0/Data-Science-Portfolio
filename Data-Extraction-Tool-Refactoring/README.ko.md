[English](README.md) | [한국어](README.ko.md)

# 데이터 추출 도구 구조 개선

## 요약

모델마다 하드코딩된 조회 로직을 가진 데이터 추출 도구를, 새 모델을 추가해도 코드 수정 없이 반영되는 구조로 바꿨습니다.

- 새 모델은 설정 파일에 한 줄만 추가하면 자동으로 추출에 반영됩니다.
- 개선 전후 코드의 결과를 비교하는 테스트로, 구조를 바꿔도 결과가 똑같다는 것을 확인했습니다.
- **결론:** 모델이 늘어나도 코드를 고칠 일이 없어 유지보수가 쉬워지고, 결과가 그대로라 안심하고 교체할 수 있습니다.

실무에서 내부 도구를 개선한 방식을 가짜 데이터로 작게 다시 만든 예제입니다. 실제 코드와 데이터는 공개할 수 없어서 테이블 구조와 이름은 모두 새로 만들었습니다.

## 어떤 문제였나

탐지 모델마다 조회 로직이 따로 하드코딩되어 있었습니다.

- 모델마다 테이블, 사용자 ID 컬럼 이름, 시간 컬럼 이름이 다릅니다.
- 모델마다 추가적으로 붙는 컬럼이 다릅니다.
- 그래서 모델 하나를 넣거나 뺄 때마다 코드 여러 군데에 `if` 분기를 고쳐야 했습니다.
- 어떤 모델이 어느 게임에 적용되는지도 코드 안에 흩어져 있었습니다.

[`before/extract_hardcoded.py`](before/extract_hardcoded.py)가 이 방식을 재현한 코드입니다.

## 어떻게 바꿨나

모델별 차이를 [`models.json`](models.json) 한 곳에 모으고, 코드는 그 설정을 읽어서 SQL을 만들게 했습니다.

```json
"model_b": {
  "table": "model_b_result",
  "user_col": "uid",
  "time_col": "event_time_utc",
  "extra_cols": ["rule_id"],
  "games": ["game_a", "game_b"]
}
```

```python
def build_query(name, cfg):
    extras = "".join(f", {c}" for c in cfg["extra_cols"])
    return (
        f"SELECT game, {cfg['user_col']} AS user_id, {cfg['time_col']} AS detected_at, "
        f"'{name}' AS model{extras} "
        f"FROM {cfg['table']} "
        f"WHERE game = ? AND {cfg['time_col']} >= ? AND {cfg['time_col']} < ?"
    )
```

이제 모델을 추가할 때는 `models.json`에 항목 하나만 넣으면 되고, [`extract.py`](extract.py)는 고치지 않습니다.

## 기능

- 게임, 기간, 시간대(KST/UTC), 모델을 골라 추출
- 모델별 결과와, AND(모두 걸린 사용자) / OR(하나라도 걸린 사용자)로 합친 결과
- 사용자 정보 테이블 JOIN
- 결과를 Excel로 저장 (합친 결과 시트 + 모델별 시트)
- 화면 없이 명령어로 실행 (Headless)

## 결과

- **모델을 추가하거나 뺄 때 코드를 고치지 않습니다.** [`models.json`](models.json)에 항목 하나만 넣으면 됩니다.
- **결과가 같은지 검증했습니다.** 게임, 시간대, AND/OR, 모델 조합을 바꿔 가며 56가지 조건에서 개선 전후 결과를 비교했고, 모두 같았습니다.

테스트 실행:

```bash
python -m unittest discover tests
# 56 cases matched
```

## 실행

```bash
pip install -r requirements.txt
python make_sample_data.py          # data/sample.db 생성
python extract.py --game game_a --start 2026-01-05 --end 2026-01-20 \
    --models model_a model_b model_c --mode or --tz KST --out result.xlsx
```

## 파일

| 파일 | 내용 |
| --- | --- |
| `models.json` | 모델별 테이블, 컬럼, 적용 게임 설정 |
| `extract.py` | 설정 기반 추출 (개선 후) |
| `before/extract_hardcoded.py` | 모델별 하드코딩 (개선 전, 비교용) |
| `tests/test_parity.py` | 개선 전후 결과 비교 |
| `make_sample_data.py` | 가짜 데이터 생성 |

Python, SQL(SQLite), pandas
