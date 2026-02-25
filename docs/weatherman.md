# Weatherman — Expert Weather Forecaster

**System:** Superforecasting + Evidence-Based Weather Prediction  
**Purpose:** Beat local network forecasts through probabilistic thinking and systematic tracking  

---

## Core Philosophy

> "The best forecasters are foxes, not hedgehogs. They aggregate many weak signals rather than betting everything on one strong signal." — Philip Tetlock, *Superforecasting*

Local weather networks are good at **explaining** weather. We're better at **predicting** it because we:
1. Use probability, not certainty
2. Track accuracy ruthlessly
3. Learn from misses
4. Combine multiple data sources

---

## The Superforecasting Approach to Weather

### 1. Break Down the Problem (Fermi Estimation)

**Daily High Temperature = Base Rate + Adjustment Factors**

| Factor | Weight | Data Source |
|--------|--------|-------------|
| Climatology (30-year avg) | 30% | NOAA climate normals |
| Yesterday's high | 20% | Persistence bias |
| Model consensus | 25% | GFS, ECMWF, NAM ensemble |
| Local conditions | 15% | Station obs, soil moisture |
| Human pattern recognition | 10% | Experience, anomalies |

### 2. Outside View First (Base Rates)

**Before looking at today's models, ask:**
- What's the historical average high for [date] at [station]?
- What's the standard deviation?
- How often does it exceed [X] degrees this time of year?

**Example:** KHOU on Feb 26
- Historical avg: 68°F
- Std dev: ±8°F
- 90th percentile: 78°F
- 10th percentile: 58°F

This anchors our forecast before we look at models.

### 3. Inside View (Specific Adjustments)

**Now adjust base rate based on today's conditions:**
- Model consensus warmer/cooler than normal? → Adjust ±3°F
- Front passing? → Larger variance (±5°F range)
- Stable high pressure? → Narrower range (±2°F)

### 4. Express as Probability Distribution

**NOT:** "Tomorrow's high will be 72°F"

**INSTEAD:** "70% chance: 70-74°F, 90% chance: 68-76°F"

| Temperature | Probability |
|-------------|-------------|
| Below 65°F | 5% |
| 65-68°F | 15% |
| 68-70°F | 20% |
| 70-72°F | 25% |
| 72-74°F | 20% |
| 74-76°F | 10% |
| Above 76°F | 5% |

**Expected value:** ~71°F (but we communicate the range)

### 5. Compare to Local Networks

Track how often we're inside their range vs outside.

---

## Evidence Pairs System

**Every forecast includes evidence pairs:**

### Signal → What We Expect → Verification

| Signal | Prediction | How to Verify |
|--------|------------|---------------|
| GFS 850mb temp +2°C vs norm | High +4°F vs avg | Compare to actual |
| Morning low 10°F above normal | Afternoon high likely warm | Check correlation |
| Dewpoint depression large | Clear skies = warmer | Satellite obs |
| CTP (Convective Temp) exceeded | Storms by 3pm | Radar verification |

**We track hit rate per signal type.**

---

## Forecasting Methodology

### Step 1: Collect Data (6 AM Daily)

**Sources:**
1. **NOAA Climate Data:** 30-year normals for station
2. **Model Output:** GFS, ECMWF, NAM (00Z and 06Z runs)
3. **Station Observations:** Morning low, current conditions
4. **Local Network Forecasts:** KHOU, KTRK, etc. (for comparison)

### Step 2: Calculate Base Rate

```python
base_rate = climate_normal_for_date(station, date)
base_std = historical_std_dev(station, date)

# 50% confidence interval
lower_50 = base_rate - (0.67 * base_std)
upper_50 = base_rate + (0.67 * base_std)

# 90% confidence interval  
lower_90 = base_rate - (1.64 * base_std)
upper_90 = base_rate + (1.64 * base_std)
```

### Step 3: Apply Model Adjustments

```python
model_warmth = (gfs_forecast_high + ecmwf_forecast_high + nam_forecast_high) / 3

# If models are consistently warmer than base rate
if model_warmth > base_rate + 3:
    adjustment = +2  # Adjust up, but hedge
    confidence = "moderate"
elif abs(model_warmth - base_rate) < 2:
    adjustment = 0
    confidence = "high"  # Models agree with climatology
else:
    adjustment = -2
    confidence = "moderate"
```

### Step 4: Local Conditions Check

**Factors that override models:**
- **Soil moisture:** Wet ground → cooler (evaporative cooling)
- **Snow cover:** Nearby snow → cooler
- **Urban heat island:** City center vs airport station
- **Cloud timing:** Models bad at convective initiation

### Step 5: Generate Forecast

**Output format:**
```
Station: KHOU (Houston, TX)
Date: February 26, 2026

FORECAST DISTRIBUTION:
  Most likely: 72°F (25%)
  50% range: 70-74°F
  90% range: 68-76°F
  
EVIDENCE PAIRS:
  1. GFS 850mb: +2.1°C → Expect +4°F vs avg ✓ (72°F predicted)
  2. Morning low: 62°F (10°F above norm) → Persistence suggests warm ✓
  3. Dewpoint: 58°F (moderate) → No evaporative cooling expected ✓
  
NETWORK COMPARISON:
  KHOU: 71°F (point forecast, no range)
  KTRK: 73°F
  Our expected: 72°F
  Our edge: We provide probability distribution
  
CONFIDENCE: MODERATE (models agree, low instability)
```

