# Station Metadata

Reference data for all 22 weather stations.

## Format

```yaml
station_id: KHOU
name: William P. Hobby Airport
city: Houston
state: TX
latitude: 29.6454
longitude: -95.2789
elevation_ft: 46
climate_zone: humid_subtropical
noaa_id: USW00012960
timezone: America/Chicago

# Climate normals (1991-2020)
climate_normals:
  annual_high: 79.2
  annual_low: 61.8
  jan_high: 63.8
  feb_high: 67.8
  mar_high: 74.3
  # ... etc

# Forecasting characteristics
challenges:
  - sea_breeze
  - afternoon_thunderstorms
  - urban_heat_island

predictability_score: 6.5  # 1-10 (10 = easiest)
# Houston is moderately difficult due to convection
```

## Station Reference Table

| ID | Name | City | State | Lat | Lon | Elev | Zone | Predictability |
|----|------|------|-------|-----|-----|------|------|----------------|
| KLAX | Los Angeles Intl | Los Angeles | CA | 33.9425 | -118.4081 | 125 | Mediterranean | 7.0 |
| KHOU | William P Hobby | Houston | TX | 29.6454 | -95.2789 | 46 | Humid Subtropical | 6.5 |
| KMDW | Chicago Midway | Chicago | IL | 41.7860 | -87.7524 | 620 | Continental | 5.5 |
| KBKF | Buckley AFB | Denver | CO | 39.7017 | -104.7519 | 5662 | Semi-arid | 5.0 |
| KLGA | LaGuardia | New York | NY | 40.7772 | -73.8726 | 21 | Humid Subtropical | 6.0 |
| KDCA | Reagan National | Washington | DC | 38.8521 | -77.0372 | 13 | Humid Subtropical | 6.0 |
| KSFO | San Francisco Intl | San Francisco | CA | 37.6213 | -122.3790 | 13 | Mediterranean | 6.5 |
| KMIA | Miami Intl | Miami | FL | 25.7959 | -80.2870 | 11 | Tropical | 6.0 |
| KAUS | Austin-Bergstrom | Austin | TX | 30.1975 | -97.6664 | 489 | Humid Subtropical | 6.5 |
| KBOS | Logan Intl | Boston | MA | 42.3656 | -71.0096 | 20 | Continental | 5.5 |
| KATL | Hartsfield-Jackson | Atlanta | GA | 33.6407 | -84.4277 | 1026 | Humid Subtropical | 6.0 |
| KLAS | Harry Reid Intl | Las Vegas | NV | 36.0840 | -115.1537 | 2181 | Desert | 7.5 |
| KDTW | Detroit Metro | Detroit | MI | 42.2124 | -83.3534 | 645 | Continental | 5.5 |
| KDFW | Dallas-Fort Worth | Dallas | TX | 32.8968 | -97.0380 | 607 | Humid Subtropical | 6.5 |
| KCLT | Charlotte Douglas | Charlotte | NC | 35.2140 | -80.9431 | 748 | Humid Subtropical | 6.5 |
| KSEA | Seattle-Tacoma | Seattle | WA | 47.4502 | -122.3088 | 433 | Marine West Coast | 5.5 |
| KOKC | Will Rogers World | Oklahoma City | OK | 35.3931 | -97.6007 | 1295 | Continental | 5.5 |
| KPHL | Philadelphia Intl | Philadelphia | PA | 39.8744 | -75.2424 | 36 | Humid Subtropical | 6.0 |
| KMSP | Minneapolis-St Paul | Minneapolis | MN | 44.8848 | -93.2223 | 841 | Continental | 5.0 |
| KBNA | Nashville Intl | Nashville | TN | 36.1263 | -86.6774 | 599 | Humid Subtropical | 6.5 |
| KSAT | San Antonio Intl | San Antonio | TX | 29.5337 | -98.4698 | 809 | Humid Subtropical | 6.5 |
| KPHX | Phoenix Sky Harbor | Phoenix | AZ | 33.4343 | -112.0116 | 1135 | Desert | 7.5 |
| KJAX | Jacksonville Intl | Jacksonville | FL | 30.4941 | -81.6879 | 30 | Humid Subtropical | 6.5 |

## Predictability Rankings

**Easiest (7.0+):**
- KLAS, KPHX (Desert = stable, predictable)
- KLAX (Marine layer pattern is regular)

**Hardest (5.0-5.5):**
- KMSP (Extreme cold, lake effect)
- KBKF (Elevation, mountain weather)
- KSEA (Marine layer timing is tricky)

**Most Profitable to Beat Networks:**
- KMDW (Chicago = volatile, networks miss)
- KBOS (Nor'easters are hard)
- KDFW (Severe weather timing)

## Notes

Predictability scores are subjective estimates based on:
- Climate stability
- Model skill in region
- Frequency of extreme events
- Topographic complexity
