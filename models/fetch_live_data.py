#!/usr/bin/env python3
"""
Fetch live weather data for nowcasting adjustments.

Sources:
- Open-Meteo API (cloud coverage, free, no key needed)
- Iowa State Mesonet (METAR, free)
- NOAA WPC (front analysis)
"""

import requests
import yaml
import os
from datetime import datetime, timezone
from typing import Dict, Optional, Tuple
from pathlib import Path

# Load station metadata
STATIONS_FILE = Path(__file__).parent.parent / "data" / "stations" / "stations.yaml"

def load_stations():
    """Load station metadata from YAML."""
    with open(STATIONS_FILE, 'r') as f:
        return yaml.safe_load(f)

STATIONS = load_stations()

def get_cloud_coverage(lat: float, lon: float) -> Dict:
    """
    Fetch current cloud coverage from Open-Meteo API.
    
    Args:
        lat: Latitude
        lon: Longitude
        
    Returns:
        Dict with cloud_cover_percent, ceiling_ft, layers, timestamp
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": [
            "cloud_cover",
            "cloud_cover_low", 
            "cloud_cover_mid",
            "cloud_cover_high"
        ],
        "timezone": "auto"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        current = data.get("current", {})
        
        return {
            "cloud_cover_percent": current.get("cloud_cover", 0),
            "cloud_cover_low": current.get("cloud_cover_low", 0),
            "cloud_cover_mid": current.get("cloud_cover_mid", 0),
            "cloud_cover_high": current.get("cloud_cover_high", 0),
            "ceiling_ft": None,  # Open-Meteo doesn't provide ceiling directly
            "timestamp": current.get("time"),
            "source": "open-meteo",
            "success": True
        }
    except Exception as e:
        return {
            "cloud_cover_percent": None,
            "cloud_cover_low": None,
            "cloud_cover_mid": None,
            "cloud_cover_high": None,
            "ceiling_ft": None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "open-meteo",
            "success": False,
            "error": str(e)
        }

def get_metar(station_id: str) -> Dict:
    """
    Fetch latest METAR from Iowa State Mesonet.
    
    Args:
        station_id: Station ICAO code (e.g., 'KHOU')
        
    Returns:
        Dict with temperature, clouds, wind, visibility, raw METAR
    """
    # Iowa State Mesonet ASOS API
    url = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
    
    now = datetime.now(timezone.utc)
    params = {
        "station": station_id,
        "data": "tmpc,dwpc,skyc1,skyl1,drct,sknt,vsby,mslp",
        "year1": now.year,
        "month1": now.month,
        "day1": now.day,
        "hour1": max(0, now.hour - 2),  # Last 2 hours
        "format": "json",
        "tz": "UTC"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if not data or not data.get("data"):
            return {
                "success": False,
                "error": "No METAR data available",
                "station": station_id
            }
        
        # Get most recent observation
        obs = data["data"][-1]
        
        # Parse cloud coverage from METAR
        cloud_pct = decode_metar_clouds(obs.get("skyc1", ""))
        
        return {
            "temperature_c": obs.get("tmpc"),
            "temperature_f": c_to_f(obs.get("tmpc")),
            "dewpoint_c": obs.get("dwpc"),
            "dewpoint_f": c_to_f(obs.get("dwpc")),
            "clouds": obs.get("skyc1"),
            "cloud_coverage_pct": cloud_pct,
            "ceiling_ft": obs.get("skyl1"),
            "wind_dir": obs.get("drct"),
            "wind_speed_kt": obs.get("sknt"),
            "visibility_sm": obs.get("vsby"),
            "pressure_mb": obs.get("mslp"),
            "timestamp": obs.get("valid"),
            "station": station_id,
            "success": True
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "station": station_id
        }

def c_to_f(celsius) -> Optional[float]:
    """Convert Celsius to Fahrenheit."""
    if celsius is None:
        return None
    return round((celsius * 9/5) + 32, 1)

def decode_metar_clouds(sky_cover: str) -> Optional[int]:
    """
    Decode METAR sky cover to percentage.
    
    METAR codes:
    - SKC: Sky clear (0%)
    - CLR: Clear (0%)
    - FEW: Few (1-2 oktas = 12.5-25%)
    - SCT: Scattered (3-4 oktas = 37.5-50%)
    - BKN: Broken (5-7 oktas = 62.5-87.5%)
    - OVC: Overcast (8 oktas = 100%)
    - VV: Vertical visibility (100%, obscured)
    """
    if not sky_cover:
        return None
    
    code = sky_cover[:3].upper()
    
    cloud_map = {
        "SKC": 0,
        "CLR": 0,
        "FEW": 20,
        "SCT": 45,
        "BKN": 75,
        "OVC": 100,
        "VV": 100
    }
    
    return cloud_map.get(code)

def get_front_analysis(station_id: str) -> Optional[Dict]:
    """
    Get front position relative to station from NOAA WPC analysis.
    
    Note: This is a simplified implementation. Full implementation would
    parse the WPC surface analysis charts or use a front database.
    
    Args:
        station_id: Station ICAO code
        
    Returns:
        Dict with front_type, distance_miles, movement_mph, hours_to_arrival
        or None if no fronts nearby
    """
    # For now, use a simplified approach based on station's forecast office
    # In production, this would parse WPC surface analysis or use a front database
    
    station = STATIONS.get(station_id)
    if not station:
        return None
    
    office = station.get("forecast_office")
    
    # Fetch area forecast discussion which mentions fronts
    try:
        afd = fetch_area_forecast_discussion(office)
        if afd:
            # Parse for front mentions
            front_info = parse_front_from_afd(afd, station_id)
            return front_info
    except Exception as e:
        pass
    
    return None

def fetch_area_forecast_discussion(office: str) -> Optional[str]:
    """
    Fetch Area Forecast Discussion (AFD) from NOAA.
    
    Args:
        office: NWS forecast office code (e.g., 'HGX' for Houston)
        
    Returns:
        Raw AFD text or None
    """
    url = f"https://api.weather.gov/products/types/AFD/locations/{office}"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Get the most recent AFD
        if data and "@graph" in data and len(data["@graph"]) > 0:
            product_id = data["@graph"][0].get("id")
            if product_id:
                # Fetch the actual product
                product_url = f"https://api.weather.gov/products/{product_id}"
                product_response = requests.get(product_url, timeout=10)
                product_response.raise_for_status()
                product_data = product_response.json()
                return product_data.get("productText", "")
    except Exception as e:
        pass
    
    return None

def parse_front_from_afd(afd_text: str, station_id: str) -> Optional[Dict]:
    """
    Parse front information from AFD text.
    
    This is a simplified parser. Production version would use more
    sophisticated NLP or structured data sources.
    
    Args:
        afd_text: Raw AFD text
        station_id: Station to check fronts for
        
    Returns:
        Dict with front info or None
    """
    # Simple keyword matching for now
    text_lower = afd_text.lower()
    
    front_keywords = {
        "cold front": "cold",
        "warm front": "warm",
        "stationary front": "stationary",
        "occluded front": "occluded"
    }
    
    found_fronts = []
    for keyword, front_type in front_keywords.items():
        if keyword in text_lower:
            found_fronts.append(front_type)
    
    if not found_fronts:
        return None
    
    # Look for timing mentions
    # This is very simplified - production would use actual front position data
    if "this afternoon" in text_lower or "today" in text_lower:
        timing = "today"
        hours_to_arrival = 3  # Assume arriving soon
    elif "tonight" in text_lower:
        timing = "tonight"
        hours_to_arrival = 8
    elif "tomorrow" in text_lower:
        timing = "tomorrow"
        hours_to_arrival = 24
    else:
        timing = "unknown"
        hours_to_arrival = 12
    
    return {
        "front_type": found_fronts[0],
        "timing_mentioned": timing,
        "hours_to_arrival": hours_to_arrival,
        "distance_miles": None,  # Would need actual position data
        "movement_mph": None,
        "source": "afd_parsed",
        "confidence": "low"  # Parsing text is error-prone
    }

def get_combined_live_data(station_id: str) -> Dict:
    """
    Fetch all live data sources for a station.
    
    Args:
        station_id: Station ICAO code
        
    Returns:
        Combined dict with clouds, METAR, and front data
    """
    station = STATIONS.get(station_id)
    if not station:
        return {
            "success": False,
            "error": f"Station {station_id} not found"
        }
    
    lat = station["latitude"]
    lon = station["longitude"]
    
    # Fetch all data sources
    clouds = get_cloud_coverage(lat, lon)
    metar = get_metar(station_id)
    front = get_front_analysis(station_id)
    
    # Determine best cloud source
    cloud_source = None
    if metar.get("success") and metar.get("cloud_coverage_pct") is not None:
        cloud_source = {
            "source": "metar",
            "cloud_cover_percent": metar["cloud_coverage_pct"],
            "ceiling_ft": metar.get("ceiling_ft"),
            "timestamp": metar.get("timestamp")
        }
    elif clouds.get("success"):
        cloud_source = {
            "source": "open-meteo",
            "cloud_cover_percent": clouds["cloud_cover_percent"],
            "cloud_cover_low": clouds.get("cloud_cover_low"),
            "cloud_cover_mid": clouds.get("cloud_cover_mid"),
            "cloud_cover_high": clouds.get("cloud_cover_high"),
            "timestamp": clouds.get("timestamp")
        }
    
    return {
        "station": station_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "clouds": cloud_source,
        "metar": metar if metar.get("success") else None,
        "front": front,
        "current_temp_f": metar.get("temperature_f") if metar.get("success") else None,
        "success": cloud_source is not None
    }

if __name__ == "__main__":
    # Test with Houston
    print("Testing live data fetch for KHOU (Houston)...")
    data = get_combined_live_data("KHOU")
    
    print(f"\nStation: {data['station']}")
    print(f"Success: {data['success']}")
    
    if data['clouds']:
        print(f"\nClouds:")
        print(f"  Source: {data['clouds']['source']}")
        print(f"  Coverage: {data['clouds']['cloud_cover_percent']}%")
    
    if data['metar']:
        print(f"\nMETAR:")
        print(f"  Temperature: {data['metar']['temperature_f']}°F")
        print(f"  Clouds: {data['metar']['clouds']}")
        print(f"  Wind: {data['metar']['wind_dir']}° at {data['metar']['wind_speed_kt']} kt")
    
    if data['front']:
        print(f"\nFront:")
        print(f"  Type: {data['front']['front_type']}")
        print(f"  Timing: {data['front']['timing_mentioned']}")
        print(f"  Hours to arrival: {data['front']['hours_to_arrival']}")
