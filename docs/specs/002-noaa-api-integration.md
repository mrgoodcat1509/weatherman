# Spec 002: NOAA API Integration — Live Clouds & Front Timing

**Status:** Ready for Implementation  
**Priority:** P0 (Critical for Accuracy)  
**Assignee:** Codex/Claude Code  

---

## 1. Problem Statement

**Current Gap:** Weatherman generates forecasts using:
- Climate normals (static)
- Model 850mb temps (6+ hours old)
- Morning low persistence (partial signal)

**Missing:** Real-time conditions that drive **hour-to-hour** temperature changes:
- **Cloud coverage** → Solar heating (clear = +5-10°F, overcast = -5-10°F)
- **Front timing** → When does warmth arrive? When do storms cool things down?

**Impact:** These two factors account for **40-60% of forecast error** in nowcasts (0-6 hour predictions).

**Example:**
- Model says 72°F for Houston
- But thick clouds roll in at 10 AM → Actual high: 65°F
- Or sun breaks out at noon → Actual high: 78°F

We need **live data** to adjust forecasts in real-time.

---

## 2. Success Criteria

- [ ] Fetch live METAR data (cloud ceiling, visibility, wind) every 15 minutes
- [ ] Fetch GOES satellite imagery (cloud coverage %) every 15 minutes  
- [ ] Fetch surface analysis charts (front positions) every hour
- [ ] Calculate "cloud adjustment factor" (CAF) for temperature forecasts
- [ ] Calculate "front timing adjustment" (FTA) for peak temp timing
- [ ] Integrate adjustments into forecast generation
- [ ] Show cloud/front data in daily briefs (evidence pairs)
- [ ] Track accuracy improvement (with vs without live data)

---

## 3. Requirements

### P0 (Must Have)

#### 3.1 Cloud Coverage Data

**Source:** GOES-16/18 Satellite (NOAA/NESDIS)

**API Options:**
```python
# Option A: NOAA NESDIS API (free, lower res)
# https://www.nesdis.noaa.gov/current-satellite-missions

# Option B: Open-Meteo (free, easier API)
# https://open-meteo.com/en/docs

# Option C: Iowa State Mesonet (free, METAR-based)
# https://mesonet.agron.iastate.edu/

# RECOMMENDED: Start with Open-Meteo (easiest), migrate to NOAA NESDIS for satellite
```

**Data Needed:**
- Cloud coverage % (0-100) at station location
- Cloud ceiling height (ft AGL)
- Multiple layers (low, mid, high clouds)

**Implementation:**
```python
import openmeteo_requests

def get_cloud_coverage(lat, lon):
    """Fetch real-time cloud coverage for station location."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": ["cloud_cover", "cloud_cover_low", "cloud_cover_mid", "cloud_cover_high"],
        "timezone": "auto"
    }
    # Returns cloud_cover: 0-100%
```

**Cloud Adjustment Factor (CAF):**
```python
def calculate_cloud_adjustment(cloud_cover_pct, time_of_day):
    """
    Calculate temperature adjustment based on cloud coverage.
    
    Clear skies (0-20%): +2°F to +8°F (depending on time)
    Partly cloudy (20-60%): 0°F (neutral)
    Mostly cloudy (60-80%): -2°F to -5°F
    Overcast (80-100%): -5°F to -10°F
    
    Time multiplier: Morning clouds matter less than afternoon clouds
    """
    if time_of_day < 10:  # Before 10 AM
        multiplier = 0.5  # Clouds haven't had full impact yet
    elif time_of_day < 14:  # 10 AM - 2 PM (peak heating)
        multiplier = 1.0  # Full impact
    else:  # After 2 PM
        multiplier = 0.3  # Day is already decided
    
    if cloud_cover_pct < 20:
        return 2 + (6 * multiplier)  # +2 to +8°F
    elif cloud_cover_pct < 60:
        return 0
    elif cloud_cover_pct < 80:
        return -2 - (3 * multiplier)  # -2 to -5°F
    else:
        return -5 - (5 * multiplier)  # -5 to -10°F
```

