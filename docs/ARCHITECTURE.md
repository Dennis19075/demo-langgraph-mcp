# 📐 Project Architecture

## Directory Structure

```
demo-langprah-mcp/
│
├── 📱 app/                           # Main application package
│   ├── 🔌 api/                       # API layer
│   │   ├── __init__.py
│   │   └── routes.py                # REST API endpoints (10+ routes)
│   │
│   ├── ⚙️ core/                      # Core functionality
│   │   ├── __init__.py
│   │   └── config.py                # Centralized settings (Pydantic)
│   │
│   ├── 🛠️ services/                  # Business logic & external integrations
│   │   ├── __init__.py
│   │   └── mock_data_sources.py     # Mock satellite/radar/hazard APIs
│   │
│   ├── main.py                      # FastAPI app initialization
│   └── __init__.py
│
├── 🧪 tests/                         # Test suite
│   ├── __init__.py
│   ├── conftest.py                  # Pytest fixtures
│   └── test_api.py                  # API endpoint tests
│
├── 📚 docs/                          # Documentation
│   ├── DAY1-SUMMARY.md              # Day 1 completion summary
│   ├── MIGRATION-PLAN.md            # 7-day migration roadmap
│   ├── README-FASTAPI.md            # FastAPI setup guide
│   ├── AZURE-DEPLOYMENT.md          # Azure deployment guide
│   ├── DEPLOYMENT-GUIDE.md          # Comprehensive deployment
│   ├── AGENTE-README.md             # Original agent docs
│   └── ALCANCE-PROYECTO.md          # Project scope
│
├── 🚀 deployment/                    # Deployment configuration
│   ├── azure-app-service.yaml       # Azure App Service config
│   └── startup.sh                   # Azure startup script
│
├── 📓 notebooks/                     # Jupyter notebooks
│   └── agente-conversacional-demo.ipynb  # Original demo
│
├── .env.example                     # Environment template
├── .gitignore                       # Git ignore rules
├── pyproject.toml                   # Project config & pytest settings
├── requirements.txt                 # Python dependencies
└── README.md                        # Main documentation
```

## Component Architecture

### 1. API Layer (`app/api/`)

**Purpose**: HTTP request handling and routing

**Components**:

- `routes.py`: All REST API endpoints
  - Satellite endpoints (precipitation, wind, temperature)
  - Radar endpoints (precipitation, storms)
  - Hazard endpoints (floods, fires)
  - Combined weather reports

**Responsibilities**:

- Request validation (using FastAPI Query parameters)
- Response formatting
- HTTP status codes
- API documentation (auto-generated via FastAPI)

### 2. Core Layer (`app/core/`)

**Purpose**: Application configuration and shared utilities

**Components**:

- `config.py`: Centralized settings management using Pydantic
  - Environment variables
  - Azure OpenAI credentials (Day 3+)
  - CORS settings
  - Application metadata

**Benefits**:

- Type-safe configuration
- Automatic validation
- Easy to override via .env
- Single source of truth

### 3. Services Layer (`app/services/`)

**Purpose**: Business logic and external integrations

**Components**:

- `mock_data_sources.py`: Mock data providers
  - `MockSatelliteAPI`: Precipitation, wind, temperature
  - `MockRadarAPI`: Precipitation, storms
  - `MockFloodAPI`: Risk assessment, historical data
  - `MockFireAPI`: Detection, risk forecasting

**Design Pattern**: Service classes with static methods
**Future**: Will connect to real APIs (Day 5-6)

### 4. Main Application (`app/main.py`)

**Purpose**: FastAPI application initialization

**Features**:

- CORS middleware configuration
- Router registration
- Health check endpoints
- Startup/shutdown events (future)

### 5. Tests (`tests/`)

**Purpose**: Automated testing

**Components**:

- `conftest.py`: Shared fixtures and test configuration
- `test_api.py`: API endpoint tests

**Coverage**:

- Health checks
- Mock API endpoints
- Input validation
- Error handling

## Data Flow

```
┌─────────────┐
│   Client    │
│ (Mobile App)│
└──────┬──────┘
       │
       │ HTTP Request
       ▼
┌──────────────────────┐
│   FastAPI Router     │ (app/api/routes.py)
│   - Validate input   │
│   - Parse params     │
└──────┬───────────────┘
       │
       │ Call service
       ▼
┌──────────────────────┐
│  Service Layer       │ (app/services/)
│  - Business logic    │
│  - Data aggregation  │
└──────┬───────────────┘
       │
       │ Generate mock data
       ▼
┌──────────────────────┐
│  Mock Data Sources   │
│  - Satellite API     │
│  - Radar API         │
│  - Hazard APIs       │
└──────┬───────────────┘
       │
       │ JSON response
       ▼
┌──────────────────────┐
│   Client Response    │
└──────────────────────┘
```

## Configuration Management

```python
# app/core/config.py
Settings (Pydantic BaseSettings)
    ├── App Settings (name, version, environment)
    ├── Server Settings (host, port)
    ├── CORS Settings (allowed origins)
    ├── Azure OpenAI Settings (optional)
    └── Security Settings (API keys)

# Can be overridden via .env file
```

## Dependency Injection Flow

```
main.py
  ├── Import settings from core.config
  ├── Configure FastAPI app
  ├── Setup CORS middleware
  └── Include routers
      └── api/routes.py
          └── Import services
              └── services/mock_data_sources.py
```

## Future Architecture (Days 2-7)

### Day 2: LangGraph Agent

```
app/services/
  ├── mock_data_sources.py     (existing)
  └── agent_service.py          (new)
      └── LangGraph workflow
```

### Day 3: Azure OpenAI Integration

```
app/core/
  ├── config.py                 (existing)
  └── llm_client.py             (new)
      └── Azure OpenAI client
```

### Day 4: Extended Testing

```
tests/
  ├── test_api.py               (existing)
  ├── test_services.py          (new)
  └── test_agent.py             (new)
```

## Design Principles

1. **Separation of Concerns**: Each layer has a specific responsibility
2. **Dependency Inversion**: High-level modules don't depend on low-level modules
3. **Single Responsibility**: Each file/class has one clear purpose
4. **Open/Closed**: Easy to extend (add new services) without modifying existing code
5. **Configuration over Code**: Settings externalized to .env
6. **Test-Friendly**: Clear boundaries make testing easier

## Best Practices Implemented

- ✅ Modular structure
- ✅ Type hints throughout
- ✅ Centralized configuration
- ✅ Clear separation of API/business logic
- ✅ Comprehensive documentation
- ✅ Test infrastructure ready
- ✅ Deployment scripts organized
- ✅ Git-friendly (.gitignore configured)

## Running the Application

```bash
# Development
uvicorn app.main:app --reload

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Testing
pytest tests/

# Azure Deployment
bash deployment/startup.sh
```

---

**Last Updated**: February 4, 2026  
**Status**: ✅ Well-organized, production-ready structure
