# Mock Data Sources - Satellite & Radar Data
# These simulate real satellite and radar APIs for testing

from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random


class MockSatelliteAPI:
    """Mock API for satellite data - simulates precipitation, temperature, cloud cover"""
    
    @staticmethod
    def get_precipitation_data(lat: float, lon: float, radius_km: int = 50) -> Dict:
        """Simulate precipitation data from satellite"""
        return {
            "source": "SATELLITE-GOES-16",
            "timestamp": datetime.now().isoformat(),
            "location": {
                "latitude": lat,
                "longitude": lon,
                "radius_km": radius_km
            },
            "precipitation": {
                "current_mm_per_hour": round(random.uniform(0, 25), 2),
                "last_24h_total_mm": round(random.uniform(0, 100), 2),
                "forecast_next_6h_mm": round(random.uniform(0, 40), 2),
                "intensity": random.choice(["none", "light", "moderate", "heavy", "extreme"])
            },
            "cloud_data": {
                "coverage_percent": random.randint(0, 100),
                "cloud_top_temp_celsius": round(random.uniform(-60, 15), 1),
                "type": random.choice(["clear", "cumulus", "stratus", "cumulonimbus", "cirrus"])
            },
            "quality": "high",
            "resolution_meters": 1000
        }
    
    @staticmethod
    def get_wind_data(lat: float, lon: float) -> Dict:
        """Simulate wind data from satellite"""
        return {
            "source": "SATELLITE-METEOSAT",
            "timestamp": datetime.now().isoformat(),
            "location": {
                "latitude": lat,
                "longitude": lon
            },
            "wind": {
                "speed_km_h": round(random.uniform(0, 120), 1),
                "direction_degrees": random.randint(0, 359),
                "direction_cardinal": random.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]),
                "gusts_km_h": round(random.uniform(0, 150), 1),
                "category": random.choice(["calm", "light", "moderate", "strong", "storm", "hurricane"])
            },
            "atmospheric_pressure_hpa": round(random.uniform(980, 1030), 1),
            "quality": "high"
        }
    
    @staticmethod
    def get_temperature_data(lat: float, lon: float) -> Dict:
        """Simulate temperature data from satellite"""
        return {
            "source": "SATELLITE-LANDSAT-9",
            "timestamp": datetime.now().isoformat(),
            "location": {
                "latitude": lat,
                "longitude": lon
            },
            "temperature": {
                "surface_celsius": round(random.uniform(-10, 45), 1),
                "air_2m_celsius": round(random.uniform(-5, 40), 1),
                "feels_like_celsius": round(random.uniform(-8, 43), 1),
                "dew_point_celsius": round(random.uniform(-15, 30), 1)
            },
            "humidity_percent": random.randint(20, 100),
            "heat_index": random.choice(["comfortable", "caution", "extreme_caution", "danger"]),
            "quality": "medium"
        }


class MockRadarAPI:
    """Mock API for radar data - simulates weather radar information"""
    
    @staticmethod
    def get_radar_precipitation(station_id: str, lat: float, lon: float) -> Dict:
        """Simulate weather radar precipitation data"""
        return {
            "source": f"RADAR-STATION-{station_id}",
            "timestamp": datetime.now().isoformat(),
            "station": {
                "id": station_id,
                "name": f"Weather Radar {station_id}",
                "location": {
                    "latitude": lat,
                    "longitude": lon
                }
            },
            "precipitation": {
                "detected": random.choice([True, False]),
                "intensity_dbz": round(random.uniform(-10, 70), 1),
                "rain_rate_mm_h": round(random.uniform(0, 50), 2),
                "accumulation_1h_mm": round(random.uniform(0, 30), 2),
                "accumulation_3h_mm": round(random.uniform(0, 80), 2),
                "type": random.choice(["none", "rain", "snow", "hail", "mixed"])
            },
            "coverage_radius_km": 250,
            "quality": "excellent"
        }
    
    @staticmethod
    def get_radar_storm_detection(station_id: str) -> Dict:
        """Simulate storm detection from radar"""
        has_storm = random.choice([True, False])
        return {
            "source": f"RADAR-STATION-{station_id}",
            "timestamp": datetime.now().isoformat(),
            "station_id": station_id,
            "storm_detected": has_storm,
            "storms": [
                {
                    "id": f"STORM-{i+1}",
                    "location": {
                        "latitude": round(random.uniform(-90, 90), 4),
                        "longitude": round(random.uniform(-180, 180), 4)
                    },
                    "intensity": random.choice(["weak", "moderate", "severe", "extreme"]),
                    "movement": {
                        "speed_km_h": round(random.uniform(10, 80), 1),
                        "direction_degrees": random.randint(0, 359)
                    },
                    "size_km": round(random.uniform(5, 50), 1),
                    "tops_height_km": round(random.uniform(8, 18), 1),
                    "hail_probability_percent": random.randint(0, 100),
                    "tornado_risk": random.choice(["none", "low", "moderate", "high"])
                }
                for i in range(random.randint(0, 3) if has_storm else 0)
            ],
            "quality": "excellent"
        }