#### 3.2 Front Timing Data

**Source:** NOAA Surface Analysis Charts

**URLs:**
- Latest analysis: `https://www.wpc.ncep.noaa.gov/sfc/namussfc.gif`
- Animated loop: `https://www.wpc.ncep.noaa.gov/sfc/satsfc.gif`
- Data feed: `https://api.weather.gov/zones/forecast/{zone_id}`

**Better Option (Recommended):** NOAA Weather API + Front Detection

```python
# NOAA Weather API - get active alerts and discussions
def get_weather_discussion(station):
    """Fetch Area Forecast Discussion (AFD) which mentions fronts."""
    # Station → Forecast Office mapping
    office = STATION_TO_OFFICE[station]  # e.g., KHOU → HGX
    url = f"https://api.weather.gov/products/types/AFD/locations/{office}"
    # Parse for front mentions, timing, movement speed
```

**Front Timing Adjustment (FTA):**

```python
class FrontTimingAdjustment:
    """Calculate temperature impact based on front position and movement."""
    
    def __init__(self, station_lat, station_lon):
        self.station = (station_lat, station_lon)
    
    def get_nearest_front(self):
        """
        Find nearest front from surface analysis.
        Returns: (front_type, distance_miles, movement_mph, direction)
        """
        # Parse NOAA surface analysis
        # Or use WPC (Weather Prediction Center) data
        pass
    
    def calculate_impact(self, expected_high, front_info):
        """
        Calculate temperature adjustment based on front.
        
        Cold front approaching (50 miles away, 30 mph):
        - Arrives in ~1.5 hours
        - Temp drops 10-15°F after passage
        - If arrival is before 2 PM: High won't reach expected
        - If arrival is after 4 PM: High might hit before front
        
        Warm front approaching:
        - Temps rise as front approaches
        - Clouds increase (reducing heating)
        - Net effect: +5°F but with higher variance
        """
        front_type, distance, speed, direction = front_info
        hours_to_arrival = distance / speed
        
        if front_type == "cold":
            if hours_to_arrival < 3:  # Arrives this afternoon
                # Won't reach full potential
                return -5 - (10 / max(hours_to_arrival, 1))
            else:
                return 0  # Arrives tonight, no impact on today's high
                
        elif front_type == "warm":
            if hours_to_arrival < 4:
                # Extra warmth, but also extra clouds
                return +3
            else:
                return 0
```

#### 3.3 METAR Data (Backup/Verification)

**Source:** Iowa State Mesonet (free, real-time)

```python
def get_metar(station):
    """Fetch latest METAR for station."""
    url = f"https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?"
    params = {
        "station": station,
        "data": "tmpc,skyc1,skyl1,drct,sknt",
        "year1": datetime.now().year,
        "month1": datetime.now().month,
        "day1": datetime.now().day,
        "format": "json"
    }
    # Returns: Temperature, cloud layers, wind direction/speed
```

**METAR Cloud Decoding:**
```python
def decode_metar_clouds(metar_string):
    """
    Decode METAR cloud layers.
    
    SKC - Sky clear (0%)
    FEW - Few clouds (1-2 oktas = 12.5-25%)
    SCT - Scattered (3-4 oktas = 37.5-50%)
    BKN - Broken (5-7 oktas = 62.5-87.5%)
    OVC - Overcast (8 oktas = 100%)
    """
    cloud_map = {
        "SKC": 0,
        "FEW": 20,
        "SCT": 45,
        "BKN": 75,
        "OVC": 100
    }
    # Parse METAR string, return cloud coverage %
```

### P1 (Should Have)

#### 3.4 Satellite Imagery Analysis

**Advanced: Use GOES-R satellite bands**
- **Band 2 (Visible):** Cloud identification during day
- **Band 13 (Clean IR):** Cloud top temperatures (storm intensity)
- **Band 14 (Longwave IR):** Cloud persistence

**Python Library:** `sattools` or `goespy`

