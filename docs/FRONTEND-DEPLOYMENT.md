# 🚀 Streamlit Frontend - Deployment Guide

Complete guide to deploy the Weather Agent with Streamlit frontend on Azure App Service.

## 📋 Overview

This project now supports three deployment modes:

1. **Frontend Only** - Streamlit web interface only
2. **Backend Only** - FastAPI API only (original configuration)
3. **Both Services** - Combined frontend + backend in one Azure App Service

## 🏗️ Architecture

```
Azure App Service
├── FastAPI Backend (Port 8000)      # API + Agent
├── Streamlit Frontend (Port 8501)   # Web Interface  
└── Smart Launcher                    # Manages both services
```

## 🔧 Local Development

### Start Both Services

```bash
# Install dependencies
pip install -r requirements.txt

# Option 1: Use the launcher (recommended)
python launcher.py

# Option 2: Start services manually
# Terminal 1 - Backend
uvicorn app.main:app --reload --port 8000

# Terminal 2 - Frontend  
streamlit run frontend/app.py --server.port 8501
```

### Environment Variables

```bash
# Optional - defaults work for local development
export LAUNCH_MODE="both"        # both, frontend, backend
export BACKEND_PORT="8000"
export FRONTEND_PORT="8501"
export API_BASE_URL="http://localhost:8000"
```

### Access Points

- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## ☁️ Azure Deployment

### Option 1: Frontend Only (Recommended for Demo)

**Pros:** Simple, cost-effective, user-friendly
**Use Case:** Demos, prototypes, user-facing applications

```bash
# Set Azure App Service environment variable
az webapp config appsettings set \
    --name your-app-name \
    --resource-group your-rg \
    --settings LAUNCH_MODE="frontend"
```

**Access:** Your users only see the Streamlit interface
**URL:** https://your-app.azurewebsites.net

### Option 2: Backend Only

**Use Case:** API-only deployment, mobile apps, other frontends

```bash
az webapp config appsettings set \
    --name your-app-name \
    --resource-group your-rg \
    --settings LAUNCH_MODE="backend"
```

**Access:** API documentation and endpoints
**URL:** https://your-app.azurewebsites.net/docs

### Option 3: Both Services (Development)

**Use Case:** All-in-one deployment, testing, development

```bash
az webapp config appsettings set \
    --name your-app-name \
    --resource-group your-rg \
    --settings LAUNCH_MODE="both"
```

**Note:** In this mode, Azure routes to the frontend (port 8501)
**Backend Access:** Internal communication between services

## 🛠️ Complete Azure Setup

### Step 1: Deploy with Frontend Mode

```bash
# Set your variables
RESOURCE_GROUP="weather-agent-rg"
APP_NAME="weather-agent-demo"
LOCATION="eastus"

# Create resource group (if not exists)
az group create --name $RESOURCE_GROUP --location $LOCATION

# Create App Service plan (if not exists)
az appservice plan create \
    --name ${APP_NAME}-plan \
    --resource-group $RESOURCE_GROUP \
    --sku B1 \
    --is-linux

# Create Web App
az webapp create \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --plan ${APP_NAME}-plan \
    --runtime "PYTHON|3.11"

# Configure for frontend mode
az webapp config appsettings set \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --settings \
        LAUNCH_MODE="frontend" \
        ENVIRONMENT="production" \
        WEBSITES_PORT="8000" \
        SCM_DO_BUILD_DURING_DEPLOYMENT="true" \
        AZURE_OPENAI_API_KEY="your-key" \
        AZURE_OPENAI_ENDPOINT="your-endpoint" \
        AZURE_OPENAI_DEPLOYMENT_NAME="your-deployment" \
        AZURE_OPENAI_API_VERSION="2024-02-01"

# Deploy code
az webapp deployment source config-zip \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --src deployment.zip
```

### Step 2: Test Deployment

```bash
# Check deployment status
az webapp show \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --query "{name:name, state:state, hostNames:defaultHostName}"

# View logs
az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP

# Test the app
curl https://${APP_NAME}.azurewebsites.net
```

## 🔄 Switching Between Modes

You can switch between modes without redeployment:

```bash
# Switch to frontend only
az webapp config appsettings set \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --settings LAUNCH_MODE="frontend"

# Switch to backend only  
az webapp config appsettings set \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --settings LAUNCH_MODE="backend"

# Switch to both services
az webapp config appsettings set \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --settings LAUNCH_MODE="both"

# Restart the app
az webapp restart --name $APP_NAME --resource-group $RESOURCE_GROUP
```

## 📱 Frontend Features

The Streamlit interface includes:

- **Chat Interface**: Natural language conversation with the agent
- **Session Management**: Persistent conversation sessions  
- **Example Prompts**: Pre-configured questions to try
- **Service Status**: Backend connection status
- **Responsive Design**: Works on desktop and mobile

### Example Prompts to Try

- "What's the weather at coordinates -0.23, -78.52?"
- "Are there any fires detected nearby?"
- "Show me precipitation data for Quito"
- "What satellite data is available?"

## 🔍 Monitoring & Troubleshooting

### Check Service Status

```bash
# Frontend health (when in frontend/both mode)
curl https://your-app.azurewebsites.net

# Backend health (when in backend mode)  
curl https://your-app.azurewebsites.net/health

# View application logs
az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP
```

### Common Issues

1. **Frontend can't reach backend**: Check `LAUNCH_MODE` and restart
2. **Slow startup**: Azure App Service needs 2-3 minutes for cold start
3. **Port conflicts**: Verify `WEBSITES_PORT` matches service configuration
4. **Missing dependencies**: Check build logs for pip install errors

### Resource Monitoring

```bash
# CPU and Memory usage
az monitor metrics list \
    --resource "/subscriptions/YOUR-SUBSCRIPTION/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.Web/sites/$APP_NAME" \
    --metric "CpuPercentage,MemoryPercentage"
```

## 💰 Cost Optimization

- **B1 App Service Plan**: ~$13/month (for demos)
- **Single Resource**: Both services in one App Service
- **Scale Down**: Use F1 (free tier) for development

## 📦 Project Structure

```
demo-langgraph-mcp/
├── app/                     # FastAPI Backend
│   ├── main.py
│   ├── api/routes.py
│   └── services/
├── frontend/                # Streamlit Frontend
│   ├── app.py              # Main Streamlit app
│   ├── __init__.py
│   └── .streamlit/config.toml
├── deployment/              # Azure Configuration
│   ├── azure-app-service.yaml
│   └── startup.sh          # Multi-service startup
├── launcher.py              # Service orchestrator
├── requirements.txt         # Combined dependencies
└── docs/
    └── FRONTEND-DEPLOYMENT.md  # This file
```

## 🎯 Next Steps

1. Deploy with frontend mode for user demo
2. Test the chat interface with example prompts
3. Monitor performance and logs
4. Consider separating services if scaling is needed
5. Add custom domain and SSL if going to production

## 🤝 Support

- **Azure Issues**: Check Application Insights and App Service logs
- **Streamlit Issues**: Check browser console and service logs  
- **Agent Issues**: Test backend API directly at `/docs`