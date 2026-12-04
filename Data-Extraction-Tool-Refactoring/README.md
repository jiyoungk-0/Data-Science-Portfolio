[English](README.md) | [한국어](README.ko.md)

# Data Extraction Tool Restructuring

## Summary

Restructured a data extraction tool with hard-coded, per-model queries so that new models are picked up without code changes.

- A new model is one line in the config file and is picked up automatically.
- A test comparing the old and new code shows the output is exactly the same.
- **Conclusion:** the tool no longer needs code changes as models are added, and the new version can replace the old one safely.

This is a small rebuild, on synthetic data, of work I did on an internal tool. The real code and data cannot be shared, so every table and name here is made up.

## The problem

Every detection model had its own hard-coded query.

- Each model has a different table, user ID column and time column.
- Each model adds a different set of extra columns.
- Adding or removing a model meant editing `if` branches in several places.
- Which model applied to which game was scattered through the code.

[`before/extract_hardcoded.py`](before/extract_hardcoded.py) reproduces that approach.

## The fix

All the differences between models live in one config file, and the code builds the SQL from it.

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

[`extract.py`](extract.py) stays the same no matter how many models are added.

## Features

- Extract by game, date range, time zone (KST/UTC) and model
- Results per model, plus a combined result: AND (flagged by every selected model) or OR (flagged by at least one)
- Join with a user info table
- Save to Excel (one combined sheet and one sheet per model)
- Runs from the command line without a UI (headless)

## Result

- **Adding or removing a model no longer touches the code.** It is one entry in [`models.json`](models.json).
- **Same output, verified.** A test compares the old and new versions across 56 combinations of game, time zone, AND/OR mode and model selection. All 56 match.

Run the test:

```bash
python -m unittest discover tests
# 56 cases matched
```

## How to run

```bash
pip install -r requirements.txt
python make_sample_data.py          # creates data/sample.db
python extract.py --game game_a --start 2026-01-05 --end 2026-01-20 \
    --models model_a model_b model_c --mode or --tz KST --out result.xlsx
```

## Files

| File | What it is |
| --- | --- |
| `models.json` | Table, columns and games for each model |
| `extract.py` | Config-driven extraction (after) |
| `before/extract_hardcoded.py` | Hard-coded extraction (before, for comparison) |
| `tests/test_parity.py` | Compares before and after |
| `make_sample_data.py` | Creates the synthetic data |

Python, SQL (SQLite), pandas
