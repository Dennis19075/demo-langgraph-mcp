# 🌦️ Weather Agent API - Multi-Source Data Platform

A FastAPI-based backend for integrating multiple weather data sources (satellites, radars) with an AI conversational agent powered by LangGraph and Azure OpenAI.

## 🎯 Project Overview

This project provides a scalable REST API that:

- Aggregates data from satellite and radar sources
- Detects weather hazards (floods, fires, storms)
- Offers conversational AI interface for natural language queries
- Deploys seamlessly to Azure App Service
- Designed for mobile app integration

## 📁 Project Structure

```
demo-langprah-mcp/
├── app/                          # Main application
│   ├── api/                      # API endpoints
│   │   └── routes.py            # Chat + mock data routes
│   ├── services/                 # Business logic
│   │   ├── agent_service.py     # LangGraph AI agent ⭐
│   │   └── mock_data_sources.py # Mock satellite/radar APIs
│   ├── core/                     # Configuration
│   │   └── config.py            # Settings management
│   └── main.py                  # FastAPI app
│
├── tests/                        # Test suite
│   ├── conftest.py
│   └── test_api.py
│
├── docs/                         # Documentation
│   ├── ARCHITECTURE.md          # Project architecture
│   ├── MIGRATION-PLAN.md        # Development roadmap
│   └── AZURE-DEPLOYMENT.md      # Deployment guide
│
├── deployment/                   # Deployment files
│   ├── azure-app-service.yaml
│   └── startup.sh
│
├── notebooks/                    # Jupyter notebooks
│   └── agente-conversacional-demo.ipynb
│
├── requirements.txt              # Dependencies
└── README.md                     # This file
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
