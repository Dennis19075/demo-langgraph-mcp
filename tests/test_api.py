"""
Test cases for mock API endpoints
"""
import pytest


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "service" in data


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "version" in data


def test_satellite_precipitation(client, sample_coordinates):
    """Test satellite precipitation endpoint"""
    response = client.get(
        "/api/mock/satellite/precipitation",
        params={
            "lat": sample_coordinates["lat"],
            "lon": sample_coordinates["lon"],
            "radius_km": 50
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "source" in data
    assert "precipitation" in data
    assert data["location"]["latitude"] == sample_coordinates["lat"]


def test_fire_detection(client, sample_coordinates):
    """Test fire detection endpoint"""
    response = client.get(
        "/api/mock/fire/detection",
        params={
            "lat": sample_coordinates["lat"],
            "lon": sample_coordinates["lon"],
            "radius_km": 100
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "fires_detected" in data
    assert "fire_risk_index" in data


def test_complete_weather_report(client, sample_coordinates):
    """Test complete weather report endpoint"""
    response = client.get(
        "/api/mock/weather/complete",
        params={
            "lat": sample_coordinates["lat"],
            "lon": sample_coordinates["lon"],
            "station_id": "TEST-R01"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "satellite" in data
    assert "radar" in data
    assert "hazards" in data


def test_invalid_coordinates(client):
    """Test API with invalid coordinates"""
    response = client.get(
        "/api/mock/satellite/precipitation",
        params={
            "lat": 999,  # Invalid latitude
            "lon": -78.5249,
            "radius_km": 50
        }
    )
    assert response.status_code == 422  # Validation error
