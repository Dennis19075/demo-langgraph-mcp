# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.0.2] - 2026-02-12

### Added
- **Streamlit Frontend**: Complete web interface for chat interaction with the agent
  - Chat interface with session management
  - Real-time backend connection status monitoring
  - Example prompts and responsive design
  - Configurable via `.streamlit/config.toml`
- **Multi-Service Architecture**: Support for running both FastAPI backend and Streamlit frontend
  - Smart launcher (`launcher.py`) for orchestrating multiple services
  - Flexible startup script with three modes: `frontend`, `backend`, or `both`
  - Environment-based service configuration
- **Enhanced Azure Deployment**: Updated deployment configuration for multi-service support
  - Updated `startup.sh` with LAUNCH_MODE environment variable support
  - Enhanced `azure-app-service.yaml` with frontend deployment options
  - New environment variables: `LAUNCH_MODE`, `BACKEND_PORT`, `FRONTEND_PORT`
- **Development Tools**: 
  - Quick local testing script (`test-local.sh`) for easy development setup
  - Enhanced documentation in `docs/FRONTEND-DEPLOYMENT.md`
  - Updated project README with frontend architecture overview

### Changed
- **Requirements**: Added Streamlit and requests dependencies
- **Project Structure**: Reorganized to support full-stack architecture
- **Documentation**: Updated README.md with complete frontend/backend architecture
- **Azure Configuration**: Enhanced deployment scripts for multi-service support

### Technical Details
- Frontend runs on port 8501 by default
- Backend continues on port 8000
- Services can communicate internally or be exposed independently
- Backward compatible with existing backend-only deployments

---

## [0.0.1] - 2026-02-10

### Added
- **FastAPI Backend**: Complete REST API for weather agent
  - `/api/chat` endpoint for conversational AI interaction
  - Health check endpoint at `/health` for Azure monitoring
  - CORS middleware configuration for cross-origin requests
- **LangGraph AI Agent**: Conversational weather assistant powered by Azure OpenAI
  - Session-based conversation memory using MemorySaver
  - Tool-calling capabilities for weather data queries
  - Support for both Azure OpenAI and standard OpenAI APIs
- **Mock Data Sources**: Comprehensive weather data simulation
  - MockSatelliteAPI for precipitation, wind, and temperature data
  - MockRadarAPI for real-time precipitation and storm detection
  - MockFloodAPI for flood risk assessment
  - MockFireAPI for fire detection and risk forecasting
- **Azure Integration**: Production-ready deployment configuration
  - Azure App Service deployment with `azure-app-service.yaml`
  - Environment-based configuration management
  - Startup script for Azure hosting
- **Testing Suite**: Comprehensive test coverage
  - API endpoint testing with pytest
  - Mock data validation
  - Configuration testing
- **Documentation**: Complete project documentation
  - Architecture overview in `ARCHITECTURE.md`
  - Azure deployment guide in `AZURE-DEPLOYMENT.md`
  - Migration plan and development roadmap

### Technical Specifications
- Python 3.11 runtime
- FastAPI 0.115.0 with async support
- LangGraph 0.2.45 for agent orchestration
- Azure OpenAI integration with retry logic
- Pydantic v2 for data validation
- Comprehensive error handling and logging

### API Features
- Natural language weather queries
- Multi-source data aggregation
- Session persistence across requests
- Comprehensive weather reporting
- RESTful API design with OpenAPI documentation