[English](README.md) | [한국어](README.ko.md)

# Online Store Background Colour A/B Test

## Summary

Tested whether changing an online store's site-wide background from white to black changes the purchase conversion rate.

- The black background raised purchase conversion from **5.4% to 14.1%** (+8.7 pp, statistically significant).
- The effect held on desktop and mobile and in every region.
- Among people with similar page views and time on site, the black background group still converted about 2–3 times as often. The extra purchases did not come from more browsing.
- **Conclusion:** on purchase conversion alone, the black background is clearly better. But the only customer behaviour in the data is page views, time on site and purchase, so order value and repeat purchase rate should be checked before deciding.

## Data

[AB Testing Practice](https://www.kaggle.com/datasets/adarsh0806/ab-testing-practice) (Kaggle, 2024). Synthetic data, 5,000 users.

**Assumption:** the data does not say what kind of site this is or what counts as a conversion. This analysis treats it as a site-wide background change on an **online store**, and reads conversion as a **purchase**.

| Column | Description |
|---|---|
| `User ID` | Unique user ID |
| `Group` | A: white background (control) / B: black background (variant) |
| `Page Views` | Pages viewed in the session |
| `Time Spent` | Seconds on the site |
| `Conversion` | Converted or not (Yes/No); treated here as purchased or not |
| `Device` | Mobile / Desktop |
| `Location` | UK region (England, Scotland, Wales, Northern Ireland) |

## Analysis

### 1. Were the groups split evenly?

If one group happened to get more of a certain kind of shopper, a difference in conversion could come from who was in the group rather than from the colour. So I first compared the device and region mix of the two groups.

| | A | B |
|---|---|---|
| Mobile share | 50.6% | 47.8% |
| England | 24.1% | 25.8% |
| Northern Ireland | 24.4% | 25.3% |
| Scotland | 26.6% | 24.6% |
| Wales | 25.0% | 24.3% |

The groups are similar. The mobile share differs by about 3 pp, but as the device results below show, B converts about equally better on desktop and on mobile separately, so this does not change the conclusion.

### 2. Purchase conversion and significance

A two-proportion test (`prop.test`) gives a difference of 8.7 pp with a 95% confidence interval of 7.0 to 10.3 pp. Even the low end of that interval is a large lift over the 5.4% baseline.

### 3. By device

| Device | A | B | Lift |
|---|---|---|---|
| Desktop | 5.9% | 13.9% | +8.0 pp |
| Mobile | 4.9% | 14.2% | +9.3 pp |

Mobile shows a slightly larger lift, but a logistic regression with a `Group × Device` interaction finds no significant difference between devices (p = 0.32). The fair reading is that the black background works about equally well on both.

### 4. By region

| Region | A | B | Lift |
|---|---|---|---|
| England | 6.9% | 14.7% | +7.8 pp |
| Northern Ireland | 5.1% | 11.5% | +6.4 pp |
| Scotland | 4.9% | 15.1% | +10.1 pp |
| Wales | 4.8% | 15.1% | +10.3 pp |

B converts better in every region.

### 5. Did browsing change too?

| | A | B | Difference |
|---|---|---|---|
| Avg page views | 7.6 | 7.5 | Not significant (p = 0.44) |
| Avg time on site (s) | 242 | 243 | Not significant (p = 0.64) |

On average both groups viewed about the same number of pages for about the same time. Averages alone are not enough, so I also compared people with similar page views and time on site.

| Page views | A | B |
|---|---|---|
| 1–4 | 6.3% | 14.0% |
| 5–8 | 5.3% | 14.7% |
| 9–11 | 4.9% | 15.3% |
| 12–14 | 4.8% | 11.9% |

| Time on site (s) | A | B |
|---|---|---|
| 40–137 | 5.4% | 13.5% |
| 138–243 | 5.1% | 14.8% |
| 244–346 | 5.3% | 14.9% |
| 347–449 | 5.8% | 13.0% |

B converts about 2–3 times as often in every band. In a logistic regression that includes page views and time on site, the background effect stays significant (p < 0.001), while page views and time on site show no link to conversion. In other words, even when the number of pages viewed and the time on site are the same, the black background group converts more.

## Result and recommendation

| | A (white) | B (black) |
|---|---|---|
| Shoppers | 2,519 | 2,481 |
| Purchases | 136 | 349 |
| Purchase conversion | 5.4% | 14.1% |

- The black background raised purchase conversion by **8.7 percentage points** (95% CI: 7.0 to 10.3 pp), about **2.6 times** the white version.
- That is about **870 more purchases per 10,000 visitors**.
- The effect pointed the same way for every device and region.
- Among people with similar page views and time on site, B still converted more.

**Recommendation:** on purchase conversion, the black background wins. But the only customer behaviour this data shows is page views, time on site and purchase, which is not enough on its own to redesign the site. These would make the decision clearer:

- **Average order value:** more purchases with smaller baskets could leave revenue flat.
- **Repeat purchase rate (retention):** whether first-time buyers come back shows the long-term effect.
- **Cart abandonment rate:** whether fewer people leave items in the cart shows which step of the funnel the colour affects.
- **By acquisition channel:** whether the effect differs for shoppers from ads, search or social shows where marketing spend works best.
- **New vs returning customers:** whether the effect holds for existing customers as well as first-time visitors.

![Purchase conversion by group](assets/conversion_rate_by_group.png)

## Limitations

- The data does not define the site or the conversion, so this analysis assumes an online store and a purchase.
- The only customer behaviour in the data is page views, time on site and purchase. Order value, repeat purchases and acquisition channel are not included.
- This is a Kaggle practice dataset, so the size of the effect may differ on a real store.

## How to run

```bash
# from this folder; needs R with dplyr, tidyr, ggplot2, scales
Rscript scripts/analysis.R
```

The script prints every number above and saves the chart to `assets/conversion_rate_by_group.png`.
