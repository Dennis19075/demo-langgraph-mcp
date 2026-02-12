#!/bin/bash
# Azure App Service Startup Script
# Supports both single FastAPI and multi-service modes

echo "🌦️ Weather Agent - Starting Azure App Service"
echo "Environment: $ENVIRONMENT"
echo "Launch Mode: $LAUNCH_MODE"

# Install Python dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Determine launch mode
LAUNCH_MODE=${LAUNCH_MODE:-"both"}
WEBSITES_PORT=${WEBSITES_PORT:-8000}

# For Azure App Service, we need to route to the correct port
if [ "$LAUNCH_MODE" = "frontend" ]; then
    echo "🎨 Starting Streamlit frontend only on port $WEBSITES_PORT"
    streamlit run frontend/app.py \
        --server.port $WEBSITES_PORT \
        --server.address 0.0.0.0 \
        --server.headless true \
        --browser.gatherUsageStats false
elif [ "$LAUNCH_MODE" = "backend" ]; then
    echo "🚀 Starting FastAPI backend only on port $WEBSITES_PORT"
    uvicorn app.main:app \
        --host 0.0.0.0 \
        --port $WEBSITES_PORT \
        --workers 1
else
    echo "🔄 Starting multi-service mode"
    # In Azure App Service, we'll use the custom launcher
    # that handles multiple services with port forwarding
    export BACKEND_PORT=8000
    export FRONTEND_PORT=$WEBSITES_PORT
    python launcher.py
fi
