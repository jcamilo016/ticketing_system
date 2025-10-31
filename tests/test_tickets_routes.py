"""
Integration tests for ticket API routes
"""

from datetime import date, time, timedelta

import pytest
from fastapi import status
from fastapi.testclient import TestClient


class TestTicketRoutes:
    """Test suite for ticket API endpoints"""

    def test_create_ticket_success(self, client: TestClient):
        """Test successful ticket creation"""
        future_date = date.today() + timedelta(days=1)
        ticket_data = {
            "title": "Server Maintenance",
            "description": "Routine server maintenance",
            "scheduled_date": str(future_date),
            "scheduled_time": "14:00:00",
            "duration_minutes": 120,
            "location": "Data Center A",
            "priority": 3,
        }

        response = client.post("/api/v1/tickets/", json=ticket_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == ticket_data["title"]
        assert data["description"] == ticket_data["description"]
        assert data["scheduled_date"] == str(future_date)
        assert data["scheduled_time"] == ticket_data["scheduled_time"]
        assert data["duration_minutes"] == ticket_data["duration_minutes"]
        assert data["location"] == ticket_data["location"]
        assert data["priority"] == ticket_data["priority"]
        assert data["status"] == "available"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_ticket_minimal_fields(self, client: TestClient):
        """Test creating ticket with only required fields"""
        future_date = date.today() + timedelta(days=1)
        ticket_data = {
            "title": "Minimal Ticket",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
        }

        response = client.post("/api/v1/tickets/", json=ticket_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == ticket_data["title"]
        assert data["priority"] == 1  # Default value
        assert data["description"] is None
        assert data["location"] is None

    def test_create_ticket_past_date(self, client: TestClient):
        """Test that creating ticket with past date returns validation error"""
        past_date = date.today() - timedelta(days=1)
        ticket_data = {
            "title": "Past Ticket",
            "scheduled_date": str(past_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
        }

        response = client.post("/api/v1/tickets/", json=ticket_data)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_ticket_invalid_duration(self, client: TestClient):
        """Test that invalid duration returns validation error"""
        future_date = date.today() + timedelta(days=1)

        # Zero duration
        ticket_data = {
            "title": "Invalid Duration",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 0,
        }
        response = client.post("/api/v1/tickets/", json=ticket_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        # Too long duration
        ticket_data["duration_minutes"] = 481
        response = client.post("/api/v1/tickets/", json=ticket_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_ticket_invalid_priority(self, client: TestClient):
        """Test that invalid priority returns validation error"""
        future_date = date.today() + timedelta(days=1)

        # Priority too low
        ticket_data = {
            "title": "Invalid Priority",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
            "priority": 0,
        }
        response = client.post("/api/v1/tickets/", json=ticket_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        # Priority too high
        ticket_data["priority"] = 6
        response = client.post("/api/v1/tickets/", json=ticket_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_get_all_tickets_empty(self, client: TestClient):
        """Test getting all tickets when database is empty"""
        response = client.get("/api/v1/tickets/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total"] == 0
        assert data["tickets"] == []

    def test_get_all_tickets_with_data(self, client: TestClient):
        """Test getting all tickets with existing data"""
        future_date = date.today() + timedelta(days=1)

        # Create multiple tickets
        for i in range(3):
            ticket_data = {
                "title": f"Ticket {i+1}",
                "scheduled_date": str(future_date + timedelta(days=i)),
                "scheduled_time": "10:00:00",
                "duration_minutes": 60,
                "priority": i + 1,
            }
            client.post("/api/v1/tickets/", json=ticket_data)

        # Get all tickets
        response = client.get("/api/v1/tickets/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total"] == 3
        assert len(data["tickets"]) == 3

    def test_get_all_tickets_with_status_filter(self, client: TestClient):
        """Test getting tickets filtered by status"""
        future_date = date.today() + timedelta(days=1)

        # Create tickets
        ticket1_data = {
            "title": "Available Ticket",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
        }
        ticket2_data = {
            "title": "Completed Ticket",
            "scheduled_date": str(future_date + timedelta(days=1)),
            "scheduled_time": "14:00:00",
            "duration_minutes": 90,
        }

        response1 = client.post("/api/v1/tickets/", json=ticket1_data)
        response2 = client.post("/api/v1/tickets/", json=ticket2_data)

        # Update second ticket to completed
        ticket2_id = response2.json()["id"]
        client.put(f"/api/v1/tickets/{ticket2_id}", json={"status": "completed"})

        # Filter by available status
        response = client.get("/api/v1/tickets/?status_filter=available")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total"] == 1
        assert data["tickets"][0]["status"] == "available"

        # Filter by completed status
        response = client.get("/api/v1/tickets/?status_filter=completed")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total"] == 1
        assert data["tickets"][0]["status"] == "completed"

    def test_get_ticket_by_id_success(self, client: TestClient):
        """Test getting ticket by ID"""
        future_date = date.today() + timedelta(days=1)
        ticket_data = {
            "title": "Test Ticket",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
        }

        create_response = client.post("/api/v1/tickets/", json=ticket_data)
        created_ticket = create_response.json()

        # Get ticket by ID
        response = client.get(f"/api/v1/tickets/{created_ticket['id']}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == created_ticket["id"]
        assert data["title"] == ticket_data["title"]

    def test_get_ticket_by_id_not_found(self, client: TestClient):
        """Test getting non-existent ticket"""
        response = client.get("/api/v1/tickets/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "not found" in response.json()["detail"].lower()

    def test_update_ticket_success(self, client: TestClient):
        """Test updating ticket information"""
        future_date = date.today() + timedelta(days=1)
        ticket_data = {
            "title": "Original Title",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
            "priority": 2,
        }

        create_response = client.post("/api/v1/tickets/", json=ticket_data)
        created_ticket = create_response.json()

        # Update ticket
        update_data = {"title": "Updated Title", "priority": 5, "duration_minutes": 90}
        response = client.put(
            f"/api/v1/tickets/{created_ticket['id']}", json=update_data
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["priority"] == update_data["priority"]
        assert data["duration_minutes"] == update_data["duration_minutes"]
        assert data["scheduled_date"] == str(future_date)  # Unchanged

    def test_update_ticket_status(self, client: TestClient):
        """Test updating ticket status"""
        future_date = date.today() + timedelta(days=1)
        ticket_data = {
            "title": "Test Ticket",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
        }

        create_response = client.post("/api/v1/tickets/", json=ticket_data)
        created_ticket = create_response.json()

        # Update status
        update_data = {"status": "completed"}
        response = client.put(
            f"/api/v1/tickets/{created_ticket['id']}", json=update_data
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "completed"

    def test_update_ticket_not_found(self, client: TestClient):
        """Test updating non-existent ticket"""
        update_data = {"title": "New Title"}
        response = client.put("/api/v1/tickets/999", json=update_data)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_ticket_past_date(self, client: TestClient):
        """Test that updating to past date returns validation error"""
        future_date = date.today() + timedelta(days=1)
        ticket_data = {
            "title": "Test Ticket",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
        }

        create_response = client.post("/api/v1/tickets/", json=ticket_data)
        created_ticket = create_response.json()

        # Try to update to past date
        past_date = date.today() - timedelta(days=1)
        update_data = {"scheduled_date": str(past_date)}
        response = client.put(
            f"/api/v1/tickets/{created_ticket['id']}", json=update_data
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_update_ticket_status_with_active_assignment(self, client: TestClient):
        """Test that ticket with active assignment cannot be changed to available"""
        future_date = date.today() + timedelta(days=1)

        # Create employee
        employee_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "department": "IT",
            "position": "Developer",
        }
        emp_response = client.post("/api/v1/employees/", json=employee_data)
        employee = emp_response.json()

        # Create ticket
        ticket_data = {
            "title": "Test Ticket",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
        }
        ticket_response = client.post("/api/v1/tickets/", json=ticket_data)
        ticket = ticket_response.json()

        # Create assignment
        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Test",
        }
        client.post("/api/v1/assignments/", json=assignment_data)

        # Try to change ticket status to available
        update_data = {"status": "available"}
        response = client.put(f"/api/v1/tickets/{ticket['id']}", json=update_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "active assignments" in response.json()["detail"].lower()

    def test_delete_ticket_success(self, client: TestClient):
        """Test deleting a ticket"""
        future_date = date.today() + timedelta(days=1)
        ticket_data = {
            "title": "Test Ticket",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
        }

        create_response = client.post("/api/v1/tickets/", json=ticket_data)
        created_ticket = create_response.json()

        # Delete ticket
        response = client.delete(f"/api/v1/tickets/{created_ticket['id']}")

        assert response.status_code == status.HTTP_200_OK
        assert "deleted successfully" in response.json()["message"].lower()

        # Verify ticket is deleted
        get_response = client.get(f"/api/v1/tickets/{created_ticket['id']}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_ticket_not_found(self, client: TestClient):
        """Test deleting non-existent ticket"""
        response = client.delete("/api/v1/tickets/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_ticket_with_active_assignment(self, client: TestClient):
        """Test that ticket with active assignment cannot be deleted"""
        future_date = date.today() + timedelta(days=1)

        # Create employee
        employee_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "department": "IT",
            "position": "Developer",
        }
        emp_response = client.post("/api/v1/employees/", json=employee_data)
        employee = emp_response.json()

        # Create ticket
        ticket_data = {
            "title": "Test Ticket",
            "scheduled_date": str(future_date),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
        }
        ticket_response = client.post("/api/v1/tickets/", json=ticket_data)
        ticket = ticket_response.json()

        # Create assignment
        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Test",
        }
        client.post("/api/v1/assignments/", json=assignment_data)

        # Try to delete ticket
        response = client.delete(f"/api/v1/tickets/{ticket['id']}")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "active assignments" in response.json()["detail"].lower()
