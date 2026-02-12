#!/bin/bash
# Quick Local Testing Script
# Tests both frontend and backend locally

echo "🧪 Quick Local Test - Weather Agent"
echo "=================================="

# Check if in correct directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Please run from project root directory"
    exit 1
fi

# Install dependencies if needed
echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "🚀 Starting services..."

# Start backend in background
echo "Starting FastAPI backend..."
uvicorn app.main:app --port 8000 --reload &
BACKEND_PID=$!

# Wait a bit for backend to start
sleep 3

# Start frontend
echo "Starting Streamlit frontend..."
export API_BASE_URL="http://localhost:8000"
streamlit run frontend/app.py --server.port 8501 &
FRONTEND_PID=$!

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit 0
}

# Trap signals
trap cleanup INT TERM

echo ""
echo "🎉 Services started successfully!"
echo "=================================="
echo "🔗 Frontend:  http://localhost:8501"
echo "🔗 Backend:   http://localhost:8000/docs"
echo "🔗 Health:    http://localhost:8000/health"
echo ""
echo "💡 Press Ctrl+C to stop all services"

# Wait for services
wait