#!/usr/bin/env python3
"""
Generate daily weather forecasts using superforecasting methodology.
Now with live data integration for cloud and front adjustments.

Usage:
    python3 generate_forecasts.py --date 2026-02-26 --stations KHOU,KMDW
    python3 generate_forecasts.py --date today --all --live
    python3 generate_forecasts.py --date today --stations KHOU --live --nowcast
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional

# Import our new modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from fetch_live_data import get_combined_live_data, load_stations
    from calculate_adjustments import (
        calculate_combined_adjustment,
        get_station_type,
        format_evidence_pairs
    )
    LIVE_DATA_AVAILABLE = True
except ImportError:
    LIVE_DATA_AVAILABLE = False
    print("Warning: Live data modules not available. Install requirements: pip install pyyaml requests")

# All 22 stations
ALL_STATIONS = [
    "KLAX", "KHOU", "KMDW", "KBKF", "KLGA", "KDCA", "KSFO", "KMIA",
    "KAUS", "KBOS", "KATL", "KLAS", "KDTW", "KDFW", "KCLT", "KSEA",
    "KOKC", "KPHL", "KMSP", "KBNA", "KSAT", "KPHX", "KJAX"
]

# Simplified climate normals (production: load from NOAA)
CLIMATE_NORMALS = {
    "KLAX": {"annual": 72, "winter": 68, "spring": 70, "summer": 77, "fall": 72, "std_dev": 6},
    "KHOU": {"annual": 79, "winter": 65, "spring": 74, "summer": 92, "fall": 78, "std_dev": 7},
    "KMDW": {"annual": 59, "winter": 32, "spring": 52, "summer": 82, "fall": 60, "std_dev": 9},
    "KBKF": {"annual": 65, "winter": 45, "spring": 58, "summer": 85, "fall": 66, "std_dev": 10},
    "KLGA": {"annual": 63, "winter": 40, "spring": 55, "summer": 80, "fall": 64, "std_dev": 8},
    "KDCA": {"annual": 67, "winter": 45, "spring": 60, "summer": 85, "fall": 68, "std_dev": 8},
    "KSFO": {"annual": 65, "winter": 58, "spring": 64, "summer": 70, "fall": 68, "std_dev": 6},
    "KMIA": {"annual": 84, "winter": 77, "spring": 82, "summer": 90, "fall": 85, "std_dev": 5},
    "KAUS": {"annual": 80, "winter": 63, "spring": 76, "summer": 95, "fall": 79, "std_dev": 7},
    "KBOS": {"annual": 59, "winter": 37, "spring": 52, "summer": 80, "fall": 61, "std_dev": 9},
    "KATL": {"annual": 72, "winter": 55, "spring": 70, "summer": 88, "fall": 73, "std_dev": 7},
    "KLAS": {"annual": 80, "winter": 58, "spring": 76, "summer": 102, "fall": 81, "std_dev": 8},
    "KDTW": {"annual": 60, "winter": 34, "spring": 54, "summer": 82, "fall": 62, "std_dev": 9},
    "KDFW": {"annual": 77, "winter": 58, "spring": 73, "summer": 96, "fall": 78, "std_dev": 8},
    "KCLT": {"annual": 72, "winter": 55, "spring": 70, "summer": 88, "fall": 73, "std_dev": 7},
    "KSEA": {"annual": 61, "winter": 48, "spring": 58, "summer": 75, "fall": 62, "std_dev": 7},
    "KOKC": {"annual": 72, "winter": 50, "spring": 68, "summer": 92, "fall": 73, "std_dev": 10},
    "KPHL": {"annual": 66, "winter": 42, "spring": 60, "summer": 84, "fall": 67, "std_dev": 8},
    "KMSP": {"annual": 55, "winter": 24, "spring": 48, "summer": 80, "fall": 57, "std_dev": 11},
    "KBNA": {"annual": 71, "winter": 50, "spring": 68, "summer": 89, "fall": 72, "std_dev": 8},
    "KSAT": {"annual": 80, "winter": 63, "spring": 76, "summer": 95, "fall": 79, "std_dev": 7},
    "KPHX": {"annual": 87, "winter": 67, "spring": 82, "summer": 106, "fall": 86, "std_dev": 7},
    "KJAX": {"annual": 79, "winter": 65, "spring": 76, "summer": 91, "fall": 80, "std_dev": 6},
}

def get_climate_normal(station: str, month: int, day: int) -> Tuple[float, float]:
    """Get 30-year climate normal high and std dev for station/date."""
    data = CLIMATE_NORMALS.get(station, {"annual": 70, "winter": 50, "spring": 65, "summer": 80, "fall": 65, "std_dev": 7})
    
    # Select season based on month
    if month in [12, 1, 2]:
        base = data["winter"]
    elif month in [3, 4, 5]:
        base = data["spring"]
    elif month in [6, 7, 8]:
        base = data["summer"]
    else:
        base = data["fall"]
    
    return base, data["std_dev"]

def get_model_consensus(station: str, date: str) -> Dict:
    """Fetch model forecast consensus (placeholder for future implementation)."""
    # TODO: Implement NOAA model API calls
    return {
        "gfs_high": None,
        "ecmwf_high": None,
        "nam_high": None,
        "consensus": None,
        "confidence": "low"
    }

def calculate_base_forecast(station: str, date: str) -> Dict:
    """Calculate base forecast from climate normals and models."""
    dt = datetime.strptime(date, "%Y-%m-%d")
    month, day = dt.month, dt.day
    
    # Step 1: Base rate (climate normal)
    base_temp, std_dev = get_climate_normal(station, month, day)
    
    # Step 2: Model adjustment (placeholder)
    models = get_model_consensus(station, date)
    model_adjustment = 0  # Placeholder
    
    # Step 3: Calculate expected high
    expected_high = base_temp + model_adjustment
    
    return {
        "station": station,
        "date": date,
        "base_high": round(expected_high, 1),
        "std_dev": std_dev,
        "base_rate": base_temp,
        "model_consensus": models.get("consensus"),
        "confidence": models.get("confidence", "low") if models.get("consensus") else "low (no model data)"
    }

def calculate_nowcast(station: str, date: str, use_live: bool = True) -> Dict:
    """
    Generate temperature forecast with optional live data adjustments.
    
    Args:
        station: Station ICAO code
        date: Date string YYYY-MM-DD
        use_live: Whether to fetch and apply live data adjustments
        
    Returns:
        Complete forecast with ranges, adjustments, and evidence pairs
    """
    # Get base forecast
    base = calculate_base_forecast(station, date)
    base_high = base["base_high"]
    std_dev = base["std_dev"]
    
    # Initialize with base forecast
    adjusted_high = base_high
    live_data = None
    adjustments = None
    additional_evidence = []
    
    # Apply live data adjustments if requested and available
    if use_live and LIVE_DATA_AVAILABLE:
        try:
            # Fetch live data
            live_data = get_combined_live_data(station)
            
            if live_data.get("success"):
                # Get current hour for time-dependent adjustments
                current_hour = datetime.now().hour
                station_type = get_station_type(station)
                
                # Calculate adjustments
                cloud_data = live_data.get("clouds", {})
                front_data = live_data.get("front")
                current_temp = live_data.get("current_temp_f")
                
                adjustments = calculate_combined_adjustment(
                    cloud_data=cloud_data,
                    front_data=front_data,
                    base_forecast=base_high,
                    time_of_day=current_hour,
                    station_type=station_type
                )
                
                # Apply adjustment
                adjusted_high = adjustments["adjusted_forecast"]
                
                # Generate evidence pairs from adjustments
                additional_evidence = format_evidence_pairs(adjustments)
        except Exception as e:
            # Live data failed, fall back to base forecast
            additional_evidence.append({
                "signal": "Live data unavailable",
                "value": str(e),
                "prediction": "Using base forecast",
                "confidence": "low"
            })
    
    # Calculate probability ranges using adjusted high
    # 50% confidence interval (0.67 std dev)
    lower_50 = adjusted_high - (0.67 * std_dev)
    upper_50 = adjusted_high + (0.67 * std_dev)
    
    # 70% confidence interval (1.04 std dev)
    lower_70 = adjusted_high - (1.04 * std_dev)
    upper_70 = adjusted_high + (1.04 * std_dev)
    
    # 90% confidence interval (1.64 std dev)
    lower_90 = adjusted_high - (1.64 * std_dev)
    upper_90 = adjusted_high + (1.64 * std_dev)
    
    # Build evidence pairs
    evidence_pairs = [
        {
            "signal": "30-year climate normal",
            "value": f"{base['base_rate']}°F",
            "prediction": "Baseline expectation",
            "confidence": "high"
        }
    ]
    
    # Add model evidence if available
    if base.get("model_consensus"):
        evidence_pairs.append({
            "signal": "Model consensus",
            "value": f"{base['model_consensus']}°F",
            "prediction": f"Adjust {'up' if base['model_consensus'] > base['base_rate'] else 'down'}",
            "confidence": base.get("confidence", "moderate")
        })
    
    # Add live data evidence
    evidence_pairs.extend(additional_evidence)
    
    # Add current temp observation if available
    if live_data and live_data.get("current_temp_f"):
        temp = live_data["current_temp_f"]
        evidence_pairs.append({
            "signal": "Current temperature",
            "value": f"{temp}°F",
            "prediction": "Live observation",
            "confidence": "high"
        })
    
    # Determine final confidence
    confidence = base.get("confidence", "low")
    if live_data and live_data.get("success"):
        if adjustments and abs(adjustments.get("combined_adjustment", 0)) > 3:
            confidence += " (adjusted for live conditions)"
        else:
            confidence += " (live data confirms base forecast)"
    
    return {
        "station": station,
        "date": date,
        "expected_high": round(adjusted_high, 1),
        "base_high": round(base_high, 1),
        "adjustment": round(adjusted_high - base_high, 1),
        "range_50": (round(lower_50, 1), round(upper_50, 1)),
        "range_70": (round(lower_70, 1), round(upper_70, 1)),
        "range_90": (round(lower_90, 1), round(upper_90, 1)),
        "std_dev": std_dev,
        "evidence_pairs": evidence_pairs,
        "live_data": live_data if use_live else None,
        "adjustments": adjustments,
        "confidence": confidence
    }

def generate_daily_brief(stations: List[str], date: str, use_live: bool = True) -> str:
    """Generate formatted daily briefing with live data."""
    forecasts = []
    for station in stations:
        forecast = calculate_nowcast(station, date, use_live=use_live)
        forecasts.append(forecast)
    
    # Format as markdown
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M %Z")
    md = f"# Daily Weather Brief — {date}\n\n"
    md += f"**Generated:** {current_time}\n"
    md += f"**Method:** Superforecasting with live data adjustments\n\n"
    
    # Summary table
    md += "## Summary\n\n"
    md += "| Station | Expected | 50% Range | Adjustment | Confidence |\n"
    md += "|---------|----------|-----------|------------|------------|\n"
    
    for f in forecasts:
        adj = f"{f['adjustment']:+.1f}°F" if f['adjustment'] != 0 else "—"
        md += f"| {f['station']} | {f['expected_high']}°F | "
        md += f"{f['range_50'][0]}-{f['range_50'][1]}°F | "
        md += f"{adj} | {f['confidence']} |\n"
    
    md += "\n---\n\n"
    
    # Detailed forecasts
    md += "## Detailed Forecasts\n\n"
    
    for f in forecasts:
        md += f"### {f['station']}\n\n"
        
        if f['adjustment'] != 0:
            md += f"**Expected High:** {f['expected_high']}°F "
            md += f"(adjusted from {f['base_high']}°F)\n\n"
        else:
            md += f"**Expected High:** {f['expected_high']}°F\n\n"
        
        md += f"**50% Range:** {f['range_50'][0]}°F — {f['range_50'][1]}°F\n"
        md += f"**70% Range:** {f['range_70'][0]}°F — {f['range_70'][1]}°F\n"
        md += f"**90% Range:** {f['range_90'][0]}°F — {f['range_90'][1]}°F\n\n"
        
        md += f"**Confidence:** {f['confidence']}\n\n"
        
        # Live data section
        if f.get('live_data') and f['live_data'].get('success'):
            md += "**Live Conditions:**\n"
            
            clouds = f['live_data'].get('clouds', {})
            if clouds and clouds.get('cloud_cover_percent') is not None:
                md += f"- ☁️ **Cloud Coverage:** {clouds['cloud_cover_percent']}%"
                if f.get('adjustments'):
                    cloud_adj = f['adjustments'].get('cloud_adjustment', 0)
                    if abs(cloud_adj) >= 0.5:
                        md += f" ({cloud_adj:+.1f}°F)"
                md += "\n"
            
            if f['live_data'].get('current_temp_f'):
                md += f"- 🌡️ **Current Temperature:** {f['live_data']['current_temp_f']}°F\n"
            
            metar = f['live_data'].get('metar')
            if metar and metar.get('wind_speed_kt'):
                md += f"- 💨 **Wind:** {metar['wind_dir']}° at {metar['wind_speed_kt']} kt\n"
            
            front = f['live_data'].get('front')
            if front:
                md += f"- 🌪️ **Front:** {front['front_type'].title()} front, "
                md += f"arriving {front['timing_mentioned']}\n"
            
            md += "\n"
        
        # Evidence pairs
        if f['evidence_pairs']:
            md += "**Evidence:**\n"
            for ep in f['evidence_pairs']:
                md += f"- {ep['signal']}: {ep['value']} → {ep['prediction']}"
                if ep.get('confidence'):
                    md += f" ({ep['confidence']})"
                md += "\n"
            md += "\n"
        
        md += "---\n\n"
    
    return md

def main():
    parser = argparse.ArgumentParser(description="Generate weather forecasts")
    parser.add_argument("--date", default="today", help="Date (YYYY-MM-DD or 'today')")
    parser.add_argument("--stations", default="all", help="Comma-separated station IDs or 'all'")
    parser.add_argument("--output", default="daily_briefs", help="Output directory")
    parser.add_argument("--live", action="store_true", help="Use live data for adjustments")
    parser.add_argument("--nowcast", action="store_true", help="Nowcast mode (live data only)")
    
    args = parser.parse_args()
    
    # Parse date
    if args.date == "today":
        date = datetime.now().strftime("%Y-%m-%d")
    else:
        date = args.date
    
    # Parse stations
    if args.stations == "all":
        stations = ALL_STATIONS
    else:
        stations = [s.strip().upper() for s in args.stations.split(",")]
    
    # Determine live data usage
    use_live = args.live or args.nowcast
    
    print(f"Generating forecasts for {len(stations)} stations on {date}")
    if use_live:
        if LIVE_DATA_AVAILABLE:
            print("Live data adjustments enabled ☁️")
        else:
            print("Warning: Live data requested but modules not available")
            print("Install: pip install pyyaml requests")
    
    # Generate forecasts
    brief = generate_daily_brief(stations, date, use_live=use_live)
    
    # Save to file
    os.makedirs(args.output, exist_ok=True)
    suffix = "-live" if use_live else ""
    filename = f"{args.output}/brief-{date}{suffix}.md"
    with open(filename, "w") as f:
        f.write(brief)
    
    print(f"\nSaved to {filename}")
    
    # Print summary
    print("\n" + "="*60)
    print(brief[:1500] + "..." if len(brief) > 1500 else brief)

if __name__ == "__main__":
    main()
