#!/usr/bin/env python3
"""
Calculate temperature adjustments based on live weather data.

Key adjustments:
- Cloud Adjustment Factor (CAF): Temperature impact from cloud coverage
- Front Timing Adjustment (FTA): Temperature impact from approaching fronts
- Combined: Weighted average of both factors
"""

from datetime import datetime
from typing import Dict, Optional, Tuple

def calculate_cloud_adjustment(cloud_cover_pct: Optional[int], 
                               time_of_day: int,
                               station_type: str = "general") -> float:
    """
    Calculate temperature adjustment based on cloud coverage.
    
    Clear skies allow more solar heating → warmer
    Overcast blocks solar heating → cooler
    
    Time matters: Morning clouds matter less than afternoon clouds because
    the day hasn't heated up yet.
    
    Args:
        cloud_cover_pct: Cloud coverage 0-100
        time_of_day: Hour (0-23)
        station_type: "desert", "coastal", "general" (affects magnitude)
        
    Returns:
        Temperature adjustment in Fahrenheit (positive = warmer)
    """
    if cloud_cover_pct is None:
        return 0.0
    
    # Clamp to valid range
    cloud_cover_pct = max(0, min(100, cloud_cover_pct))
    
    # Time multiplier: when do clouds have most impact?
    # Before 10 AM: Lower impact (day still heating up)
    # 10 AM - 3 PM: Full impact (peak heating period)
    # After 3 PM: Lower impact (day already decided)
    if time_of_day < 10:
        time_multiplier = 0.4
    elif time_of_day < 15:
        time_multiplier = 1.0
    elif time_of_day < 18:
        time_multiplier = 0.5
    else:
        # Evening - clouds have minimal impact on day's high
        time_multiplier = 0.1
    
    # Base adjustment by cloud coverage
    if cloud_cover_pct < 20:
        # Clear to mostly clear
        # Solar heating can add 2-8°F depending on time
        base_adjustment = 2 + (6 * time_multiplier)
    elif cloud_cover_pct < 40:
        # Few clouds
        base_adjustment = 1 + (3 * time_multiplier)
    elif cloud_cover_pct < 60:
        # Partly cloudy
        base_adjustment = 0
    elif cloud_cover_pct < 80:
        # Mostly cloudy
        base_adjustment = -2 - (3 * time_multiplier)
    else:
        # Overcast
        base_adjustment = -5 - (5 * time_multiplier)
    
    # Station-specific modifiers
    modifiers = {
        "desert": 1.3,      # Desert = more solar heating potential
        "coastal": 0.8,     # Coastal = moderated by water
        "general": 1.0
    }
    
    modifier = modifiers.get(station_type, 1.0)
    
    return round(base_adjustment * modifier, 1)

def calculate_front_timing_adjustment(front_info: Optional[Dict],
                                       expected_high: float,
                                       current_temp: Optional[float],
                                       time_of_day: int) -> float:
    """
    Calculate temperature adjustment based on front timing.
    
    Cold front arriving before peak heating → temps won't reach potential
    Warm front arriving → temps rise but may bring clouds
    
    Args:
        front_info: Dict with front_type, hours_to_arrival, etc.
        expected_high: Base forecast high temperature
        current_temp: Current temperature (for context)
        time_of_day: Hour (0-23)
        
    Returns:
        Temperature adjustment in Fahrenheit
    """
    if not front_info:
        return 0.0
    
    front_type = front_info.get("front_type", "").lower()
    hours_to_arrival = front_info.get("hours_to_arrival")
    
    if hours_to_arrival is None:
        return 0.0
    
    # Peak heating window: 12 PM - 4 PM (roughly)
    # If front arrives during peak heating, it affects the high
    # If front arrives after 4 PM, it doesn't affect today's high
    
    if front_type == "cold":
        return _calculate_cold_front_adjustment(
            hours_to_arrival, expected_high, current_temp, time_of_day
        )
    elif front_type == "warm":
        return _calculate_warm_front_adjustment(
            hours_to_arrival, expected_high, current_temp, time_of_day
        )
    elif front_type == "stationary":
        # Stationary front = increased cloudiness, less extreme temps
        return -2.0
    else:
        return 0.0

