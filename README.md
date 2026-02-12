# 🌦️ Weather Agent - FastAPI + Streamlit Platform

A complete weather data platform with FastAPI backend, Streamlit frontend, and AI conversational agent powered by LangGraph and Azure OpenAI.

## 🎯 Project Overview

This project provides a full-stack solution that:

- **Backend**: FastAPI REST API with AI agent integration
- **Frontend**: Streamlit web interface for user interaction  
- **Agent**: LangGraph-powered conversational AI for weather queries
- **Data Sources**: Mock satellite, radar, flood, and fire detection APIs
- **Deployment**: Azure App Service with multi-service support

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                Azure App Service                        │
│  ┌─────────────────────┐  ┌─────────────────────────────┐ │
│  │  Streamlit Frontend │  │    FastAPI Backend          │ │
│  │  Port 8501         │◄─┤    Port 8000                │ │
│  │  - Chat Interface   │  │    - AI Agent (LangGraph)   │ │
│  │  - Session Mgmt     │  │    - Mock Data Sources      │ │
│  │  - User Experience  │  │    - REST API Endpoints     │ │
│  └─────────────────────┘  └─────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

## App Preview

![Weather Agent Chat Interface](assets/wheather-agent.chat.png)

*Streamlit frontend showing natural language conversation with the weather agent*

##  Quick Start

### Local Development

```bash
# Clone the repository
git clone <your-repo-url>
cd demo-langgraph-mcp

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export AZURE_OPENAI_API_KEY="your-key"
export AZURE_OPENAI_ENDPOINT="your-endpoint"
export AZURE_OPENAI_DEPLOYMENT_NAME="your-deployment"

# Option 1: Use the test script (recommended)
./test-local.sh

# Option 2: Use the launcher
python launcher.py

# Option 3: Start services manually
# Terminal 1 - Backend
uvicorn app.main:app --reload --port 8000

# Terminal 2 - Frontend  
streamlit run frontend/app.py --server.port 8501
```

### Access Points

- **🎨 Frontend**: http://localhost:8501 (Main interface)
- **🔗 Backend API**: http://localhost:8000/docs (API documentation)
- **❤️ Health Check**: http://localhost:8000/health (Service status)

## 📁 Project Structure

```
demo-langgraph-mcp/
├── app/                          # FastAPI Backend
│   ├── api/routes.py            # Chat + mock data endpoints
│   ├── services/
│   │   ├── agent_service.py     # LangGraph AI agent ⭐
│   │   └── mock_data_sources.py # Mock satellite/radar APIs
│   ├── core/config.py           # Configuration management
│   └── main.py                  # FastAPI application
│
├── frontend/                     # Streamlit Frontend ✨
│   ├── app.py                   # Main Streamlit interface
│   ├── .streamlit/config.toml   # Streamlit configuration
│   └── __init__.py
│
├── deployment/                   # Azure Deployment
│   ├── azure-app-service.yaml   # Azure configuration
│   └── startup.sh               # Multi-service startup script
│
├── docs/                         # Documentation
│   ├── FRONTEND-DEPLOYMENT.md   # Frontend deployment guide
│   ├── AZURE-DEPLOYMENT.md      # Backend deployment guide  
│   ├── ARCHITECTURE.md          # System architecture
│   └── MIGRATION-PLAN.md        # Development roadmap
│
├── tests/                        # Test suite
│   ├── test_api.py              # API tests
│   └── conftest.py              # Test configuration
│
├── launcher.py                   # Multi-service orchestrator
├── test-local.sh                # Quick local testing script
├── requirements.txt             # Combined dependencies
└── README.md                    # This file
```

## 💬 Frontend Features

The Streamlit interface provides:

- **🗨️ Chat Interface**: Natural language conversation with the agent
- **📝 Session Management**: Persistent conversation sessions
- **💡 Example Prompts**: Pre-configured questions to get started
- **📊 Service Status**: Real-time backend connection monitoring
- **📱 Responsive Design**: Works on desktop and mobile

### Example Queries to Try

```
🌍 "What's the weather at coordinates -0.23, -78.52?"
🔥 "Are there any fires detected nearby?"  
🌧️ "Show me precipitation data for Quito"
📡 "What satellite data is available?"
🌪️ "Any storm warnings for Ecuador?"
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- pip
- Virtual environment (recommended)

### 1. Setup Environment

```bash
# Clone or navigate to project
cd demo-langprah-mcp

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment (Optional for Day 1)

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings (optional for mock APIs)
# nano .env
```

### 3. Run the Server

```bash
# Start FastAPI development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access the API

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📡 Available API Endpoints

### Satellite Data