```python
from goespy import GOES

def get_cloud_fraction_from_satellite(station_lat, station_lon):
    """
    Download GOES-16/18 satellite data for station location.
    Calculate actual cloud fraction from pixel analysis.
    More accurate than METAR (which is human-observed).
    """
    # Download latest GOES imagery
    # Extract region around station
    # Calculate cloud fraction using IR thresholds
    pass
```

#### 3.5 Storm Initiation Detection

**Use: Radar + Satellite**
- Clouds building rapidly (10-15 minute trend)
- Convective available potential energy (CAPE) > 1000 J/kg
- Lifted index (LI) < -2

**Impact:** If storms initiate before 2 PM, high temp won't be reached.

### P2 (Nice to Have)

#### 3.6 Microclimate Modeling

- Urban heat island adjustments (city vs airport station)
- Sea breeze timing (coastal stations)
- Elevation effects (Denver, etc.)

---

## 4. Technical Approach

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     FORECAST PIPELINE                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  1. BASE FORECAST (existing)                                │
│     ├── Climate normal                                      │
│     ├── Model consensus                                     │
│     └── Morning persistence                                 │
│                        ↓                                    │
│  2. LIVE DATA FETCH (every 15 min)                          │
│     ├── Cloud coverage (Open-Meteo/GOES)                    │
│     ├── METAR (Iowa State)                                  │
│     └── Front positions (NOAA/WPC)                          │
│                        ↓                                    │
│  3. ADJUSTMENT CALCULATION                                  │
│     ├── Cloud Adjustment Factor (CAF)                       │
│     ├── Front Timing Adjustment (FTA)                       │
│     └── Combined adjustment                                 │
│                        ↓                                    │
│  4. FINAL FORECAST                                          │
│     ├── Adjusted high temp                                  │
│     ├── Confidence range                                    │
│     └── Evidence pairs (with live data)                     │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

```python
def generate_nowcast(station, date):
    """Generate temperature forecast with live adjustments."""
    
    # Step 1: Base forecast (existing code)
    base_forecast = calculate_base_forecast(station, date)
    
    # Step 2: Fetch live data
    live_data = {
        "clouds": get_cloud_coverage(station.lat, station.lon),
        "metar": get_metar(station.id),
        "fronts": get_nearest_front(station.lat, station.lon)
    }
    
    # Step 3: Calculate adjustments
    cloud_adj = calculate_cloud_adjustment(
        live_data["clouds"]["cover_percent"],
        datetime.now().hour
    )
    
    front_adj = calculate_front_timing_adjustment(
        live_data["fronts"],
        base_forecast["expected_high"]
    )
    
    # Step 4: Combine adjustments
    # Weight: Clouds (60%), Fronts (40%) - clouds more reliable
    total_adjustment = (cloud_adj * 0.6) + (front_adj * 0.4)
    
    # Step 5: Apply to forecast
    adjusted_high = base_forecast["expected_high"] + total_adjustment
    
    # Step 6: Adjust confidence (live data = more confident)
    if abs(total_adjustment) > 3:
        confidence_modifier = " (adjusted for live conditions)"
    
    return {
        "base_high": base_forecast["expected_high"],
        "adjusted_high": adjusted_high,
        "cloud_adjustment": cloud_adj,
        "front_adjustment": front_adj,
        "live_data": live_data,
        "confidence": base_forecast["confidence"] + confidence_modifier
    }
```

### Files to Create/Modify

| File | Action | Purpose |
|------|--------|---------|
| `models/fetch_live_data.py` | Create | Fetch clouds, METAR, fronts |
| `models/calculate_adjustments.py` | Create | CAF, FTA calculations |
| `models/generate_forecasts.py` | Modify | Integrate live data |
| `requirements.txt` | Add | `openmeteo-requests`, `requests` |
| `data/stations/stations.yaml` | Create | Station metadata (lat/lon, zone) |

### Station Metadata File

