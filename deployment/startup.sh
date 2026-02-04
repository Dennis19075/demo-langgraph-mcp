#!/bin/bash
# Startup script for Azure App Service

echo "Starting Weather Agent API..."

# Install dependencies if needed
pip install -r requirements.txt

# Run the application
uvicorn app.main:app --host 0.0.0.0 --port 8000
