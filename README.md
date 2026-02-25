# Weatherman

**Superforecasting Weather Predictions** — Evidence-based daily high temperature forecasting for 22 major US cities.

> *"The best forecasters are foxes, not hedgehogs."* — Philip Tetlock

---

## What This Is

Weatherman applies **superforecasting principles** (from Tetlock's research) to weather prediction:

- **Probability distributions**, not point forecasts
- **Evidence pairs** — show the reasoning
- **Ruthless accuracy tracking** — Brier scores, calibration
- **Head-to-head comparison** with local TV networks

The goal: Beat KHOU, KTRK, and other local networks through better methodology, not better data.

---

## The 22 Stations

Covering all major US climate zones:

**West Coast:** KLAX (LA), KSFO (SF), KSEA (Seattle)  
**Southwest:** KLAS (Vegas), KPHX (Phoenix)  
**Texas:** KHOU (Houston), KDFW (Dallas), KAUS (Austin), KSAT (San Antonio)  
**Southeast:** KATL (Atlanta), KMIA (Miami), KJAX (Jacksonville), KCLT (Charlotte)  
**Midwest:** KMDW (Chicago), KDTW (Detroit), KMSP (Minneapolis), KOKC (OKC)  
**Northeast:** KBOS (Boston), KLGA (NYC), KDCA (DC), KPHL (Philly)  
**Mountain:** KBKF (Denver)  
**Nashville:** KBNA

---

## Methodology

### The Superforecasting Approach

1. **Base Rate First** — Start with 30-year climate normal
2. **Model Ensemble** — Weight GFS, ECMWF, NAM
3. **Local Adjustments** — Soil moisture, urban heat, sea breeze
4. **Probability Distribution** — 50%, 70%, 90% confidence ranges
5. **Track Accuracy** — Brier scores, calibration, network comparison

### Example Forecast

```
Station: KHOU (Houston)
Date: February 26, 2026

Expected High: 72°F

Confidence Ranges:
  50%: 70°F — 74°F
  70%: 68°F — 76°F
  90%: 65°F — 79°F

Evidence Pairs:
  • Climate normal: 68°F (baseline)
  • GFS 850mb: +2.1°C → Expect +4°F vs avg
  • Morning low: 62°F (10°F above norm) → Persistence suggests warm
  • Model consensus: 71-73°F (moderate agreement)

Network Comparison:
  KHOU (TV): 71°F (point forecast)
  KTRK (TV): 73°F
  Weatherman: 72°F (expected), 70-74°F (50% range)

Confidence: MODERATE
```

---

## Project Structure

```
weatherman/
├── docs/
│   ├── weatherman.md           # Full methodology guide
│   └── api-sources.md          # Data source documentation
├── data/
│   ├── stations/               # Station metadata, climate normals
│   ├── forecasts/              # Generated forecasts (JSON)
│   └── accuracy/               # Accuracy tracking, Brier scores
├── models/
│   ├── generate_forecasts.py   # Main forecasting engine
│   ├── fetch_noaa.py           # NOAA data retrieval
│   ├── calculate_brier.py      # Scoring and calibration
│   └── compare_networks.py     # Head-to-head tracking
├── daily_briefs/               # Generated markdown briefs
├── notebooks/
│   ├── accuracy_analysis.ipynb # Calibration charts
│   └── station_comparison.ipynb # Per-station performance
└── README.md                   # This file
```

---

## Quick Start

### 1. Install Dependencies

```bash
pip install requests pandas pyyaml
```

### 2. Generate Forecasts

```bash
# For all stations today
python3 models/generate_forecasts.py --date today --all

# For specific stations
python3 models/generate_forecasts.py --date 2026-02-26 --stations KHOU,KMDW
```

### 3. View Brief

```bash
cat daily_briefs/brief-2026-02-26.md
```

---

## Daily Workflow (7 AM CT)

1. **Fetch data** — NOAA, model output, station obs
2. **Generate forecasts** — Run `generate_forecasts.py`
3. **Record network forecasts** — KHOU, KTRK, etc.
4. **Publish brief** — GitHub + optional Twitter
5. **Verify yesterday** — Compare to actuals
6. **Update dashboard** — Accuracy tracking

---

## Accuracy Tracking

### Brier Score

We use the Brier score for probabilistic forecasts:

```
Brier Score = (forecast_probability - actual_outcome)²

Perfect: 0
Random: 0.25
Worse than random: >0.25
```

### Calibration

Are we overconfident or underconfident?

| Our Range | Should Hit | Actual Hit Rate |
|-----------|------------|-----------------|
| 50% | 50% of days | Track monthly |
| 70% | 70% of days | Track monthly |
| 90% | 90% of days | Track monthly |

**Adjust:** If 70% range hits 80% of time → widen ranges

### Network Comparison

| Forecaster | Hit Rate | Avg Error | Notes |
|------------|----------|-----------|-------|
| Weatherman | XX% | ±X°F | Probabilistic |
| KHOU | XX% | ±X°F | Point forecast |
| KTRK | XX% | ±X°F | Point forecast |

---

## Research Questions

1. **Which station is most predictable?** (Desert cities = easier)
2. **Which network is most accurate?** (We track all of them)
3. **How far out can we forecast?** (Day 3? Day 5?)
4. **Do we beat persistence?** ("Same as yesterday")
5. **Which evidence pairs are most predictive?**

---

## Contributing

This is a research project in applied superforecasting. Contributions welcome:

- Additional stations
- Better data sources
- Improved models
- Accuracy analysis

---

## Related

- **Renaissance Research Library:** Wave 4 (Uncertainty & Probabilistic Thinking)
- **ArenaBB:** Fantasy sports platform (uses similar forecasting principles)

---

## License

MIT — Free to use, modify, forecast.

---

**Built by:** Nathan Klingensmith  
**Inspired by:** Tetlock's *Superforecasting*, personal research on decision-making under uncertainty