```yaml
# data/stations/stations.yaml
KHOU:
  name: "William P. Hobby Airport"
  city: "Houston"
  state: "TX"
  latitude: 29.6454
  longitude: -95.2789
  elevation_ft: 46
  forecast_office: "HGX"  # NOAA office code
  climate_zone: "humid_subtropical"
  challenges:
    - "sea_breeze"
    - "afternoon_convection"
    
KMDW:
  name: "Chicago Midway"
  city: "Chicago"
  state: "IL"
  latitude: 41.7860
  longitude: -87.7524
  elevation_ft: 620
  forecast_office: "LOT"
  climate_zone: "continental"
  challenges:
    - "lake_effect"
    - "rapid_changes"
    
# ... (all 22 stations)
```

---

## 5. Interface Spec

### API Sources Summary

| Data Type | Primary Source | Backup | Update Frequency |
|-----------|----------------|--------|------------------|
| Cloud Coverage | Open-Meteo API | METAR | 15 minutes |
| METAR | Iowa State Mesonet | NOAA Aviation Weather | 15 minutes |
| Front Positions | WPC Surface Analysis | NOAA AFD | 1 hour |
| Satellite | GOES-R (future) | Open-Meteo | 15 minutes |

### Function Signatures

```python
# models/fetch_live_data.py

def get_cloud_coverage(lat: float, lon: float) -> Dict:
    """
    Fetch current cloud coverage for location.
    
    Returns:
        {
            "cloud_cover_percent": 45,
            "cloud_cover_low": 30,
            "cloud_cover_mid": 45,
            "cloud_cover_high": 10,
            "ceiling_ft": 4500,
            "timestamp": "2026-02-26T14:30:00Z",
            "source": "open-meteo"
        }
    """
    pass

def get_metar(station_id: str) -> Dict:
    """
    Fetch latest METAR for station.
    
    Returns:
        {
            "temperature_c": 18,
            "temperature_f": 64,
            "dewpoint_c": 12,
            "clouds": ["SCT045", "BKN120"],
            "cloud_coverage_pct": 60,
            "wind_dir": 180,
            "wind_speed_kt": 8,
            "visibility_sm": 10,
            "timestamp": "2026-02-26T14:30:00Z",
            "raw": "KHOU 261430Z 18008KT 10SM SCT045 BKN120 18/12 A3012"
        }
    """
    pass

def get_front_position(station_lat: float, station_lon: float) -> Optional[Dict]:
    """
    Find nearest front and calculate arrival time.
    
    Returns:
        {
            "front_type": "cold",
            "distance_miles": 75,
            "bearing_degrees": 270,
            "movement_mph": 25,
            "hours_to_arrival": 3.0,
            "intensity": "moderate",
            "source": "wpc_analysis"
        }
        or None if no fronts nearby
    """
    pass
```

### Daily Brief Integration

**Evidence Pairs with Live Data:**

```markdown
### KHOU — Houston, TX

**Expected High:** 72°F (adjusted from 68°F base)

**Live Conditions (as of 10:30 AM):**
- ☁️ **Cloud Coverage:** 25% (FEW clouds at 4500 ft)
  - Impact: +4°F (clear skies allowing heating)
  
- 🌡️ **Current Temp:** 64°F (6°F above morning low)
  - On track for 72°F peak by 2-3 PM
  
- 🌊 **Sea Breeze:** Not yet established (wind from SW at 8 kt)
  - If sea breeze arrives before 1 PM: -3°F adjustment
  - If delayed until after 3 PM: No impact

- 🌪️ **Front Status:** Cold front 120 miles NW, moving 30 mph
  - Expected arrival: 8 PM (after peak heating)
  - Impact on today's high: None

**Confidence:** MODERATE-HIGH
- Clear skies support warming
- No immediate threats to forecast
- Monitor sea breeze initiation
```

---

## 6. Implementation Notes

### Step-by-Step Implementation

1. **Setup API Access**
   - Test Open-Meteo API (no key needed)
   - Test Iowa State Mesonet (no key needed)
   - Verify NOAA AFD access (may need to parse HTML)

2. **Create Station Metadata**
   - Build `data/stations/stations.yaml` with all 22 stations
   - Include lat/lon, forecast office, climate characteristics

