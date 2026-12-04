[English](README.md) | [한국어](README.ko.md)

# Website Background Colour A/B Test

## Summary

Tested whether changing a website's background from white to black changes the conversion rate.

- The black background raised conversion from **5.4% to 14.1%** (+8.7 pp, statistically significant).
- The effect held on desktop and mobile and in every region.
- **Conclusion:** on conversion alone, the black background is clearly better. But this looks at one factor and one outcome, so the decision should also weigh order value, bounce rate and return visits.

## Data

[AB Testing Practice](https://www.kaggle.com/datasets/adarsh0806/ab-testing-practice) (Kaggle, 2024). Synthetic data, 5,000 users.

| Column | Description |
|---|---|
| `User ID` | Unique user ID |
| `Group` | A: white background (control) / B: black background (variant) |
| `Page Views` | Pages viewed in the session |
| `Time Spent` | Seconds on the site |
| `Conversion` | Converted or not (Yes/No) |
| `Device` | Mobile / Desktop |
| `Location` | UK region (England, Scotland, Wales, Northern Ireland) |

## Analysis

### 1. Were the groups split evenly?

If one group happened to get more of a certain kind of user, a difference in conversion could come from who was in the group rather than from the colour. So I first compared the device and region mix of the two groups.

| | A | B |
|---|---|---|
| Mobile share | 50.6% | 47.8% |
| England | 24.1% | 25.8% |
| Northern Ireland | 24.4% | 25.3% |
| Scotland | 26.6% | 24.6% |
| Wales | 25.0% | 24.3% |

The groups are similar. The mobile share differs by about 3 pp, but as the device results below show, B converts about equally better on desktop and on mobile separately, so this does not change the conclusion.

### 2. Conversion rate and significance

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

## Result and recommendation

| | A (white) | B (black) |
|---|---|---|
| Users | 2,519 | 2,481 |
| Conversions | 136 | 349 |
| Conversion rate | 5.4% | 14.1% |

- The black background raised the conversion rate by **8.7 percentage points** (95% CI: 7.0 to 10.3 pp), about **2.6 times** the white version.
- The difference is statistically significant (two-proportion test, p < 2.2e-16).
- In practical terms: about **870 more conversions per 10,000 visitors**.
- The effect held in every segment checked: desktop and mobile, and all four UK regions.

**Recommendation:** on conversion, the black background wins. But this analysis looks at a single factor, the background colour, and a single outcome, conversion, which is not enough on its own to change a design. These would make the decision clearer:

- **Order value and revenue:** more conversions with smaller orders could leave revenue flat.
- **Bounce rate and return visits:** a dark background can tire the eyes and keep some users from coming back.
- **A longer period:** to tell a short-lived novelty effect from a lasting one.
- **Other UI elements:** text and button colours that change with the background should be tested separately.

![Conversion rate by group](assets/conversion_rate_by_group.png)

## Limitations

- Only the background colour and conversion are covered. Revenue, bounce rate and return visits are not in the data.
- This is a Kaggle practice dataset, so the size of the effect may differ on a real service.

## How to run

```bash
# from this folder; needs R with dplyr, tidyr, ggplot2, scales
Rscript scripts/analysis.R
```

The script prints every number above and saves the chart to `assets/conversion_rate_by_group.png`.
