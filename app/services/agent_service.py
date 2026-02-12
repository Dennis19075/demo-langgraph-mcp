"""
LangGraph Agent Service
Conversational AI agent for weather data queries
"""

from typing import TypedDict, Annotated, Sequence, Optional
from datetime import datetime
import json
import operator

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from app.core.config import settings
from app.services.mock_data_sources import (
    MockSatelliteAPI,
    MockRadarAPI,
    MockFloodAPI,
    MockFireAPI
)


# ========== TOOL DEFINITIONS ==========

@tool
def get_satellite_precipitation(lat: float, lon: float, radius_km: int = 50) -> str:
    """Get precipitation data from satellite.
    Use this when user asks about rain, snow, or precipitation.
    
    Args:
        lat: Latitude (-90 to 90)
        lon: Longitude (-180 to 180)
        radius_km: Search radius in kilometers (default 50)
    """
    data = MockSatelliteAPI.get_precipitation_data(lat, lon, radius_km)
    return json.dumps(data, indent=2)


@tool
def get_satellite_wind(lat: float, lon: float) -> str:
    """Get wind data from satellite.
    Use this when user asks about wind speed, wind direction, or gusts.
    
    Args:
        lat: Latitude (-90 to 90)
        lon: Longitude (-180 to 180)
    """
    data = MockSatelliteAPI.get_wind_data(lat, lon)
    return json.dumps(data, indent=2)


@tool
def get_satellite_temperature(lat: float, lon: float) -> str:
    """Get temperature data from satellite.
    Use this when user asks about temperature, heat, or cold.
    
    Args:
        lat: Latitude (-90 to 90)
        lon: Longitude (-180 to 180)
    """
    data = MockSatelliteAPI.get_temperature_data(lat, lon)
    return json.dumps(data, indent=2)


@tool
def get_radar_precipitation(station_id: str, lat: float, lon: float) -> str:
    """Get precipitation data from weather radar.
    Use this when user asks about radar data or real-time precipitation.
    
    Args:
        station_id: Radar station ID (e.g., 'R001')
        lat: Latitude (-90 to 90)
        lon: Longitude (-180 to 180)
    """
    data = MockRadarAPI.get_radar_precipitation(station_id, lat, lon)
    return json.dumps(data, indent=2)


@tool
def get_radar_storms(station_id: str) -> str:
    """Get storm detection data from radar.
    Use this when user asks about storms, severe weather, or thunderstorms.
    
    Args:
        station_id: Radar station ID (e.g., 'R001')
    """
    data = MockRadarAPI.get_radar_storm_detection(station_id)
    return json.dumps(data, indent=2)


@tool
def get_flood_risk(lat: float, lon: float) -> str:
    """Get flood risk assessment for a location.
    Use this when user asks about floods, flooding, or water levels.
    
    Args:
        lat: Latitude (-90 to 90)
        lon: Longitude (-180 to 180)
    """
    data = MockFloodAPI.get_flood_risk(lat, lon)
    return json.dumps(data, indent=2)


@tool
def get_fire_detection(lat: float, lon: float, radius_km: int = 100) -> str:
    """Get active fire detection data.
    Use this when user asks about fires, wildfires, or fire detection.
    
    Args:
        lat: Latitude (-90 to 90)
        lon: Longitude (-180 to 180)
        radius_km: Search radius in kilometers (default 100)
    """
    data = MockFireAPI.get_fire_detection(lat, lon, radius_km)
    return json.dumps(data, indent=2)


@tool
def get_fire_risk(lat: float, lon: float) -> str:
    """Get fire risk forecast for a location.
    Use this when user asks about fire danger, fire risk, or fire conditions.
    
    Args:
        lat: Latitude (-90 to 90)
        lon: Longitude (-180 to 180)
    """
    data = MockFireAPI.get_fire_risk_forecast(lat, lon)
    return json.dumps(data, indent=2)