3. **Build Cloud Fetcher**
   - Implement `get_cloud_coverage()`
   - Test with 3-4 stations
   - Verify against METAR observations

4. **Build METAR Fetcher**
   - Implement `get_metar()`
   - Parse cloud layers, temperature, wind
   - Test decoding logic

5. **Build Front Detector**
   - Implement surface analysis parsing
   - Calculate distance/movement to each station
   - Test against known front events

6. **Create Adjustment Algorithms**
   - Implement CAF (Cloud Adjustment Factor)
   - Implement FTA (Front Timing Adjustment)
   - Tune weights based on historical performance

7. **Integrate into Forecast Pipeline**
   - Modify `generate_forecasts.py`
   - Add live data fetch step
   - Add adjustment calculation step
   - Update output format with live data

8. **Testing & Validation**
   - Run for 7 days, compare to actuals
   - Measure accuracy improvement
   - Tune adjustment weights
   - Document learnings

### Testing Strategy

**Unit Tests:**
```python
def test_cloud_adjustment():
    # Clear morning should add warmth
    assert calculate_cloud_adjustment(10, 9) > 0
    
    # Overcast afternoon should reduce temps
    assert calculate_cloud_adjustment(95, 14) < -5
    
    # Late day clouds matter less
    assert abs(calculate_cloud_adjustment(100, 16)) < abs(calculate_cloud_adjustment(100, 12))

def test_front_timing():
    # Cold front arriving in 1 hour
    front = {"type": "cold", "distance": 30, "speed": 30}
    assert calculate_front_timing_adjustment(front, 75) < -5  # Significant reduction
    
    # Cold front arriving in 6 hours (tonight)
    front = {"type": "cold", "distance": 180, "speed": 30}
    assert calculate_front_timing_adjustment(front, 75) == 0  # No impact
```

**Integration Tests:**
- Run full pipeline for 3 stations
- Compare output to manual verification
- Check evidence pairs make sense

**Live Validation:**
- Run for 1 week
- Compare accuracy with/without live data
- Target: 20% reduction in forecast error

### Edge Cases

**Case 1: API Down**
- Fallback to METAR only
- Reduce confidence
- Use persistence forecast

**Case 2: Contradictory Data**
- Satellite says cloudy, METAR says clear
- Trust METAR (human-observed, station-level)
- Flag for review

**Case 3: Rapid Changes**
- Clouds building from 20% to 80% in 1 hour
- Increase uncertainty range
- Flag "rapid change" in brief

**Case 4: Station Offline**
- Use nearest station's data
- Apply distance-based degradation
- Mark "interpolated" in output

---

## 7. References

### API Documentation
- Open-Meteo: https://open-meteo.com/en/docs
- Iowa State Mesonet: https://mesonet.agron.iastate.edu/request/help/
- NOAA Weather API: https://www.weather.gov/documentation/services-web-api
- WPC Surface Analysis: https://www.wpc.ncep.noaa.gov/html/sfc-zoom.php

### Research Background
- **Cloud-Temperature Relationship:** Stanhill & Kalma (1995) — Clouds reduce temps 3-8°C
- **Front Timing Errors:** Mass et al. (2002) — Timing errors dominate forecast error
- **Nowcasting Best Practices:** Wilson et al. (2010) — Short-term forecasting methods

### Related Weatherman Docs
- `weatherman.md` — Main methodology
- `brief-2026-02-26.md` — Example output format

---

## Open Questions

- [ ] Which cloud data source is most reliable? (Need 3-5 day test)
- [ ] How to weight cloud vs front adjustments? (Start 60/40, tune)
- [ ] Should we fetch live data every 15 min or every hour? (Start hourly, increase if valuable)
- [ ] How to handle missing live data gracefully?

---

**Dependencies:** Spec 001 (base forecasting system)

**Estimated Effort:** 8-12 hours (2-3 days focused work)

**Expected Accuracy Improvement:** 15-25% reduction in forecast error
