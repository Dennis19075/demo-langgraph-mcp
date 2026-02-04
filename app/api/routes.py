# FastAPI API Endpoints
# Mock data sources + AI agent chat

from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.services.mock_data_sources import (
    MockSatelliteAPI, 
    MockRadarAPI, 
    MockFloodAPI, 
    MockFireAPI
)
from app.services.agent_service import chat

router = APIRouter()


# ========== AGENT CHAT ENDPOINT ==========

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default"

class ChatResponse(BaseModel):
    response: str
    session_id: str


@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest):
    """
    Chat with the AI weather agent.
    Ask questions in natural language about weather, satellites, radar, floods, fires, etc.
    
    Examples:
    - "What's the weather at coordinates -0.23, -78.52?"
    - "Are there any fires detected nearby?"
    - "Show me precipitation data for Quito"
    """
    try:
        response = chat(request.message, request.session_id)
        return ChatResponse(
            response=response,
            session_id=request.session_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")


# ========== SATELLITE ENDPOINTS ==========

@router.get("/mock/satellite/precipitation")
async def get_satellite_precipitation(
    lat: float = Query(..., description="Latitude", ge=-90, le=90),
    lon: float = Query(..., description="Longitude", ge=-180, le=180),
    radius_km: int = Query(50, description="Radius in kilometers", ge=1, le=500)
):
    """Get precipitation data from satellite"""
    return MockSatelliteAPI.get_precipitation_data(lat, lon, radius_km)


@router.get("/mock/satellite/wind")
async def get_satellite_wind(
    lat: float = Query(..., description="Latitude", ge=-90, le=90),
    lon: float = Query(..., description="Longitude", ge=-180, le=180)
):
    """Get wind data from satellite"""
    return MockSatelliteAPI.get_wind_data(lat, lon)


@router.get("/mock/satellite/temperature")
async def get_satellite_temperature(
    lat: float = Query(..., description="Latitude", ge=-90, le=90),
    lon: float = Query(..., description="Longitude", ge=-180, le=180)
):
    """Get temperature data from satellite"""
    return MockSatelliteAPI.get_temperature_data(lat, lon)


# ========== RADAR ENDPOINTS ==========

@router.get("/mock/radar/precipitation")
async def get_radar_precipitation(
    station_id: str = Query(..., description="Radar station ID"),
    lat: float = Query(..., description="Latitude", ge=-90, le=90),
    lon: float = Query(..., description="Longitude", ge=-180, le=180)
):
    """Get precipitation data from weather radar"""
    return MockRadarAPI.get_radar_precipitation(station_id, lat, lon)


@router.get("/mock/radar/storms")
async def get_radar_storms(
    station_id: str = Query(..., description="Radar station ID")
):
    """Get storm detection data from weather radar"""
    return MockRadarAPI.get_radar_storm_detection(station_id)


# ========== FLOOD ENDPOINTS ==========

@router.get("/mock/flood/risk")
async def get_flood_risk(
    lat: float = Query(..., description="Latitude", ge=-90, le=90),
    lon: float = Query(..., description="Longitude", ge=-180, le=180)
):
    """Get flood risk assessment for a location"""
    return MockFloodAPI.get_flood_risk(lat, lon)


@router.get("/mock/flood/historical")
async def get_historical_floods(
    lat: float = Query(..., description="Latitude", ge=-90, le=90),
    lon: float = Query(..., description="Longitude", ge=-180, le=180),
    days_back: int = Query(30, description="Days to look back", ge=1, le=365)
):
    """Get historical flood data for a location"""
    return MockFloodAPI.get_historical_floods(lat, lon, days_back)


# ========== FIRE ENDPOINTS ==========

@router.get("/mock/fire/detection")
async def get_fire_detection(
    lat: float = Query(..., description="Latitude", ge=-90, le=90),
    lon: float = Query(..., description="Longitude", ge=-180, le=180),
    radius_km: int = Query(100, description="Search radius in kilometers", ge=1, le=500)
):
    """Get active fire detection data"""
    return MockFireAPI.get_fire_detection(lat, lon, radius_km)


@router.get("/mock/fire/risk")
async def get_fire_risk(
    lat: float = Query(..., description="Latitude", ge=-90, le=90),
    lon: float = Query(..., description="Longitude", ge=-180, le=180)
):
    """Get fire risk forecast for a location"""
    return MockFireAPI.get_fire_risk_forecast(lat, lon)


# ========== COMBINED WEATHER REPORT ==========

@router.get("/mock/weather/complete")
async def get_complete_weather_report(
    lat: float = Query(..., description="Latitude", ge=-90, le=90),
    lon: float = Query(..., description="Longitude", ge=-180, le=180),
    station_id: str = Query("R001", description="Radar station ID")
):
    """Get a complete weather report combining multiple sources"""
    return {
        "location": {
            "latitude": lat,
            "longitude": lon
        },
        "satellite": {
            "precipitation": MockSatelliteAPI.get_precipitation_data(lat, lon),
            "wind": MockSatelliteAPI.get_wind_data(lat, lon),
            "temperature": MockSatelliteAPI.get_temperature_data(lat, lon)
        },
        "radar": {
            "precipitation": MockRadarAPI.get_radar_precipitation(station_id, lat, lon),
            "storms": MockRadarAPI.get_radar_storm_detection(station_id)
        },
        "hazards": {
            "flood_risk": MockFloodAPI.get_flood_risk(lat, lon),
            "fire_detection": MockFireAPI.get_fire_detection(lat, lon, 100),
            "fire_risk": MockFireAPI.get_fire_risk_forecast(lat, lon)
        }
    }
