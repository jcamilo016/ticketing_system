"""
Integration tests for employee API routes
"""

import pytest
from fastapi import status
from fastapi.testclient import TestClient


class TestEmployeeRoutes:
    """Test suite for employee API endpoints"""

    def test_create_employee_success(self, client: TestClient):
        """Test successful employee creation"""
        employee_data = {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "department": "IT",
            "position": "Software Developer",
        }

        response = client.post("/api/v1/employees/", json=employee_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == employee_data["name"]
        assert data["email"] == employee_data["email"]
        assert data["department"] == employee_data["department"]
        assert data["position"] == employee_data["position"]
        assert data["status"] == "active"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_employee_duplicate_email(self, client: TestClient):
        """Test that duplicate email returns error"""
        employee_data = {
            "name": "John Doe",
            "email": "duplicate@example.com",
            "department": "IT",
            "position": "Developer",
        }

        # Create first employee
        response1 = client.post("/api/v1/employees/", json=employee_data)
        assert response1.status_code == status.HTTP_201_CREATED

        # Try to create second employee with same email
        employee_data2 = {
            "name": "Jane Smith",
            "email": "duplicate@example.com",
            "department": "HR",
            "position": "Manager",
        }
        response2 = client.post("/api/v1/employees/", json=employee_data2)

        assert response2.status_code == status.HTTP_400_BAD_REQUEST
        assert "email already exists" in response2.json()["detail"].lower()

    def test_create_employee_invalid_email(self, client: TestClient):
        """Test that invalid email returns validation error"""
        employee_data = {
            "name": "John Doe",
            "email": "invalid-email",
            "department": "IT",
            "position": "Developer",
        }

        response = client.post("/api/v1/employees/", json=employee_data)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_employee_missing_required_fields(self, client: TestClient):
        """Test that missing required fields returns validation error"""
        employee_data = {
            "name": "John Doe",
            "email": "john@example.com",
            # Missing department and position
        }

        response = client.post("/api/v1/employees/", json=employee_data)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_get_all_employees_empty(self, client: TestClient):
        """Test getting all employees when database is empty"""
        response = client.get("/api/v1/employees/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total"] == 0
        assert data["employees"] == []

    def test_get_all_employees_with_data(self, client: TestClient):
        """Test getting all employees with existing data"""
        # Create multiple employees
        employees_data = [
            {
                "name": "Employee 1",
                "email": "emp1@example.com",
                "department": "IT",
                "position": "Developer",
            },
            {
                "name": "Employee 2",
                "email": "emp2@example.com",
                "department": "HR",
                "position": "Manager",
            },
            {
                "name": "Employee 3",
                "email": "emp3@example.com",
                "department": "Finance",
                "position": "Analyst",
            },
        ]

        for emp_data in employees_data:
            client.post("/api/v1/employees/", json=emp_data)

        # Get all employees
        response = client.get("/api/v1/employees/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total"] == 3
        assert len(data["employees"]) == 3

    def test_get_employee_by_id_success(self, client: TestClient):
        """Test getting employee by ID"""
        # Create employee
        employee_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "department": "IT",
            "position": "Developer",
        }
        create_response = client.post("/api/v1/employees/", json=employee_data)
        created_employee = create_response.json()

        # Get employee by ID
        response = client.get(f"/api/v1/employees/{created_employee['id']}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == created_employee["id"]
        assert data["name"] == employee_data["name"]
        assert data["email"] == employee_data["email"]

    def test_get_employee_by_id_not_found(self, client: TestClient):
        """Test getting non-existent employee"""
        response = client.get("/api/v1/employees/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "not found" in response.json()["detail"].lower()

    def test_update_employee_success(self, client: TestClient):
        """Test updating employee information"""
        # Create employee
        employee_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "department": "IT",
            "position": "Junior Developer",
        }
        create_response = client.post("/api/v1/employees/", json=employee_data)
        created_employee = create_response.json()

        # Update employee
        update_data = {"name": "John Doe Senior", "position": "Senior Developer"}
        response = client.put(
            f"/api/v1/employees/{created_employee['id']}", json=update_data
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["position"] == update_data["position"]
        assert data["email"] == employee_data["email"]  # Unchanged
        assert data["department"] == employee_data["department"]  # Unchanged

    def test_update_employee_status(self, client: TestClient):
        """Test updating employee status"""
        # Create employee
        employee_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "department": "IT",
            "position": "Developer",
        }
        create_response = client.post("/api/v1/employees/", json=employee_data)
        created_employee = create_response.json()

        # Update status
        update_data = {"status": "inactive"}
        response = client.put(
            f"/api/v1/employees/{created_employee['id']}", json=update_data
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "inactive"

    def test_update_employee_not_found(self, client: TestClient):
        """Test updating non-existent employee"""
        update_data = {"name": "New Name"}
        response = client.put("/api/v1/employees/999", json=update_data)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_employee_duplicate_email(self, client: TestClient):
        """Test that updating to duplicate email returns error"""
        # Create two employees
        emp1_data = {
            "name": "Employee 1",
            "email": "emp1@example.com",
            "department": "IT",
            "position": "Dev",
        }
        emp2_data = {
            "name": "Employee 2",
            "email": "emp2@example.com",
            "department": "IT",
            "position": "Dev",
        }

        emp1_response = client.post("/api/v1/employees/", json=emp1_data)
        emp2_response = client.post("/api/v1/employees/", json=emp2_data)

        emp1_id = emp1_response.json()["id"]

        # Try to update emp2's email to emp1's email
        update_data = {"email": "emp1@example.com"}
        response = client.put(
            f"/api/v1/employees/{emp2_response.json()['id']}", json=update_data
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "email already exists" in response.json()["detail"].lower()

    def test_delete_employee_success(self, client: TestClient):
        """Test deleting an employee"""
        # Create employee
        employee_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "department": "IT",
            "position": "Developer",
        }
        create_response = client.post("/api/v1/employees/", json=employee_data)
        created_employee = create_response.json()

        # Delete employee
        response = client.delete(f"/api/v1/employees/{created_employee['id']}")

        assert response.status_code == status.HTTP_200_OK
        assert "deleted successfully" in response.json()["message"].lower()

        # Verify employee is deleted
        get_response = client.get(f"/api/v1/employees/{created_employee['id']}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_employee_not_found(self, client: TestClient):
        """Test deleting non-existent employee"""
        response = client.delete("/api/v1/employees/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_employee_with_active_assignment(self, client: TestClient):
        """Test that employee with active assignment cannot be deleted"""
        from datetime import date, time, timedelta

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
            "scheduled_date": str(date.today() + timedelta(days=1)),
            "scheduled_time": "10:00:00",
            "duration_minutes": 60,
            "priority": 1,
        }
        ticket_response = client.post("/api/v1/tickets/", json=ticket_data)
        ticket = ticket_response.json()

        # Create assignment
        assignment_data = {
            "ticket_id": ticket["id"],
            "employee_id": employee["id"],
            "notes": "Test assignment",
        }
        client.post("/api/v1/assignments/", json=assignment_data)

        # Try to delete employee
        response = client.delete(f"/api/v1/employees/{employee['id']}")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "active assignments" in response.json()["detail"].lower()
