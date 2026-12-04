[English](README.md) | [한국어](README.ko.md)

# Online Store Background Colour A/B Test

## Summary

Tested whether changing an online store's background from white to black changes how users behave. The dataset's original question was "do people stay longer and view more pages with a black background?"

- Contrary to that hypothesis, page views and time on site were the same in both groups.
- Instead, purchase conversion rose from **5.4% to 14.1%** (+8.7 pp, statistically significant), on desktop and mobile and in every region.
- Among people with similar page views and time on site, the black background group still converted about 2–3 times as often.
- **Conclusion:** on purchase conversion, the black background is clearly better. But the data only has page views, time on site and conversion, so metrics it does not include, such as revenue and return visits, should be checked before deciding. They are listed under "Result and recommendation" below.

## Data

[AB Testing Practice](https://www.kaggle.com/datasets/adarsh0806/ab-testing-practice) (Kaggle, 2024). 5,000 users.

According to the dataset description, it is synthetic data generated with NumPy random sampling, emulating visits to an imaginary UK retail website.

**How conversion is read:** the data defines conversion as "completed a desired action", such as a purchase or a sign-up. Because the site is a retail website, this analysis reads conversion as a **purchase**.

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

### 1. Data checks

Before looking at results, I checked the data for problems.

| Check | Result |
|---|---|
| Duplicate user IDs | None (all 5,000 are unique) |
| Missing values | None |
| Group split | A 2,519 / B 2,481, consistent with 50:50 (p = 0.59) |

The group split matters because a split that differs from the intended ratio can point to a bug in how users were assigned.

These checks matter even more here. As shown below, the conversion gap is 2.6 times, which is very large for a background colour change. On a real service, a result like this should first be treated as a possible data or tracking error. The checks above found no such problem in this data.

### 2. Were the groups split evenly?

If one group happened to get more of a certain kind of user, a difference in results could come from who was in the group rather than from the colour. So I compared the device and region mix of the two groups.

| | A | B |
|---|---|---|
| Mobile share | 50.6% | 47.8% |
| England | 24.1% | 25.8% |
| Northern Ireland | 24.4% | 25.3% |
| Scotland | 26.6% | 24.6% |
| Wales | 25.0% | 24.3% |

The groups are similar. The mobile share differs by about 3 pp, but as the device results below show, B converts about equally better on desktop and on mobile separately, so this does not change the conclusion.

### 3. The original question: did people stay longer and view more?

| | A | B | Difference |
|---|---|---|---|
| Avg page views | 7.6 | 7.5 | Not significant (p = 0.44) |
| Avg time on site (s) | 242 | 243 | Not significant (p = 0.64) |

Average page views and time on site did not differ between groups (t-test), so the original hypothesis, "a black background makes people stay longer and view more", is not supported.

### 4. Purchase conversion

| | A (white) | B (black) |
|---|---|---|
| Users | 2,519 | 2,481 |
| Purchases | 136 | 349 |
| Purchase conversion | 5.4% | 14.1% |

Unlike time on site and page views, purchase conversion differed a lot. A two-proportion test (`prop.test`) gives a difference of 8.7 pp with a 95% confidence interval of 7.0 to 10.3 pp (p < 2.2e-16). Even the low end of that interval is a large lift over the 5.4% baseline.

![Purchase conversion by group](assets/conversion_rate_by_group.png)

### 5. By device

| Device | A | B | Lift |
|---|---|---|---|
| Desktop | 5.9% | 13.9% | +8.0 pp |
| Mobile | 4.9% | 14.2% | +9.3 pp |

Mobile shows a slightly larger lift, but a logistic regression with a `Group × Device` interaction finds no significant difference between devices (p = 0.32). The fair reading is that the black background works about equally well on both.

### 6. By region

| Region | A | B | Lift |
|---|---|---|---|
| England | 6.9% | 14.7% | +7.8 pp |
| Northern Ireland | 5.1% | 11.5% | +6.4 pp |
| Scotland | 4.9% | 15.1% | +10.1 pp |
| Wales | 4.8% | 15.1% | +10.3 pp |

B converts better in every region.

### 7. With the same page views and time on site, did B still convert more?

Section 3 showed equal averages, but equal averages can still hide different mixes. If group B had both more heavy browsers and more light browsers, the averages could match while the heavy browsers pushed conversion up. To check that the conversion gap really comes from the background colour, I split page views and time on site into four bands of roughly equal size and compared the two groups within each band.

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

B converts about 2–3 times as often in every band. In a logistic regression that includes page views and time on site, the background effect stays significant (p < 0.001), while page views and time on site show no link to conversion. In other words, even with the same page views and time on site, the black background group converts more.

## Result and recommendation

- The black background raised purchase conversion by **8.7 percentage points** (95% CI: 7.0 to 10.3 pp), about **2.6 times** the white version.
- That is about **870 more purchases per 10,000 users**.
- The effect pointed the same way for every device and region.
- Page views and time on site did not rise, and among people with similar page views and time on site, B still converted more.

**Recommendation:** on purchase conversion, the black background wins. But the only user behaviour this data shows is page views, time on site and conversion, which is not enough on its own to redesign the site. These would make the decision clearer:

- **Average order value:** more purchases with smaller baskets could leave revenue flat.
- **Repeat purchase rate (retention):** whether first-time buyers come back shows the long-term effect.
- **Cart abandonment rate:** whether fewer people leave items in the cart shows which step of the funnel the colour affects.
- **By acquisition channel:** whether the effect differs for users from ads, search or social shows where marketing spend works best.
- **New vs returning users:** whether the effect holds for existing users as well as first-time visitors.
- **Timing and test length:** whether the effect only appeared in a particular period, such as a sale season, or was a short-lived novelty, needs data over a longer period.

## Limitations

- The data defines conversion as a desired action such as a purchase or sign-up; this analysis reads it as a purchase.
- The only user behaviour in the data is page views, time on site and conversion. Order value, repeat purchases and acquisition channel are not included.
- The data was generated with NumPy random sampling, so the lack of any link between page views or time on site and conversion may simply come from each value being generated separately. It should not be read as a real user behaviour pattern.
- A 2.6-times lift from a background colour alone is rarely seen on real services. On a real store the effect would most likely be much smaller.
- Several tests were run (by device, region and band), so some could be significant by chance. All of them point the same way by a wide margin, so the conclusion does not change.

## How to run

```bash
# from this folder; needs R with dplyr, tidyr, ggplot2, scales
Rscript scripts/analysis.R
```

The script prints every number above and saves the chart to `assets/conversion_rate_by_group.png`.
