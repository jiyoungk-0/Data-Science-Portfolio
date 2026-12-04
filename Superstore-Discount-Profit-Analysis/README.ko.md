[English](README.md) | [한국어](README.ko.md)

# 할인율별 수익성 분석

## 요약

할인을 크게 하면 판매가 늘어 이익도 늘 것이라는 가설을 세우고, 할인율에 따라 이익이 어떻게 달라지는지 분석했습니다.

- 가설과 반대로, 할인율 20%를 넘는 주문에서 **13.5만 달러 손실**이 나서 이익이 42.2만 달러에서 28.6만 달러로 줄었습니다.
- **결론:** 할인율을 최대 20%로 제한하는 것을 제안합니다. 20%를 넘는 큰 할인과 손실이 테이블 카테고리와 Central 지역에 몰려 있어, 이 두 곳부터 적용하면 효과가 가장 큽니다.

## 데이터

[Sample Superstore dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) (Kaggle). 주문 항목 9,994건, 주문 5,009건, 2014년 1월–2017년 12월.

## 쿼리

분석은 [`sql/`](sql) 폴더의 쿼리 9개로 했습니다(SQLite). 핵심은 할인율 구간별 이익을 계산한 [`03_discount_bands.sql`](sql/03_discount_bands.sql)이고, 모든 쿼리의 결과는 [`results.md`](results.md)에 있습니다.

```sql
SELECT
    CASE
        WHEN discount = 0    THEN '1) 0%'
        WHEN discount <= 0.2 THEN '2) 1-20%'
        WHEN discount <= 0.4 THEN '3) 21-40%'
        ELSE                      '4) over 40%'
    END                                                           AS discount_band,
    ROUND(SUM(sales), 0)                                          AS sales,
    ROUND(SUM(profit), 0)                                         AS profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 1)                    AS margin_pct,
    ROUND(100.0 * AVG(CASE WHEN profit < 0 THEN 1 ELSE 0 END), 1) AS loss_line_pct
FROM orders
GROUP BY discount_band
ORDER BY discount_band;
```

## 결과 및 제안

**가설과 반대였습니다. 할인율 20%를 넘는 주문은 매출의 16%인데 13.5만 달러 손실을 냅니다. 나머지 주문이 번 이익은 42.2만 달러인데, 이 손실 때문에 최종 이익이 28.6만 달러로 줄었습니다.**

| 할인율 | 매출 비중 | 이익 | 이익률 | 손실 난 주문 비율 |
|---|---|---|---|---|
| 0% | 47.4% | $320,988 | 29.5% | 0% |
| 1–20% | 36.9% | $100,785 | 11.9% | 14% |
| 21–40% | 10.2% | −$35,817 | −15.3% | 90% |
| 40% 초과 | 5.6% | −$99,559 | −77.4% | 100% |

경계가 뚜렷합니다. 할인율 20%까지는 이익이 나지만, 20%를 넘으면 열 건 중 아홉 건이 손실이고, 40%를 넘으면 전부 손실입니다.

**제안:** 할인 상한을 20%로 두고, 큰 할인이 몰린 곳부터 적용합니다.

- **테이블**(−$17,725, 평균 할인 26%)과 **책장**(−$3,473, 21%)은 매출 규모가 큰 하위 카테고리 중 전체적으로 손실이 나는 유일한 두 곳입니다.
- **Central 지역**은 평균 할인이 24%로 가장 높고 이익률은 7.9%로 가장 낮습니다. 그 안에서 텍사스(−$25,729)와 일리노이(−$12,608)의 손실이 가장 크고, 평균 할인은 37–39%입니다.
- 손실이 가장 큰 제품은 Cubify CubeX 3D 프린터로, 평균 53% 할인에 팔렸습니다(−$8,880).

### 그 밖의 결과

- **성장:** 매출은 2016년 29.5%, 2017년 20.4% 늘었고, 이익은 매년 늘어 $49,544에서 $93,439가 됐습니다.
- **배송:** 배송 방식별 이익률은 12.1–13.9%로 전체 이익률(12.5%)과 비슷해, 배송 방식에 따라 이익률이 크게 달라지지는 않았습니다. 다만 데이터에 배송비가 따로 없어서 배송 비용 자체는 확인할 수 없습니다.

## 한계

- 이 데이터는 큰 할인이 손실을 낸다는 것은 보여주지만, 왜 그런 할인을 했는지는 알려주지 않습니다. 재고 정리용 할인이었을 수도 있으므로, 20% 상한은 규칙으로 정하기 전에 시험해 봐야 합니다.
- 이익은 주문 항목 단위로만 봤고, 할인받은 첫 주문이 재구매로 이어졌는지 같은 이후 효과는 포함하지 않았습니다.

## 실행 방법

```bash
pip install pandas tabulate
python run_queries.py
```

CSV를 메모리 안의 SQLite `orders` 테이블로 불러온 뒤 `sql/` 폴더의 쿼리를 순서대로 실행하고, 결과를 화면에 출력하면서 `results.md`로 저장합니다.

## 대시보드

같은 데이터로 Google Looker Studio 대시보드도 만들었습니다: [Superstore Dashboard](https://lookerstudio.google.com/reporting/419d9461-5c52-4128-b320-9c12e1414a10)

![대시보드](assets/Superstore_Performance_Dashboard-images-0.jpg)
