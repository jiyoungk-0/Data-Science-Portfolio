[English](README.md) | [한국어](README.ko.md)

# Data Extraction Tool Restructuring

## Summary

Restructured hard-coded, per-model queries so that new models are picked up without code changes.

- A new model is added through the config file and picked up automatically.
- A test comparing the old and new code shows the output stays the same.
- **Conclusion:** the tool no longer needs code changes as models are added, and the new version can replace the old one safely.

This is a small rebuild, on synthetic data, of an improvement I made to an internal tool at work. The real code and data cannot be shared, so every table and name here is made up.

## The problem

Each model had its own hard-coded query, so adding or removing a model meant editing the code in several places. [`before/extract_hardcoded.py`](before/extract_hardcoded.py) reproduces that approach.

## The fix

What differs between models now lives in one config file ([`models.json`](models.json)), and the code ([`extract.py`](extract.py)) builds the SQL from it. Adding a model means changing the config, not the code.

## Verification

The old and new code are run under many conditions and their outputs compared.

```bash
python -m unittest discover tests
```

## How to run

```bash
pip install -r requirements.txt
python make_sample_data.py      # create synthetic data
python extract.py --help        # see usage
```

Python, SQL (SQLite), pandas