class MockFloodAPI:
    """Mock API for flood detection and monitoring"""
    
    @staticmethod
    def get_flood_risk(lat: float, lon: float) -> Dict:
        """Simulate flood risk assessment"""
        risk_level = random.choice(["minimal", "low", "moderate", "high", "extreme"])
        return {
            "source": "FLOOD-MONITORING-NETWORK",
            "timestamp": datetime.now().isoformat(),
            "location": {
                "latitude": lat,
                "longitude": lon
            },
            "flood_risk": {
                "level": risk_level,
                "probability_percent": random.randint(0, 100),
                "severity": random.choice(["none", "minor", "moderate", "major", "catastrophic"])
            },
            "river_data": {
                "water_level_meters": round(random.uniform(0, 15), 2),
                "normal_level_meters": round(random.uniform(2, 8), 2),
                "flood_stage_meters": round(random.uniform(8, 12), 2),
                "trend": random.choice(["falling", "stable", "rising", "rising_rapidly"])
            },
            "soil_saturation_percent": random.randint(0, 100),
            "drainage_capacity_percent": random.randint(0, 100),
            "forecast_next_24h": random.choice(["improving", "stable", "worsening", "critical"]),
            "alert_level": random.choice(["none", "advisory", "watch", "warning", "emergency"])
        }
    
    @staticmethod
    def get_historical_floods(lat: float, lon: float, days_back: int = 30) -> Dict:
        """Simulate historical flood data"""
        num_events = random.randint(0, 5)
        return {
            "source": "FLOOD-HISTORICAL-DATABASE",
            "timestamp": datetime.now().isoformat(),
            "location": {
                "latitude": lat,
                "longitude": lon
            },
            "period_days": days_back,
            "flood_events": [
                {
                    "date": (datetime.now() - timedelta(days=random.randint(1, days_back))).isoformat(),
                    "severity": random.choice(["minor", "moderate", "major"]),
                    "max_water_level_meters": round(random.uniform(8, 20), 2),
                    "duration_hours": random.randint(6, 72),
                    "affected_area_km2": round(random.uniform(10, 500), 1)
                }
                for _ in range(num_events)
            ]
        }


class MockFireAPI:
    """Mock API for fire/wildfire detection"""
    
    @staticmethod
    def get_fire_detection(lat: float, lon: float, radius_km: int = 100) -> Dict:
        """Simulate fire/wildfire detection"""
        fires_detected = random.choice([True, False, False])  # Less common
        return {
            "source": "FIRE-DETECTION-SATELLITE",
            "timestamp": datetime.now().isoformat(),
            "location": {
                "latitude": lat,
                "longitude": lon,
                "search_radius_km": radius_km
            },
            "fires_detected": fires_detected,
            "active_fires": [
                {
                    "id": f"FIRE-{i+1}",
                    "location": {
                        "latitude": round(lat + random.uniform(-1, 1), 4),
                        "longitude": round(lon + random.uniform(-1, 1), 4)
                    },
                    "confidence_percent": random.randint(60, 100),
                    "brightness_kelvin": round(random.uniform(320, 450), 1),
                    "fire_radiative_power_mw": round(random.uniform(10, 500), 1),
                    "size_estimated_hectares": round(random.uniform(1, 1000), 1),
                    "type": random.choice(["vegetation", "structural", "wildfire", "agricultural"]),
                    "intensity": random.choice(["low", "moderate", "high", "extreme"]),
                    "spread_rate": random.choice(["contained", "slow", "moderate", "rapid"])
                }
                for i in range(random.randint(1, 4) if fires_detected else 0)
            ],
            "fire_risk_index": random.randint(0, 100),
            "vegetation_dryness_percent": random.randint(0, 100),
            "wind_factor": random.choice(["favorable", "neutral", "concerning", "dangerous"])
        }
    
    @staticmethod
    def get_fire_risk_forecast(lat: float, lon: float) -> Dict:
        """Simulate fire risk forecast"""
        return {
            "source": "FIRE-RISK-MODEL",
            "timestamp": datetime.now().isoformat(),
            "location": {
                "latitude": lat,
                "longitude": lon
            },
            "current_risk": {
                "level": random.choice(["low", "moderate", "high", "very_high", "extreme"]),
                "index": random.randint(0, 100)
            },
            "forecast_24h": {
                "risk_trend": random.choice(["decreasing", "stable", "increasing"]),
                "max_risk_level": random.choice(["moderate", "high", "very_high", "extreme"])
            },
            "contributing_factors": {
                "temperature_celsius": round(random.uniform(20, 45), 1),
                "humidity_percent": random.randint(10, 60),
                "wind_speed_km_h": round(random.uniform(0, 60), 1),
                "days_since_rain": random.randint(0, 60),
                "vegetation_moisture_percent": random.randint(10, 80)
            },
            "recommendations": random.choice([
                "No restrictions",
                "Burn permits required",
                "Open fires prohibited",
                "Total fire ban in effect"
            ])
        }
