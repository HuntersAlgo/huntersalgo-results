<p align="center">
  <img src="assets/banner.svg" alt="HuntersAlgo published test files: every trade log behind the results page. Published tests are hypothetical, not live returns." width="100%">
</p>

<p align="center">
  <a href="https://huntersalgo.com/">huntersalgo.com</a> ·
  <a href="https://huntersalgo.com/results">Results page</a> ·
  <a href="https://github.com/HuntersAlgo/huntersalgo-setup">Setup docs</a> ·
  <a href="https://github.com/HuntersAlgo/risk-calculators">Risk calculators</a> ·
  <a href="https://github.com/HuntersAlgo/hunterstrike-playbook">HunterStrike playbook</a> ·
  <a href="https://huntersalgo.com/discord">Discord</a>
</p>

# HuntersAlgo published test files

The trade logs behind the figures on the [HuntersAlgo results page](https://huntersalgo.com/results), in one place so they can be downloaded and checked.

**Every file here is a hypothetical result.** None of it is a live trading record, and none of it is a customer's account. The V3.2 and V3.1 files and the HunterBreakOut file come from NinjaTrader 8 Strategy Analyzer backtests. The HunterML files come from market replay and Strategy Analyzer runs.

All 83 files are byte-identical copies of the ones served at `huntersalgo.com/results/`.

## Quick start

```
git clone https://github.com/HuntersAlgo/huntersalgo-results.git
cd huntersalgo-results
python scripts/check_results.py
```

Python 3.9 or later, nothing to install. The script recounts every V3.2, V3.1, HunterML and HunterBreakOut file, adds up the `Profit` column, and fails if a trade count, net figure or total in this README does not match the files. It only reads them. The same check, plus a link check, runs on every push and pull request.

## Start with one file

**[HunterFlare on GC, 2-minute bars, V3.2](v32/hunterflare/hunterflare-gc-2min-trades.csv)**: 181 trades from 1 May to 30 Oct 2026, $39,930 net on one GC contract, profit factor 1.78, max drawdown ($5,510).

- **Best case, not typical.** It is the highest-net of the 32 V3.2 templates. The same strategy made $4,185 over 253 trades on YM.
- **In-sample.** The V3.2 settings were chosen on data that includes these six months, and V3.2 has no holdout year.
- **No costs.** One contract, commission and slippage off, so every one of the 181 trades would pay both in real trading.
- **Backtest, not execution.** Strategy Analyzer on minute bars, not fills on a live account.

## What is in here

| Folder | Files | What it is |
| --- | --- | --- |
| [`hunterml/trades/`](hunterml/trades) | 10 CSV | One row per trade for each of the ten HunterML templates |
| [`hunterml/excursions/`](hunterml/excursions) | 10 CSV | The same trades with exit price, MAE, MFE, stop and target |
| [`v32/`](v32) | 32 CSV | One Strategy Analyzer trade log per V3.2 template, seven strategies, 1 May to 30 Oct 2026 |
| [`v31/`](v31) | 30 CSV | One Strategy Analyzer trade log per V3.1 template, seven strategies, 29 Mar to 30 Sep 2026 |
| [`hunterbreakout/`](hunterbreakout) | 1 JSON | The April 2026 HunterBreakOut backtest trade log |
| [`analysis/`](analysis) | Script, 3 charts | Summary table, cumulative result, drawdown and excursion charts built from the HunterML CSVs |
| [`scripts/`](scripts) | 2 scripts | The README and link checks described above |

## V3.2 templates (22 November 2026)

The current template set, made for strategy build v4.2.0: sixteen templates on seven strategies, HunterKillShot, HunterEMA, HunterFlare, HunterICT, Hunter3BP, HunterGC and HunterBreakOut, each with a micro version that uses one tenth of the full-size dollar limits. HunterBreakOut on NQ 60 min is new. HunterGC moves from 1 min to 3 min bars with entries 08:30 to 12:00. HunterEMA YM 60 min and HunterKillShot NQ 10 min get entry windows. The V3.1 templates stay available next to V3.2, and both sets run on v4.2.0. The template files themselves are part of the subscription and are not published here.

Each file below is the NinjaTrader 8 Strategy Analyzer trade log of one template over 1 May to 30 Oct 2026: minute bars, one contract, commission and slippage off, Eastern time, strategy build v4.2.0. The sixteen full-size templates made $241,330 together and the sixteen micro templates $18,957.25, across 2,711 trades in all 32 logs. **These six months are in-sample.** The V3.2 settings were chosen on data that includes them, and the V3.2 set has no holdout year, so read these figures as the settings at their best. The same figures, with the summary screenshots, are on the [results page](https://huntersalgo.com/results).

| Strategy | Instrument | Bars | Trades | Net | Profit factor | Max drawdown | File |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Hunter3BP | NQ 12-26 | 4 min | 14 | $8,715 | 2.42 | ($2,865) | [trades](v32/hunter3bp/hunter3bp-nq-4min-trades.csv) |
| Hunter3BP | MNQ 12-26 | 4 min | 13 | $69 | 1.07 | ($540) | [trades](v32/hunter3bp/hunter3bp-mnq-4min-trades.csv) |
| Hunter3BP | ES 12-26 | 15 min | 23 | $6,125 | 1.97 | ($1,762.50) | [trades](v32/hunter3bp/hunter3bp-es-15min-trades.csv) |
| Hunter3BP | MES 12-26 | 15 min | 23 | $491.25 | 1.66 | ($250) | [trades](v32/hunter3bp/hunter3bp-mes-15min-trades.csv) |
| HunterBreakOut | NQ 12-26 | 60 min | 40 | $34,565 | 2.54 | ($5,910) | [trades](v32/hunterbreakout/hunterbreakout-nq-60min-trades.csv) |
| HunterBreakOut | MNQ 12-26 | 60 min | 40 | $3,306.50 | 2.45 | ($596) | [trades](v32/hunterbreakout/hunterbreakout-mnq-60min-trades.csv) |
| HunterBreakOut | ES 12-26 | 60 min | 64 | $3,612.50 | 1.13 | ($7,775) | [trades](v32/hunterbreakout/hunterbreakout-es-60min-trades.csv) |
| HunterBreakOut | MES 12-26 | 60 min | 63 | $366.25 | 1.13 | ($776.25) | [trades](v32/hunterbreakout/hunterbreakout-mes-60min-trades.csv) |
| HunterEMA | GC 12-26 | 15 min | 71 | $34,220 | 2.15 | ($6,330) | [trades](v32/hunterema/hunterema-gc-15min-trades.csv) |
| HunterEMA | MGC 12-26 | 15 min | 69 | $3,325 | 2.14 | ($529) | [trades](v32/hunterema/hunterema-mgc-15min-trades.csv) |
| HunterEMA | NQ 12-26 | 30 min | 138 | $6,600 | 1.93 | ($960) | [trades](v32/hunterema/hunterema-nq-30min-trades.csv) |
| HunterEMA | MNQ 12-26 | 30 min | 139 | $652 | 1.91 | ($124) | [trades](v32/hunterema/hunterema-mnq-30min-trades.csv) |
| HunterEMA | YM 12-26 | 60 min | 99 | $2,275 | 1.11 | ($3,180) | [trades](v32/hunterema/hunterema-ym-60min-trades.csv) |
| HunterEMA | MYM 12-26 | 60 min | 99 | $156 | 1.07 | ($316.50) | [trades](v32/hunterema/hunterema-mym-60min-trades.csv) |
| HunterFlare | GC 12-26 | 2 min | 181 | $39,930 | 1.78 | ($5,510) | [trades](v32/hunterflare/hunterflare-gc-2min-trades.csv) |
| HunterFlare | MGC 12-26 | 2 min | 157 | $2,151 | 1.44 | ($595) | [trades](v32/hunterflare/hunterflare-mgc-2min-trades.csv) |
| HunterFlare | YM 12-26 | 2 min | 253 | $4,185 | 1.09 | ($4,560) | [trades](v32/hunterflare/hunterflare-ym-2min-trades.csv) |
| HunterFlare | MYM 12-26 | 2 min | 250 | $183 | 1.04 | ($1,062) | [trades](v32/hunterflare/hunterflare-mym-2min-trades.csv) |
| HunterFlare | ES 12-26 | 15 min | 33 | $3,375 | 1.68 | ($1,537.50) | [trades](v32/hunterflare/hunterflare-es-15min-trades.csv) |
| HunterFlare | MES 12-26 | 15 min | 28 | $213.75 | 1.43 | ($222.50) | [trades](v32/hunterflare/hunterflare-mes-15min-trades.csv) |
| HunterGC | GC 12-26 | 3 min | 43 | $15,650 | 2.52 | ($1,800) | [trades](v32/huntergc/huntergc-gc-3min-trades.csv) |
| HunterGC | MGC 12-26 | 3 min | 45 | $1,285 | 2.00 | ($186) | [trades](v32/huntergc/huntergc-mgc-3min-trades.csv) |
| HunterICT | GC 12-26 | 4 min | 26 | $26,480 | 4.15 | ($3,160) | [trades](v32/hunterict/hunterict-gc-4min-trades.csv) |
| HunterICT | MGC 12-26 | 4 min | 32 | $2,374 | 3.76 | ($232) | [trades](v32/hunterict/hunterict-mgc-4min-trades.csv) |
| HunterICT | YM 12-26 | 45 min | 1 | $315 | no losses | $0 | [trades](v32/hunterict/hunterict-ym-45min-trades.csv) |
| HunterICT | MYM 12-26 | 45 min | 4 | $170 | no losses | $0 | [trades](v32/hunterict/hunterict-mym-45min-trades.csv) |
| HunterKillShot | NQ 12-26 | 10 min | 214 | $34,530 | 1.19 | ($28,940) | [trades](v32/hunterkillshot/hunterkillshot-nq-10min-trades.csv) |
| HunterKillShot | MNQ 12-26 | 10 min | 207 | $2,906 | 1.16 | ($2,344) | [trades](v32/hunterkillshot/hunterkillshot-mnq-10min-trades.csv) |
| HunterKillShot | ES 12-26 | 30 min | 46 | $10,662.50 | 1.35 | ($10,875) | [trades](v32/hunterkillshot/hunterkillshot-es-30min-trades.csv) |
| HunterKillShot | MES 12-26 | 30 min | 45 | $1,197.50 | 1.42 | ($1,021.25) | [trades](v32/hunterkillshot/hunterkillshot-mes-30min-trades.csv) |
| HunterKillShot | GC 12-26 | 20 min | 128 | $10,090 | 1.15 | ($7,630) | [trades](v32/hunterkillshot/hunterkillshot-gc-20min-trades.csv) |
| HunterKillShot | MGC 12-26 | 20 min | 123 | $111 | 1.02 | ($1,495) | [trades](v32/hunterkillshot/hunterkillshot-mgc-20min-trades.csv) |

## V3.1 templates (26 October 2026)

The template set before V3.2, still available next to it, for seven of the rule-based strategies: HunterKillShot, HunterEMA, HunterFlare, HunterICT, Hunter3BP, HunterGC and HunterBreakOut, each on one to three markets, each in a full-size and a micro version. The settings were tuned on 1 Oct 2024 to 30 Sep 2026 and then run on 1 Oct 2023 to 30 Sep 2024, a year not used for the tuning; the fifteen kept are the ones that made money in that year with a drawdown under three times the profit. Because that year decided which templates were kept, it is a check, not an unseen test. The template files themselves are part of the subscription and are not published here.

Each file below is the NinjaTrader 8 Strategy Analyzer trade log of one template over 29 Mar to 30 Sep 2026: minute bars, one contract, commission and slippage off, Eastern time. The same figures, with the summary screenshots, are on each strategy's results page, for example [HunterKillShot](https://huntersalgo.com/strategies/hunterkillshot/results). These six months sit inside the tuning window, so they show the settings at their best. The Oct 2023 to Sep 2024 total is on the [results page](https://huntersalgo.com/results); it is the fairer number, but because it chose the set it is not out-of-sample either.

| Strategy | Instrument | Bars | Trades | Net | Profit factor | Max drawdown | File |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Hunter3BP | NQ 12-26 | 4 min | 15 | $19,960 | 7.89 | ($1,400) | [trades](v31/hunter3bp/hunter3bp-nq-4min-trades.csv) |
| Hunter3BP | MNQ 12-26 | 4 min | 15 | $1,098.50 | 2.44 | ($540) | [trades](v31/hunter3bp/hunter3bp-mnq-4min-trades.csv) |
| Hunter3BP | ES 12-26 | 15 min | 26 | $12,437.50 | 3.33 | ($1,762.50) | [trades](v31/hunter3bp/hunter3bp-es-15min-trades.csv) |
| Hunter3BP | MES 12-26 | 15 min | 26 | $1,076.25 | 2.62 | ($202.50) | [trades](v31/hunter3bp/hunter3bp-mes-15min-trades.csv) |
| HunterBreakOut | ES 12-26 | 60 min | 61 | $17,875 | 2.08 | ($3,450) | [trades](v31/hunterbreakout/hunterbreakout-es-60min-trades.csv) |
| HunterBreakOut | MES 12-26 | 60 min | 60 | $1,091.25 | 1.56 | ($637.50) | [trades](v31/hunterbreakout/hunterbreakout-mes-60min-trades.csv) |
| HunterEMA | GC 12-26 | 15 min | 66 | $39,180 | 2.30 | ($5,210) | [trades](v31/hunterema/hunterema-gc-15min-trades.csv) |
| HunterEMA | MGC 12-26 | 15 min | 65 | $3,719 | 2.22 | ($529) | [trades](v31/hunterema/hunterema-mgc-15min-trades.csv) |
| HunterEMA | NQ 12-26 | 30 min | 142 | $6,640 | 1.90 | ($960) | [trades](v31/hunterema/hunterema-nq-30min-trades.csv) |
| HunterEMA | MNQ 12-26 | 30 min | 143 | $656 | 1.88 | ($124) | [trades](v31/hunterema/hunterema-mnq-30min-trades.csv) |
| HunterEMA | YM 12-26 | 60 min | 112 | $3,580 | 1.16 | ($4,495) | [trades](v31/hunterema/hunterema-ym-60min-trades.csv) |
| HunterEMA | MYM 12-26 | 60 min | 110 | $158 | 1.07 | ($581.50) | [trades](v31/hunterema/hunterema-mym-60min-trades.csv) |
| HunterFlare | GC 12-26 | 2 min | 176 | $30,890 | 1.56 | ($5,510) | [trades](v31/hunterflare/hunterflare-gc-2min-trades.csv) |
| HunterFlare | MGC 12-26 | 2 min | 141 | $1,277 | 1.26 | ($696) | [trades](v31/hunterflare/hunterflare-mgc-2min-trades.csv) |
| HunterFlare | YM 12-26 | 2 min | 252 | $5,130 | 1.12 | ($4,560) | [trades](v31/hunterflare/hunterflare-ym-2min-trades.csv) |
| HunterFlare | MYM 12-26 | 2 min | 251 | -$383 | 0.92 | ($1,062) | [trades](v31/hunterflare/hunterflare-mym-2min-trades.csv) |
| HunterFlare | ES 12-26 | 15 min | 32 | $5,025 | 2.46 | ($900) | [trades](v31/hunterflare/hunterflare-es-15min-trades.csv) |
| HunterFlare | MES 12-26 | 15 min | 29 | $323.75 | 1.82 | ($222.50) | [trades](v31/hunterflare/hunterflare-mes-15min-trades.csv) |
| HunterGC | GC 12-26 | 1 min | 32 | $19,180 | 2.70 | ($4,150) | [trades](v31/huntergc/huntergc-gc-1min-trades.csv) |
| HunterGC | MGC 12-26 | 1 min | 33 | $2,035 | 2.76 | ($348) | [trades](v31/huntergc/huntergc-mgc-1min-trades.csv) |
| HunterICT | GC 12-26 | 4 min | 54 | $39,420 | 3.20 | ($3,580) | [trades](v31/hunterict/hunterict-gc-4min-trades.csv) |
| HunterICT | MGC 12-26 | 4 min | 51 | $2,378 | 2.01 | ($548) | [trades](v31/hunterict/hunterict-mgc-4min-trades.csv) |
| HunterICT | YM 12-26 | 45 min | 13 | $1,425 | 3.16 | ($610) | [trades](v31/hunterict/hunterict-ym-45min-trades.csv) |
| HunterICT | MYM 12-26 | 45 min | 16 | $57 | 1.63 | ($81) | [trades](v31/hunterict/hunterict-mym-45min-trades.csv) |
| HunterKillShot | GC 12-26 | 20 min | 99 | $83,050 | 1.68 | ($13,910) | [trades](v31/hunterkillshot/hunterkillshot-gc-20min-trades.csv) |
| HunterKillShot | MGC 12-26 | 20 min | 114 | $7,952 | 1.65 | ($1,399) | [trades](v31/hunterkillshot/hunterkillshot-mgc-20min-trades.csv) |
| HunterKillShot | NQ 12-26 | 10 min | 226 | $71,205 | 1.38 | ($16,375) | [trades](v31/hunterkillshot/hunterkillshot-nq-10min-trades.csv) |
| HunterKillShot | MNQ 12-26 | 10 min | 256 | $3,590.50 | 1.15 | ($3,506.50) | [trades](v31/hunterkillshot/hunterkillshot-mnq-10min-trades.csv) |
| HunterKillShot | ES 12-26 | 30 min | 44 | $5,012.50 | 1.17 | ($9,412.50) | [trades](v31/hunterkillshot/hunterkillshot-es-30min-trades.csv) |
| HunterKillShot | MES 12-26 | 30 min | 42 | $170 | 1.06 | ($1,047.50) | [trades](v31/hunterkillshot/hunterkillshot-mes-30min-trades.csv) |

### `v32/` and `v31/<strategy>/<strategy>-<contract>-<bars>min-trades.csv`

The Strategy Analyzer Trades grid as NinjaTrader exports it: `Trade number`, `Instrument`, `Account`, `Strategy`, `Market pos.`, `Qty`, `Entry price`, `Exit price`, `Entry time`, `Exit time`, `Entry name`, `Exit name`, `Profit`, `Cum. net profit`, `Commission`, `Clearing Fee`, `Exchange Fee`, `IP Fee`, `NFA Fee`, `MAE`, `MFE`, `ETD`, `Bars`. Times are `dd/MM/yyyy HH:mm:ss` Eastern. Losses in `Profit` carry a minus sign, for example `-$390.00`. One contract per row; the commission and fee columns are zero because costs were off.

```python
import csv, glob

def money(s):
    s = s.replace("$", "").replace(",", "")
    return -float(s[1:-1]) if s.startswith("(") else float(s)

for path in sorted(glob.glob("v3*/*/*-trades.csv")):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    print(path, len(rows), "trades", round(sum(money(r["Profit"]) for r in rows), 2), "USD before costs")
```

The trade count and the sum match the Net columns above and the results pages. [`scripts/check_results.py`](scripts/check_results.py) checks that for every row.

## HunterML templates

Ten configurations of [HunterML](https://huntersalgo.com/strategies/hunterml), all on the NQ continuous contract, all over the same window. 2,796 logged trades in total.

| # | Configuration | Direction | Trades | First entry | Last entry | Files |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | Two-sided model, news hours blocked | Two-sided | 373 | 1 May 2026 | 26 Jun 2026 | [trades](hunterml/trades/template-01-trades.csv) · [excursions](hunterml/excursions/template-01-excursions.csv) |
| 02 | Two-sided baseline (control run) | Two-sided | 436 | 1 May 2026 | 26 Jun 2026 | [trades](hunterml/trades/template-02-trades.csv) · [excursions](hunterml/excursions/template-02-excursions.csv) |
| 03 | News hours blocked, tighter short stop (160) | Two-sided | 374 | 1 May 2026 | 26 Jun 2026 | [trades](hunterml/trades/template-03-trades.csv) · [excursions](hunterml/excursions/template-03-excursions.csv) |
| 04 | News hours blocked, wider short stop (180) | Two-sided | 373 | 1 May 2026 | 26 Jun 2026 | [trades](hunterml/trades/template-04-trades.csv) · [excursions](hunterml/excursions/template-04-excursions.csv) |
| 05 | Two-sided baseline, reproducibility rerun | Two-sided | 436 | 1 May 2026 | 26 Jun 2026 | [trades](hunterml/trades/template-05-trades.csv) · [excursions](hunterml/excursions/template-05-excursions.csv) |
| 06 | Two-sided best-net config, reproducibility rerun | Two-sided | 436 | 1 May 2026 | 26 Jun 2026 | [trades](hunterml/trades/template-06-trades.csv) · [excursions](hunterml/excursions/template-06-excursions.csv) |
| 07 | Conservative long-only profile (60/45) | Long only | 63 | 1 May 2026 | 25 Jun 2026 | [trades](hunterml/trades/template-07-trades.csv) · [excursions](hunterml/excursions/template-07-excursions.csv) |
| 08 | Conservative long-only profile, confirmation rerun | Long only | 63 | 1 May 2026 | 25 Jun 2026 | [trades](hunterml/trades/template-08-trades.csv) · [excursions](hunterml/excursions/template-08-excursions.csv) |
| 09 | Low-drawdown long-only profile | Long only | 121 | 1 May 2026 | 26 Jun 2026 | [trades](hunterml/trades/template-09-trades.csv) · [excursions](hunterml/excursions/template-09-excursions.csv) |
| 10 | Production candidate, low-drawdown long-only | Long only | 121 | 1 May 2026 | 26 Jun 2026 | [trades](hunterml/trades/template-10-trades.csv) · [excursions](hunterml/excursions/template-10-excursions.csv) |

Templates 05 and 06 repeat 02, 08 repeats 07, and 10 repeats 09. The reruns are kept so the repeatability of each run can be checked. They are not extra evidence.

## Read this before using the numbers

- **One contract, no costs.** In every row of the excursion files, `pnl_currency` equals the price move times $20 per point. That is one NQ contract with no commission and no slippage deducted. Real trading pays both.
- **Eight weeks.** Every HunterML run covers the same window of roughly eight weeks. That is a short sample of one market period.
- **Ten configurations, one window.** The results page highlights the best of the ten. Picking the best run after the fact is hindsight, which is why all ten are published here and not only the first.
- **Replay is not execution.** Market replay and backtests cannot fully model partial fills, latency, connection drops or gap days.

The [methodology](https://huntersalgo.com/methodology), the [backtesting vs live guide](https://huntersalgo.com/guides/backtesting-vs-live-trading-results) and the [disclosures](https://huntersalgo.com/disclosures) cover these limits in more detail.

## File formats

### `hunterml/trades/template-NN-trades.csv`

| Column | Meaning |
| --- | --- |
| `audit_run_id` | Label of the saved test run. `none` where the run was saved without one |
| `decision_id` | Identifier the strategy logged for the entry decision |
| `entry_time`, `exit_time` | Timestamps as exported by NinjaTrader. No timezone offset is recorded in the file |
| `entry_signal` | `MLLong` or `MLShort` |
| `entry_price` | Entry fill price in the replay |
| `pnl_currency` | Trade result in USD for one contract, before commission and slippage |
| `model_version` | Identifier of the model file used for the run |
| `model_signal`, `model_confidence` | Model output as logged by the strategy at the entry decision |
| `exit_price` | Exit fill price in the replay, taken from the matching excursions file |
| `direction` | `Long` or `Short`, the same side as `entry_signal` |
| `quantity` | Contracts traded. Always `1` (one NQ contract) |

### `hunterml/excursions/template-NN-excursions.csv`

The same trades. It has the trade columns except `direction` and `quantity`, plus:

| Column | Meaning |
| --- | --- |
| `mae_ticks`, `mae_currency` | Maximum adverse excursion during the trade |
| `mfe_ticks`, `mfe_currency` | Maximum favourable excursion during the trade |
| `initial_stop_ticks`, `target_ticks` | Stop and target distance set at entry |

### `hunterbreakout/hunterbreakout-trades.json`

An array of 533 trades from a Strategy Analyzer backtest of [HunterBreakOut](https://huntersalgo.com/strategies/hunterbreakout) on NQ 06-26, one contract, first entry 3 March 2025, last exit 10 April 2026. Fields: `num`, `instrument`, `direction`, `qty`, `entryPrice`, `exitPrice`, `entryTime`, `exitTime`, `entryName`, `exitName`, `profit`, `cumProfit`. Losses in `profit` are written in brackets, for example `($305.00)`.

## Check it yourself

```python
import csv, glob

for path in sorted(glob.glob("hunterml/excursions/*.csv")):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    total = sum(float(r["pnl_currency"]) for r in rows)
    mismatched = sum(
        abs((float(r["exit_price"]) - float(r["entry_price"])) * 20
            * (1 if r["entry_signal"] == "MLLong" else -1)
            - float(r["pnl_currency"])) > 0.01
        for r in rows
    )
    print(path, len(rows), "trades", total, "USD before costs", mismatched, "rows off")
```

Each file should report zero rows off.

HunterNova, HunterSI, HunterORB and HunterASO do not have published result packages, so there is nothing for them here.

## Found a mismatch?

If a number in this README or on the results page does not match a file, [open a data mismatch issue](https://github.com/HuntersAlgo/huntersalgo-results/issues/new/choose) with the file path and how you checked. Questions about running the software go to the [Discord](https://huntersalgo.com/discord); anything about your account goes through the [contact page](https://huntersalgo.com/contact), not a public issue.

## Disclosures

Hypothetical performance results have many inherent limitations, some of which are described below. No representation is being made that any account will or is likely to achieve profits or losses similar to those shown; in fact, there are frequently sharp differences between hypothetical performance results and the actual results subsequently achieved by any particular trading program. One of the limitations of hypothetical performance results is that they are generally prepared with the benefit of hindsight. In addition, hypothetical trading does not involve financial risk, and no hypothetical trading record can completely account for the impact of financial risk of actual trading. For example, the ability to withstand losses or to adhere to a particular trading program in spite of trading losses are material points which can also adversely affect actual trading results. There are numerous other factors related to the markets in general or to the implementation of any specific trading program which cannot be fully accounted for in the preparation of hypothetical performance results and all which can adversely affect trading results.

Futures trading involves substantial risk of loss and is not suitable for every investor. Past performance is not indicative of future results. HuntersAlgo sells software and does not provide financial advice.

<sub>NinjaTrader® is a registered trademark of NinjaTrader Group, LLC. No NinjaTrader company has any affiliation with the owner, developer, or provider of the products or services described herein, or any interest, ownership or otherwise, in any such product or service, or endorses, recommends or approves any such product or service.</sub>
