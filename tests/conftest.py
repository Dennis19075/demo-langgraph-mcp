# Test configuration and fixtures
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """FastAPI test client fixture"""
    return TestClient(app)


@pytest.fixture
def sample_coordinates():
    """Sample coordinates for testing (Quito, Ecuador)"""
    return {
        "lat": -0.2298,
        "lon": -78.5249
    }