def _calculate_cold_front_adjustment(hours_to_arrival: float,
                                      expected_high: float,
                                      current_temp: Optional[float],
                                      time_of_day: int) -> float:
    """Calculate adjustment for approaching cold front."""
    
    # If front arrives after 6 PM, no impact on today's high
    current_hour = time_of_day
    arrival_hour = current_hour + hours_to_arrival
    
    if arrival_hour >= 18:  # After 6 PM
        return 0.0
    
    # Calculate how much of the heating window is lost
    # Peak heating: 12 PM - 4 PM (16:00)
    
    if arrival_hour <= 12:
        # Front arrives before noon - temps will be suppressed all day
        # But we may have already observed this in current temp
        if current_temp and current_temp < expected_high - 10:
            # Already cooler than expected, front may have passed
            return 0.0
        return -8.0
    elif arrival_hour <= 14:
        # Front arrives early afternoon - limits heating
        return -5.0
    elif arrival_hour <= 16:
        # Front arrives mid-afternoon - may catch some peak heating
        return -3.0
    else:
        # Front arrives late afternoon - minimal impact
        return -1.0

def _calculate_warm_front_adjustment(hours_to_arrival: float,
                                      expected_high: float,
                                      current_temp: Optional[float],
                                      time_of_day: int) -> float:
    """Calculate adjustment for approaching warm front."""
    
    # Warm fronts bring warmer air but also increased cloudiness
    # Net effect is usually modest warming (+2 to +5°F)
    
    current_hour = time_of_day
    arrival_hour = current_hour + hours_to_arrival
    
    if arrival_hour >= 18:
        # Arrives tonight, no impact on today's high
        return 0.0
    
    if arrival_hour <= 12:
        # Front already here or arriving before noon
        # Provides extra warmth but clouds limit solar heating
        return +3.0
    elif arrival_hour <= 15:
        # Front arriving during peak heating
        return +5.0
    else:
        # Front arriving late
        return +2.0

def calculate_combined_adjustment(cloud_data: Optional[Dict],
                                   front_data: Optional[Dict],
                                   base_forecast: float,
                                   time_of_day: int,
                                   station_type: str = "general") -> Dict:
    """
    Calculate combined temperature adjustment from all live data sources.
    
    Weights:
    - Cloud adjustment: 60% (more reliable, direct measurement)
    - Front adjustment: 40% (less precise, timing uncertain)
    
    Args:
        cloud_data: Dict with cloud coverage info
        front_data: Dict with front timing info
        base_forecast: Base expected high temperature
        time_of_day: Current hour
        station_type: "desert", "coastal", "general"
        
    Returns:
        Dict with individual adjustments and combined result
    """
    # Extract cloud coverage
    cloud_cover = None
    if cloud_data:
        cloud_cover = cloud_data.get("cloud_cover_percent")
    
    # Calculate cloud adjustment
    cloud_adj = calculate_cloud_adjustment(
        cloud_cover, time_of_day, station_type
    )
    
    # Extract current temp if available
    current_temp = None
    if cloud_data and "current_temp_f" in cloud_data:
        current_temp = cloud_data["current_temp_f"]
    
    # Calculate front adjustment
    front_adj = calculate_front_timing_adjustment(
        front_data, base_forecast, current_temp, time_of_day
    )
    
    # Weighted combination
    # Clouds are more reliable (direct measurement)
    # Fronts are less reliable (timing estimates)
    cloud_weight = 0.6
    front_weight = 0.4
    
    # If front confidence is low, reduce its weight
    if front_data and front_data.get("confidence") == "low":
        front_weight = 0.2
        cloud_weight = 0.8
    
    combined_adj = (cloud_adj * cloud_weight) + (front_adj * front_weight)
    
    # Cap extreme adjustments
    combined_adj = max(-15, min(15, combined_adj))
    
    return {
        "cloud_adjustment": cloud_adj,
        "front_adjustment": front_adj,
        "cloud_weight": cloud_weight,
        "front_weight": front_weight,
        "combined_adjustment": round(combined_adj, 1),
        "base_forecast": base_forecast,
        "adjusted_forecast": round(base_forecast + combined_adj, 1),
        "cloud_coverage_used": cloud_cover,
        "front_type": front_data.get("front_type") if front_data else None,
        "time_of_day": time_of_day
    }