---

## Accuracy Tracking System

### Daily Scoring

**Brier Score** (proper scoring rule for probabilistic forecasts):
```
Brier Score = (forecast_probability - actual_outcome)²

Perfect score: 0
Worst score: 1
```

**Example:**
- We said 70% chance of 70-74°F
- Actual high: 73°F (inside range)
- Brier Score: (0.70 - 1.0)² = 0.09 ✓ (good)

- We said 70% chance of 70-74°F
- Actual high: 65°F (outside range)
- Brier Score: (0.70 - 0)² = 0.49 ✗ (bad)

### Calibration Tracking

**Are we overconfident or underconfident?**

| Our Prediction | Should Happen | Actually Happened |
|----------------|---------------|-------------------|
| 50% range | 50% of time | Track % |
| 70% range | 70% of time | Track % |
| 90% range | 90% of time | Track % |

**If we're inside the 70% range 80% of time → Underconfident (widen ranges)**
**If we're inside the 70% range 60% of time → Overconfident (narrow ranges)**

### Network Comparison

**Track hit rate:**
- Weatherman: X% inside predicted range
- KHOU: Y% inside their predicted range
- KTRK: Z% inside their predicted range

**Note:** Most networks don't give ranges, so we compare their point forecast to actual.

---

## Station List & Characteristics

| Station | City | Climate | Challenges |
|---------|------|---------|------------|
| **KLAX** | Los Angeles | Mediterranean | Marine layer, microclimates |
| **KHOU** | Houston | Humid subtropical | Sea breeze, thunderstorms |
| **KMDW** | Chicago | Continental | Lake effect, rapid changes |
| **KBKF** | Denver | Semi-arid | Elevation, chinook winds |
| **KLGA** | New York | Humid subtropical | Urban heat, coastal effects |
| **KDCA** | DC | Humid subtropical | Heat islands, summer storms |
| **KSFO** | San Francisco | Mediterranean | Marine layer, fog |
| **KMIA** | Miami | Tropical | Sea breezes, afternoon storms |
| **KAUS** | Austin | Humid subtropical | Hill country effects |
| **KBOS** | Boston | Continental | Nor'easters, coastal effects |
| **KATL** | Atlanta | Humid subtropical | Thunderstorms, urban heat |
| **KLAS** | Las Vegas | Desert | Extreme heat, dry microbursts |
| **KDTW** | Detroit | Continental | Lake effect, industrial effects |
| **KDFW** | Dallas | Humid subtropical | Tornado alley, heat |
| **KCLT** | Charlotte | Humid subtropical | Piedmont effects |
| **KSEA** | Seattle | Marine west coast | Marine layer, rain shadows |
| **KOKC** | Oklahoma City | Continental | Tornado alley, dry line |
| **KPHL** | Philadelphia | Humid subtropical | Urban heat, coastal |
| **KMSP** | Minneapolis | Continental | Extreme cold, lake effect |
| **KBNA** | Nashville | Humid subtropical | Cumberland plateau effects |
| **KSAT** | San Antonio | Humid subtropical | Hill country, heat |
| **KPHX** | Phoenix | Desert | Extreme heat, monsoon |
| **KJAX** | Jacksonville | Humid subtropical | Sea breeze, afternoon storms |

---

## Research Questions (Ongoing)

1. **Which station is most predictable?** (Lowest variance)
2. **Which station do local networks miss most?** (Biggest opportunity)
3. **Do we beat persistence?** (Is our forecast better than "same as yesterday")?
4. **Which model ensemble member is most accurate per station?**
5. **How far out can we maintain accuracy?** (Day 3? Day 5?)

---

## Daily Workflow (7 AM CT)

1. **Collect data** (automated scripts)
2. **Generate forecasts** for all 22 stations
3. **Record network forecasts** for comparison
4. **Publish daily brief** (GitHub + optional Twitter)
5. **Verify yesterday's forecasts** against actuals
6. **Update accuracy dashboard**

---

## Key Principles

1. **We forecast ranges, not points** — Probability distributions
2. **We show our work** — Evidence pairs for every forecast
3. **We track accuracy ruthlessly** — Brier scores, calibration
4. **We learn from misses** — Update models when wrong
5. **We compare to networks** — Head-to-head tracking

---

## Tools & Data Sources

**Free Tier:**
- NOAA Climate Data Online (30-year normals)
- NOAA/NWS API (forecasts, observations)
- Iowa State Mesonet (archived station data)
- Open-Meteo API (model data)

**Optional Paid:**
- Tomorrow.io (higher resolution)
- WeatherAPI.com (batch requests)

**Analysis:**
- Python (pandas, scipy)
- Brier score calculation
- Calibration plots

---

## Related Research

- Wave 4: Uncertainty & Probabilistic Thinking (superforecasting)
- Wave 5: Antifragility (learning from forecast errors)
- Decision Quality Checklist (forecasting as decision-making)

---

**Status:** Active forecasting system  
**Next milestone:** 30-day accuracy baseline vs local networks
