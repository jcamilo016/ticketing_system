"""
Tests for main application module
"""

import pytest
from fastapi import status
from fastapi.testclient import TestClient


class TestMainApplication:
    """Test suite for main application"""

    def test_health_check_endpoint(self, client: TestClient):
        """Test health check endpoint returns correct response"""
        response = client.get("/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
        assert "message" in data
        assert "Ticketing System API" in data["message"]

    def test_app_has_correct_title(self, client: TestClient):
        """Test that API has correct title in OpenAPI schema"""
        response = client.get("/openapi.json")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["info"]["title"] == "Ticketing System API"
        assert data["info"]["version"] == "1.0.0"
        assert "description" in data["info"]

    def test_docs_endpoint_accessible(self, client: TestClient):
        """Test that Swagger docs endpoint is accessible"""
        response = client.get("/docs")

        assert response.status_code == status.HTTP_200_OK
        assert "text/html" in response.headers["content-type"]

    def test_redoc_endpoint_accessible(self, client: TestClient):
        """Test that ReDoc endpoint is accessible"""
        response = client.get("/redoc")

        assert response.status_code == status.HTTP_200_OK
        assert "text/html" in response.headers["content-type"]

    def test_cors_headers_present(self, client: TestClient):
        """Test that CORS headers are properly configured"""
        response = client.options(
            "/api/v1/employees/",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
            },
        )

        # Check for CORS headers
        assert "access-control-allow-origin" in response.headers

    def test_invalid_endpoint_returns_404(self, client: TestClient):
        """Test that accessing invalid endpoint returns 404"""
        response = client.get("/api/v1/invalid-endpoint")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_api_versioning_in_routes(self, client: TestClient):
        """Test that API routes include version prefix"""
        # Test that v1 routes are accessible
        response = client.get("/api/v1/employees/")
        assert response.status_code == status.HTTP_200_OK

        # Test that routes without version prefix don't work
        response = client.get("/api/employees/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_all_route_tags_present(self, client: TestClient):
        """Test that all expected route tags are present in OpenAPI schema"""
        response = client.get("/openapi.json")
        data = response.json()

        # Extract all tags from paths
        tags = set()
        for path_item in data["paths"].values():
            for operation in path_item.values():
                if isinstance(operation, dict) and "tags" in operation:
                    tags.update(operation["tags"])

        # Verify expected tags
        expected_tags = {"employees", "tickets", "assignments", "health"}
        assert expected_tags.issubset(tags)


class TestApplicationLifespan:
    """Test suite for application lifespan events"""

    def test_app_starts_successfully(self, client: TestClient):
        """Test that application starts without errors"""
        # If we can make a request, the app started successfully
        response = client.get("/")
        assert response.status_code == status.HTTP_200_OK

    def test_multiple_requests_work(self, client: TestClient):
        """Test that multiple requests work correctly"""
        # Make multiple requests to ensure app is stable
        for i in range(5):
            response = client.get("/")
            assert response.status_code == status.HTTP_200_OK
