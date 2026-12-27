# Customer Win-back

**Which customers are we about to lose, how much money is at stake, and who should sales call first this week?**

Every Monday this pipeline gives the sales manager a short list of large customers who are overdue compared with their own buying habits, with the largest at the top.

## What I found

I replayed 40 past Mondays (Dec 2010 to Sep 2011) and checked who ordered in the following 90 days.

| Large customers | Did not order again within 90 days |
|---|---|
| Flagged for the first time | **20%** |
| Other large customers in the same weeks | **9%** |

| Flagged and away for | Did not order again within 90 days |
|---|---|
| 30-59 days | 15% |
| 60-119 days | **50%** |
| 120-180 days | 76% |

**Recommendation: call before day 60.** After that, half of them did not order again within 90 days.

An average weekly list has 14 customers, who spent about £308K in the previous 12 months.

## Definitions

| Term | Meaning |
|---|---|
| Large customer | One of the 100 customers who spent the most in the last 12 months |
| Overdue | Away for more than twice their usual gap between orders (median), and for 30 to 180 days |
| Revenue at risk | What the customer spent in the last 12 months |

Example: a customer who orders every 7 days and has been away for 32 days is overdue. One who orders every 60 days and has been away for 50 is not.

## How it works

```
weekly CSV files -> raw -> staging -> core (star schema) -> mart (weekly list) -> Power BI
```

- **Incremental load:** an audit table remembers each loaded file, so a run loads only the new weeks. The rows and the file name are saved in one transaction.
- **No silent deletes:** each of the 1,067,371 raw rows is kept with a reason if it is rejected. 775,540 are clean.
- **A rule that mattered:** a £168,000 order was cancelled 12 minutes later. Orders cancelled in full within an hour do not count as purchases.
- **No data leakage:** each list uses only orders placed before its date. A test covers this.
- **Safe rebuild:** all tables after `raw` are rebuilt in one transaction, then checked. If a check fails, the old tables stay.

## Dashboard

- **Weekly call list:** who to call this week, the revenue at risk, and how urgent each customer is.
- **Does the list work?** The test results, the rules for the list, and what the study does not prove.

## Limits

- The data is historical (Online Retail II, UCI, 2009 to 2011). It is replayed week by week.
- The study shows which customers are at risk, not that a call brings them back. That needs an A/B test.
- The absence table counts the same customer in several weeks: 545 cases come from 75 customers.
- Simply being away for 30 to 180 days is already a warning sign: 30% of large customers who were away that long but still within their habit did not return, against 39% on the list.
- About 227,000 rows have no customer number, so those buyers can never appear on the list.

## Run it

You need Docker. Copy `.env.example` to `.env` and set a password. Download [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) and put `online_retail_II.xlsx` in `data/source/`. Then:

```bash
docker compose up -d --build --wait
docker compose exec pipeline python scripts/split_weeks.py
docker compose exec pipeline python src/run_pipeline.py
docker compose exec pipeline python -m pytest tests -v -p no:cacheprovider
```

Splitting the Excel file takes a few minutes. For the dashboard, open `powerbi/CustomerWinback.pbip` in Power BI Desktop and refresh.