- `GET /api/mock/satellite/precipitation` - Precipitation measurements
- `GET /api/mock/satellite/wind` - Wind speed & direction
- `GET /api/mock/satellite/temperature` - Temperature readings

### Radar Data

- `GET /api/mock/radar/precipitation` - Radar precipitation
- `GET /api/mock/radar/storms` - Storm detection & tracking

### Hazard Detection

- `GET /api/mock/flood/risk` - Flood risk assessment
- `GET /api/mock/flood/historical` - Historical flood events
- `GET /api/mock/fire/detection` - Active fire detection
- `GET /api/mock/fire/risk` - Fire risk forecast

### Combined Reports

- `GET /api/mock/weather/complete` - Comprehensive weather report

## 🧪 Test the API

### Using curl

```bash
# Complete weather report for Quito, Ecuador
curl "http://localhost:8000/api/mock/weather/complete?lat=-0.2298&lon=-78.5249&station_id=QUITO-R01"

# Fire detection
curl "http://localhost:8000/api/mock/fire/detection?lat=-0.2298&lon=-78.5249&radius_km=100"

# Flood risk
curl "http://localhost:8000/api/mock/flood/risk?lat=-0.2298&lon=-78.5249"
```

### Using Python

```python
import requests

# Get complete weather data
response = requests.get(
    "http://localhost:8000/api/mock/weather/complete",
    params={
        "lat": -0.2298,
        "lon": -78.5249,
        "station_id": "QUITO-R01"
    }
)

data = response.json()
print(data)
```

## 📅 Development Roadmap

- ✅ **Day 1**: FastAPI setup + Mock data sources
- 🔄 **Day 2**: LangGraph conversational agent
- 📝 **Day 3**: Azure OpenAI integration
- 🧪 **Day 4**: Testing & documentation
- ⚙️ **Day 5**: Azure deployment preparation
- 🚀 **Day 6**: Deploy to Azure App Service
- 🔒 **Day 7**: API Gateway setup (optional)

See [docs/MIGRATION-PLAN.md](docs/MIGRATION-PLAN.md) for detailed roadmap.

## 🏗️ Architecture

```
┌─────────────────┐
│   Mobile App    │
└────────┬────────┘
         │
         ▼
┌──────────────────────────────┐
│  Azure API Management        │  (Day 7)
│  - Rate Limiting             │
│  - Authentication            │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────────────────┐
│  Azure App Service           │  (Day 6)
│  ┌────────────────────────┐  │
│  │   FastAPI Backend      │  │
│  │   - Mock Data Sources  │  │
│  │   - LangGraph Agent    │  │  (Day 2)
│  │   - Azure OpenAI       │  │  (Day 3)
│  └────────────────────────┘  │
└──────────────────────────────┘
```

## 🔧 Configuration

The application uses `app/core/config.py` for centralized configuration management. Settings can be overridden via environment variables in `.env` file.

Key settings:

- `AZURE_OPENAI_API_KEY` - Azure OpenAI API key (Day 3+)
- `AZURE_OPENAI_ENDPOINT` - Azure OpenAI endpoint URL
- `ENVIRONMENT` - development/staging/production
- `ALLOWED_ORIGINS` - CORS allowed origins

## 🚀 Deployment

### Azure App Service (Recommended)

```bash
# See detailed guide
cat docs/AZURE-DEPLOYMENT.md

# Quick deploy
az webapp up --name weather-agent-api --runtime PYTHON:3.11
```

### Docker (Alternative)

```bash
# Build image
docker build -t weather-agent-api .

# Run container
docker run -p 8000:8000 weather-agent-api
```

See [docs/AZURE-DEPLOYMENT.md](docs/AZURE-DEPLOYMENT.md) for complete deployment instructions.

## 📚 Documentation

- **[Architecture Guide](docs/ARCHITECTURE.md)** - Project structure and design
- **[Migration Plan](docs/MIGRATION-PLAN.md)** - 7-day development roadmap
- **[Azure Deployment](docs/AZURE-DEPLOYMENT.md)** - Complete deployment guide

## 🧪 Testing

```bash
# Run tests (coming in Day 4)
pytest tests/

# Run with coverage
pytest --cov=app tests/
```

## 🤝 Contributing

This project follows a day-by-day development approach. Check the [MIGRATION-PLAN.md](docs/MIGRATION-PLAN.md) to see current progress and next steps.

## 📄 License

This project is for educational and demonstration purposes.

## 🔗 Related Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Azure OpenAI Service](https://azure.microsoft.com/en-us/products/ai-services/openai-service)
- [Azure App Service](https://azure.microsoft.com/en-us/products/app-service/)

---

**Current Status**: ✅ Day 1 Complete - Mock APIs Running  
**Next Step**: Day 2 - Add LangGraph Agent  
**Last Updated**: February 4, 2026