def get_station_type(station_id: str) -> str:
    """
    Determine station type for adjustment modifiers.
    
    Args:
        station_id: Station ICAO code
        
    Returns:
        "desert", "coastal", or "general"
    """
    desert_stations = ["KPHX", "KLAS"]
    coastal_stations = ["KLAX", "KSFO", "KMIA", "KJAX", "KBOS", "KLGA", "KDCA", "KSEA", "KPHL"]
    
    if station_id in desert_stations:
        return "desert"
    elif station_id in coastal_stations:
        return "coastal"
    else:
        return "general"

def format_evidence_pairs(adjustment_result: Dict) -> list:
    """
    Format adjustment results as evidence pairs for daily brief.
    
    Args:
        adjustment_result: Output from calculate_combined_adjustment
        
    Returns:
        List of evidence pair dicts
    """
    evidence = []
    
    # Cloud evidence
    cloud_pct = adjustment_result.get("cloud_coverage_used")
    if cloud_pct is not None:
        cloud_adj = adjustment_result.get("cloud_adjustment", 0)
        if abs(cloud_adj) >= 1:
            evidence.append({
                "signal": "Live cloud coverage",
                "value": f"{cloud_pct}%",
                "prediction": f"{cloud_adj:+.1f}°F adjustment",
                "confidence": "high"
            })
    
    # Front evidence
    front_type = adjustment_result.get("front_type")
    if front_type:
        front_adj = adjustment_result.get("front_adjustment", 0)
        evidence.append({
            "signal": f"{front_type.title()} front approaching",
            "value": "Per AFD analysis",
            "prediction": f"{front_adj:+.1f}°F adjustment",
            "confidence": "moderate"
        })
    
    # Combined result
    combined = adjustment_result.get("combined_adjustment", 0)
    if abs(combined) >= 1:
        evidence.append({
            "signal": "Live data combined adjustment",
            "value": f"{combined:+.1f}°F",
            "prediction": f"Adjusted high: {adjustment_result['adjusted_forecast']}°F",
            "confidence": "moderate"
        })
    
    return evidence

if __name__ == "__main__":
    # Test examples
    print("Cloud Adjustment Tests:")
    print("-" * 50)
    
    # Clear morning
    adj = calculate_cloud_adjustment(10, 8)
    print(f"Clear skies (10%), 8 AM: {adj:+.1f}°F")
    
    # Clear afternoon
    adj = calculate_cloud_adjustment(10, 13)
    print(f"Clear skies (10%), 1 PM: {adj:+.1f}°F")
    
    # Overcast afternoon
    adj = calculate_cloud_adjustment(100, 13)
    print(f"Overcast (100%), 1 PM: {adj:+.1f}°F")
    
    # Desert clear afternoon
    adj = calculate_cloud_adjustment(10, 13, "desert")
    print(f"Desert clear (10%), 1 PM: {adj:+.1f}°F")
    
    print("\nFront Adjustment Tests:")
    print("-" * 50)
    
    # Cold front arriving soon
    front = {"front_type": "cold", "hours_to_arrival": 2}
    adj = calculate_front_timing_adjustment(front, 72, 65, 12)
    print(f"Cold front 2 hours out, 12 PM: {adj:+.1f}°F")
    
    # Cold front arriving tonight
    front = {"front_type": "cold", "hours_to_arrival": 8}
    adj = calculate_front_timing_adjustment(front, 72, 65, 12)
    print(f"Cold front 8 hours out (tonight), 12 PM: {adj:+.1f}°F")
    
    # Warm front arriving
    front = {"front_type": "warm", "hours_to_arrival": 3}
    adj = calculate_front_timing_adjustment(front, 70, 60, 11)
    print(f"Warm front 3 hours out, 11 AM: {adj:+.1f}°F")
    
    print("\nCombined Adjustment Test:")
    print("-" * 50)
    
    cloud_data = {"cloud_cover_percent": 25}
    front_data = {"front_type": "cold", "hours_to_arrival": 4}
    
    result = calculate_combined_adjustment(
        cloud_data, front_data, 72, 11, "general"
    )
    
    print(f"Base forecast: {result['base_forecast']}°F")
    print(f"Cloud adjustment: {result['cloud_adjustment']:+.1f}°F")
    print(f"Front adjustment: {result['front_adjustment']:+.1f}°F")
    print(f"Combined: {result['combined_adjustment']:+.1f}°F")
    print(f"Adjusted forecast: {result['adjusted_forecast']}°F")
