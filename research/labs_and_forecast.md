# Lab-internal estimate and 2027 forecast (2026-12-12)

## Lab-internal safety spend
No lab publishes this number. The estimate is headcount x loaded cost. All inputs are in `src/aggregate.py`.

| Input | Low | Central | High | Source |
|---|---|---|---|---|
| Dedicated safety FTE, 2025 | 110 | 220 | 440 | McAleese census 2025: Anthropic 40, GDM 30+10, OpenAI 15+10, Meta 5. Multipliers are assumptions |
| Base pay | $300k | $300k | $300k | Median H-1B filing, "Member of Technical Staff", Anthropic + OpenAI (`data/clean/h1b.csv`) |
| Loaded cost multiplier | 1.4 | 2.0 | 3.5 | benefits only / + equity / + equity at current valuations and compute |
| Result, 2025 | $46M | $132M | $462M | |

- Earlier years are scaled back at 21%/yr (census growth rate of technical safety FTEs).
- The census counts only dedicated teams. Its author says this undercounts labs. A commenter says GDM safety is 40+.
- xAI, Microsoft, Amazon are not in the census. They are not counted.
- Compute for safety research is not separately visible. The high case covers part of it.
- This is the weakest number in the study. Treat the range, not the point.

## Totals with labs (committed view, $M 2025)
| Year | Low | Central | High |
|---|---|---|---|
| 2023 | 106 | 364 | 685 |
| 2024 | 258 | 441 | 751 |
| 2025 | 424 | 608 | 970 |
| 2026 | 895 | 1,260 | 1,768 |

## 2027 forecast
Script: `src/forecast.py`. Funded money (philanthropy + government) is forecast. Labs grow at 21%.

### Backtest (central series, origins 2018-2023, horizons 1-3 years, n=18 each)
| Method | Median abs. error | Median bias |
|---|---|---|
| log-linear trend | 40% | -35% |
| 3-year CAGR | 70% | -9% |
| last value (naive) | 67% | -66% |

- Log-linear trend wins. All methods under-predicted: the field grew faster than its own past trend.
- So the point forecast is likely low. The bootstrap median is the better central guess.

### 2027 result ($M 2025)
| Estimate | Funded point | Funded p10 | Funded p50 | Funded p90 | Labs | Total (point) |
|---|---|---|---|---|---|---|
| Low | 858 | 858 | 1,447 | 2,487 | 68 | 925 |
| Central | 1,334 | 1,334 | 1,598 | 2,682 | 193 | 1,528 |
| High | 1,750 | 722 | 1,665 | 4,004 | 676 | 2,427 |

- Central total 2027: about $1.5B (point) to $1.8B (p50 + labs). 80% band for funded money: $1.3B to $2.7B.
- Interval method: resample the last five yearly log growth rates. Only five rates exist, so the band is rough.
- High p10 is below 2026 because the high series contains the 2022 FLI transfer spike and its fall.

### Known upside not in the model
- OpenAI Foundation (~$130B equity, stated AI resilience program > $130M). No grant records yet.
- US CAISI FY2027 request $28M (vs $11M enacted FY2026). Not enacted.
- 2026 is one funder's commitment (CG > $1B). The 2027 forecast depends heavily on it.
