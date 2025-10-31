"""
Integration tests for assignment API routes
"""

from datetime import date, time, timedelta

import pytest
from fastapi import status
from fastapi.testclient import TestClient


class TestAssignmentRoutes:
    """Test suite for assignment API endpoints"""

    def setup_employee_and_ticket(self, client: TestClient):
        """Helper method to create employee and ticket"""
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
            "priority": 2,
        }
        ticket_response = client.post("/api/v1/tickets/", json=ticket_data)
        ticket = ticket_response.json()

        return employee, ticket

    def test_create_assignment_success(self, client: TestClient):
        """Test successful assignment creation"""
        employee, ticket = self.setup_employee_and_ticket(client)

        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Primary technician for this task",
        }

        response = client.post("/api/v1/assignments/", json=assignment_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["ticket_id"] == ticket["id"]
        assert data["employee_id"] == employee["id"]
        assert data["notes"] == assignment_data["notes"]
        assert data["status"] == "active"
        assert "id" in data
        assert "assigned_at" in data
        assert "employee" in data
        assert "ticket" in data
        assert data["employee"]["id"] == employee["id"]
        assert data["ticket"]["id"] == ticket["id"]

        # Verify ticket status changed to assigned
        ticket_response = client.get(f"/api/v1/tickets/{ticket['id']}")
        assert ticket_response.json()["status"] == "assigned"

    def test_create_assignment_without_notes(self, client: TestClient):
        """Test creating assignment without notes"""
        employee, ticket = self.setup_employee_and_ticket(client)

        assignment_data = {"ticket_id": ticket["id"], "employee_id": employee["id"]}

        response = client.post("/api/v1/assignments/", json=assignment_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["notes"] is None

    def test_create_assignment_employee_not_found(self, client: TestClient):
        """Test creating assignment with non-existent employee"""
        _, ticket = self.setup_employee_and_ticket(client)

        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": 999,
            "notes": "Test",
        }

        response = client.post("/api/v1/assignments/", json=assignment_data)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "employee" in response.json()["detail"].lower()

    def test_create_assignment_ticket_not_found(self, client: TestClient):
        """Test creating assignment with non-existent ticket"""
        employee, _ = self.setup_employee_and_ticket(client)

        assignment_data = {
            "ticket_id": 999,
            "employee_id": employee["id"],
            "notes": "Test",
        }

        response = client.post("/api/v1/assignments/", json=assignment_data)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "ticket" in response.json()["detail"].lower()

    def test_create_assignment_ticket_not_available(self, client: TestClient):
        """Test creating assignment when ticket is not available"""
        employee, ticket = self.setup_employee_and_ticket(client)

        # Change ticket status to completed
        client.put(f"/api/v1/tickets/{ticket['id']}", json={"status": "completed"})

        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Test",
        }

        response = client.post("/api/v1/assignments/", json=assignment_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "not available" in response.json()["detail"].lower()

    def test_create_assignment_ticket_already_assigned(self, client: TestClient):
        """Test creating assignment when ticket is already assigned"""
        employee, ticket = self.setup_employee_and_ticket(client)

        # Create first assignment
        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "First assignment",
        }
        client.post("/api/v1/assignments/", json=assignment_data)

        # Try to create second assignment for same ticket
        assignment_data2 = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Second assignment",
        }
        response = client.post("/api/v1/assignments/", json=assignment_data2)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_get_all_assignments_empty(self, client: TestClient):
        """Test getting all assignments when database is empty"""
        response = client.get("/api/v1/assignments/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total"] == 0
        assert data["assignments"] == []

    def test_get_all_assignments_with_data(self, client: TestClient):
        """Test getting all assignments with existing data"""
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

        # Create multiple tickets and assignments
        for i in range(3):
            ticket_data = {
                "title": f"Ticket {i+1}",
                "scheduled_date": str(future_date + timedelta(days=i)),
                "scheduled_time": "10:00:00",
                "duration_minutes": 60,
            }
            ticket_response = client.post("/api/v1/tickets/", json=ticket_data)
            ticket = ticket_response.json()

            assignment_data = {
                "ticket_id": ticket["id"],
                "employee_id": employee["id"],
                "notes": f"Assignment {i+1}",
            }
            client.post("/api/v1/assignments/", json=assignment_data)

        # Get all assignments
        response = client.get("/api/v1/assignments/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total"] == 3
        assert len(data["assignments"]) == 3

    def test_get_assignment_by_id_success(self, client: TestClient):
        """Test getting assignment by ID"""
        employee, ticket = self.setup_employee_and_ticket(client)

        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Test assignment",
        }
        create_response = client.post("/api/v1/assignments/", json=assignment_data)
        created_assignment = create_response.json()

        # Get assignment by ID
        response = client.get(f"/api/v1/assignments/{created_assignment['id']}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == created_assignment["id"]
        assert data["ticket_id"] == ticket["id"]
        assert data["employee_id"] == employee["id"]

    def test_get_assignment_by_id_not_found(self, client: TestClient):
        """Test getting non-existent assignment"""
        response = client.get("/api/v1/assignments/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "not found" in response.json()["detail"].lower()

    def test_cancel_assignment_success(self, client: TestClient):
        """Test cancelling an active assignment"""
        employee, ticket = self.setup_employee_and_ticket(client)

        # Create assignment
        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Test assignment",
        }
        create_response = client.post("/api/v1/assignments/", json=assignment_data)
        assignment = create_response.json()

        # Cancel assignment
        response = client.patch(f"/api/v1/assignments/{assignment['id']}/cancel")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "cancelled"

        # Verify ticket status changed back to available
        ticket_response = client.get(f"/api/v1/tickets/{ticket['id']}")
        assert ticket_response.json()["status"] == "available"

    def test_cancel_assignment_not_found(self, client: TestClient):
        """Test cancelling non-existent assignment"""
        response = client.patch("/api/v1/assignments/999/cancel")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_cancel_assignment_not_active(self, client: TestClient):
        """Test cancelling already cancelled assignment"""
        employee, ticket = self.setup_employee_and_ticket(client)

        # Create and cancel assignment
        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Test",
        }
        create_response = client.post("/api/v1/assignments/", json=assignment_data)
        assignment = create_response.json()

        # Cancel first time
        client.patch(f"/api/v1/assignments/{assignment['id']}/cancel")

        # Try to cancel again
        response = client.patch(f"/api/v1/assignments/{assignment['id']}/cancel")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "not active" in response.json()["detail"].lower()

    def test_reschedule_assignment_success(self, client: TestClient):
        """Test rescheduling an assignment to a new ticket"""
        future_date = date.today() + timedelta(days=1)
        employee, ticket1 = self.setup_employee_and_ticket(client)

        # Create assignment
        assignment_data = {
            "ticket_id": ticket1["id"],
            "employee_id": employee["id"],
            "notes": "Original assignment",
        }
        create_response = client.post("/api/v1/assignments/", json=assignment_data)
        assignment = create_response.json()

        # Create new ticket
        ticket2_data = {
            "title": "New Ticket",
            "scheduled_date": str(future_date + timedelta(days=5)),
            "scheduled_time": "14:00:00",
            "duration_minutes": 90,
            "priority": 3,
        }
        ticket2_response = client.post("/api/v1/tickets/", json=ticket2_data)
        ticket2 = ticket2_response.json()

        # Reschedule assignment
        reschedule_data = {
            "new_ticket_id": ticket2["id"],
            "notes": "Rescheduled due to conflict",
        }
        response = client.patch(
            f"/api/v1/assignments/{assignment['id']}/reschedule", json=reschedule_data
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["ticket_id"] == ticket2["id"]
        assert data["status"] == "rescheduled"
        assert data["notes"] == reschedule_data["notes"]

        # Verify old ticket is available
        ticket1_response = client.get(f"/api/v1/tickets/{ticket1['id']}")
        assert ticket1_response.json()["status"] == "available"

        # Verify new ticket is assigned
        ticket2_response = client.get(f"/api/v1/tickets/{ticket2['id']}")
        assert ticket2_response.json()["status"] == "assigned"

    def test_reschedule_assignment_not_found(self, client: TestClient):
        """Test rescheduling non-existent assignment"""
        reschedule_data = {"new_ticket_id": 1, "notes": "Test"}
        response = client.patch(
            "/api/v1/assignments/999/reschedule", json=reschedule_data
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_reschedule_assignment_not_active(self, client: TestClient):
        """Test rescheduling cancelled assignment"""
        future_date = date.today() + timedelta(days=1)
        employee, ticket1 = self.setup_employee_and_ticket(client)

        # Create and cancel assignment
        assignment_data = {
            "ticket_id": ticket1["id"],
            "employee_id": employee["id"],
            "notes": "Test",
        }
        create_response = client.post("/api/v1/assignments/", json=assignment_data)
        assignment = create_response.json()
        client.patch(f"/api/v1/assignments/{assignment['id']}/cancel")

        # Create new ticket
        ticket2_data = {
            "title": "New Ticket",
            "scheduled_date": str(future_date + timedelta(days=5)),
            "scheduled_time": "14:00:00",
            "duration_minutes": 90,
        }
        ticket2_response = client.post("/api/v1/tickets/", json=ticket2_data)
        ticket2 = ticket2_response.json()

        # Try to reschedule
        reschedule_data = {"new_ticket_id": ticket2["id"], "notes": "Test"}
        response = client.patch(
            f"/api/v1/assignments/{assignment['id']}/reschedule", json=reschedule_data
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "not active" in response.json()["detail"].lower()

    def test_reschedule_assignment_new_ticket_not_found(self, client: TestClient):
        """Test rescheduling to non-existent ticket"""
        employee, ticket = self.setup_employee_and_ticket(client)

        # Create assignment
        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Test",
        }
        create_response = client.post("/api/v1/assignments/", json=assignment_data)
        assignment = create_response.json()

        # Try to reschedule to non-existent ticket
        reschedule_data = {"new_ticket_id": 999, "notes": "Test"}
        response = client.patch(
            f"/api/v1/assignments/{assignment['id']}/reschedule", json=reschedule_data
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "ticket" in response.json()["detail"].lower()

    def test_reschedule_assignment_new_ticket_not_available(self, client: TestClient):
        """Test rescheduling to unavailable ticket"""
        future_date = date.today() + timedelta(days=1)
        employee, ticket1 = self.setup_employee_and_ticket(client)

        # Create assignment
        assignment_data = {
            "ticket_id": ticket1["id"],
            "employee_id": employee["id"],
            "notes": "Test",
        }
        create_response = client.post("/api/v1/assignments/", json=assignment_data)
        assignment = create_response.json()

        # Create new ticket and make it unavailable
        ticket2_data = {
            "title": "New Ticket",
            "scheduled_date": str(future_date + timedelta(days=5)),
            "scheduled_time": "14:00:00",
            "duration_minutes": 90,
        }
        ticket2_response = client.post("/api/v1/tickets/", json=ticket2_data)
        ticket2 = ticket2_response.json()
        client.put(f"/api/v1/tickets/{ticket2['id']}", json={"status": "completed"})

        # Try to reschedule
        reschedule_data = {"new_ticket_id": ticket2["id"], "notes": "Test"}
        response = client.patch(
            f"/api/v1/assignments/{assignment['id']}/reschedule", json=reschedule_data
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "not available" in response.json()["detail"].lower()

    def test_reschedule_assignment_to_same_ticket(self, client: TestClient):
        """Test rescheduling to the same ticket"""
        employee, ticket = self.setup_employee_and_ticket(client)

        # Create assignment
        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Test",
        }
        create_response = client.post("/api/v1/assignments/", json=assignment_data)
        assignment = create_response.json()

        # Try to reschedule to same ticket (which is now assigned)
        reschedule_data = {"new_ticket_id": ticket["id"], "notes": "Test"}
        response = client.patch(
            f"/api/v1/assignments/{assignment['id']}/reschedule", json=reschedule_data
        )

        # The ticket is now assigned (not available), so we get a different error
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert (
            "same ticket" in response.json()["detail"].lower()
            or "not available" in response.json()["detail"].lower()
        )
