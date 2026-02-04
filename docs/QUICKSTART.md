# 🎯 Quick Reference

## 🚀 Start the Server

```bash
# Activate virtual environment
source venv/bin/activate

# Run server
uvicorn app.main:app --reload --port 8000
```

## 🤖 Chat with AI Agent

```bash
# Using curl
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the weather at latitude -0.23 and longitude -78.52?",
    "session_id": "user123"
  }'
```

```python
# Using Python
import requests

response = requests.post(
    "http://localhost:8000/api/chat",
    json={
        "message": "Are there any fires detected near Quito?",
        "session_id": "user123"
    }
)
print(response.json())
```

## 🧪 Run Tests

```bash
pytest tests/
```

## 📚 Documentation

- **[README.md](../README.md)** - Main documentation & setup
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Project structure & design
- **[MIGRATION-PLAN.md](MIGRATION-PLAN.md)** - 7-day development plan
- **[AZURE-DEPLOYMENT.md](AZURE-DEPLOYMENT.md)** - Azure deployment guide

## 🔑 Key Files

- **Agent Code**: `app/services/agent_service.py` ⭐
- **API Routes**: `app/api/routes.py`
- **Mock Data**: `app/services/mock_data_sources.py`
- **Config**: `app/core/config.py`

## 🌐 Interactive Docs

Once server is running:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
