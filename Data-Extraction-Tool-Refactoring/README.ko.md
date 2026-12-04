[English](README.md) | [한국어](README.ko.md)

# 데이터 추출 도구 구조 개선

## 요약

모델마다 하드코딩된 조회 로직을, 새 모델을 추가해도 코드 수정 없이 반영되는 구조로 개선했습니다.

- 새 모델은 설정 파일에 추가하면 자동으로 추출에 반영됩니다.
- 개선 전후 결과를 비교하는 테스트로, 구조를 바꿔도 결과가 같다는 것을 확인했습니다.
- **결론:** 모델이 늘어나도 코드를 고칠 일이 없어 유지보수가 쉬워지고, 결과가 그대로라 안심하고 교체할 수 있습니다.

실무에서 내부 도구를 개선한 방식을 가짜 데이터로 작게 다시 만든 예제입니다. 실제 코드와 데이터는 공개할 수 없어서 테이블 구조와 이름은 모두 새로 만들었습니다.

## 어떤 문제였나

모델마다 조회 로직이 따로 하드코딩되어 있어서, 모델을 넣거나 뺄 때마다 코드 여러 곳을 고쳐야 했습니다. [`before/extract_hardcoded.py`](before/extract_hardcoded.py)가 이 방식을 재현한 코드입니다.

## 어떻게 바꿨나

모델별로 다른 부분을 설정 파일([`models.json`](models.json)) 한 곳에 모으고, 코드([`extract.py`](extract.py))는 그 설정을 읽어서 SQL을 만들게 했습니다. 모델을 추가할 때는 설정만 바꾸고 코드는 고치지 않습니다.

## 검증

개선 전 코드와 개선 후 코드를 여러 조건에서 실행해, 결과가 모두 같은지 비교했습니다.

```bash
python -m unittest discover tests
```

## 실행

```bash
pip install -r requirements.txt
python make_sample_data.py      # 가짜 데이터 생성
python extract.py --help        # 사용법 보기
```

Python, SQL(SQLite), pandas