@tool
def get_complete_weather_report(lat: float, lon: float, station_id: str = "R001") -> str:
    """Get a comprehensive weather report combining all data sources.
    Use this when user asks for complete weather information or general weather conditions.
    
    Args:
        lat: Latitude (-90 to 90)
        lon: Longitude (-180 to 180)
        station_id: Radar station ID (default 'R001')
    """
    report = {
        "location": {"latitude": lat, "longitude": lon},
        "timestamp": datetime.now().isoformat(),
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
            "fire_detection": MockFireAPI.get_fire_detection(lat, lon),
            "fire_risk": MockFireAPI.get_fire_risk_forecast(lat, lon)
        }
    }
    return json.dumps(report, indent=2)


# List of all available tools
TOOLS = [
    get_satellite_precipitation,
    get_satellite_wind,
    get_satellite_temperature,
    get_radar_precipitation,
    get_radar_storms,
    get_flood_risk,
    get_fire_detection,
    get_fire_risk,
    get_complete_weather_report
]


# ========== AGENT STATE ==========

class AgentState(TypedDict):
    """Agent state with conversation memory"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    session_id: str


# ========== AGENT GRAPH ==========

class WeatherAgent:
    """LangGraph-based conversational weather agent"""
    
    def __init__(self):
        """Initialize the agent with LLM and tools"""
        self.llm = self._create_llm()
        self.llm_with_tools = self.llm.bind_tools(TOOLS)
        self.tool_node = ToolNode(TOOLS)
        self.memory = MemorySaver()
        self.app = self._build_graph()
    
    def _create_llm(self):
        """Create LLM instance (Azure OpenAI or OpenAI)"""
        if settings.AZURE_OPENAI_API_KEY and settings.AZURE_OPENAI_ENDPOINT:
            # Use Azure OpenAI - credentials from environment variables
            return AzureChatOpenAI(
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_key=settings.AZURE_OPENAI_API_KEY,
                azure_deployment=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
                api_version=settings.AZURE_OPENAI_API_VERSION,
                temperature=1,
                max_retries=3
            )
        else:
            # Fallback to standard OpenAI (requires OPENAI_API_KEY env var)
            return ChatOpenAI(
                model="gpt-4",
                temperature=0,
                max_retries=3
            )
    
    def _call_model(self, state: AgentState) -> AgentState:
        """Agent node that calls the LLM"""
        messages = state["messages"]
        response = self.llm_with_tools.invoke(messages)
        return {"messages": [response]}
    
    def _should_continue(self, state: AgentState) -> str:
        """Decide whether to continue with tools or end"""
        messages = state["messages"]
        last_message = messages[-1]
        
        # If LLM makes tool calls, execute them
        if last_message.tool_calls:
            return "tools"
        # Otherwise, we're done
        return "end"
    
    def _build_graph(self):
        """Build the LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._call_model)
        workflow.add_node("tools", self.tool_node)
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "tools": "tools",
                "end": END,
            },
        )
        
        # Tools always return to agent
        workflow.add_edge("tools", "agent")
        
        # Compile with memory
        return workflow.compile(checkpointer=self.memory)
    
    def chat(self, message: str, session_id: str = "default") -> str:
        """
        Chat with the agent
        
        Args:
            message: User message
            session_id: Session ID for conversation memory
            
        Returns:
            Agent's response
        """
        # Configuration for thread/session
        config = {"configurable": {"thread_id": session_id}}
        
        # Initial state
        initial_state = {
            "messages": [HumanMessage(content=message)],
            "session_id": session_id
        }
        
        # Invoke the agent
        result = self.app.invoke(initial_state, config)
        
        # Extract final response
        final_message = result["messages"][-1]
        return final_message.content


# Global agent instance
_agent: Optional[WeatherAgent] = None


def get_agent() -> WeatherAgent:
    """Get or create the global agent instance"""
    global _agent
    if _agent is None:
        _agent = WeatherAgent()
    return _agent


def chat(message: str, session_id: str = "default") -> str:
    """
    Convenience function to chat with the agent
    
    Args:
        message: User message
        session_id: Session ID for conversation memory
        
    Returns:
        Agent's response
    """
    agent = get_agent()
    return agent.chat(message, session_id)
