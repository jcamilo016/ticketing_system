"""
Pytest configuration and shared fixtures
"""

from datetime import date, time, datetime
from typing import Generator

import pytest
from fastapi.testclient import TestClient

from main import app
from services.database import DatabaseService, db
from models.schemas import (
    EmployeeCreate,
    EmployeeStatus,
    TicketCreate,
    TicketStatus,
    AssignmentCreate,
    AssignmentStatus,
)


@pytest.fixture
def test_db() -> Generator[DatabaseService, None, None]:
    """
    Create a fresh database instance for each test.

    Yields:
        DatabaseService: A clean database instance
    """
    # Create a new database instance
    test_database = DatabaseService()
    yield test_database
    # Cleanup happens automatically when test finishes


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """
    Create a test client for the FastAPI application.

    Yields:
        TestClient: FastAPI test client
    """
    # Reset the global database before each test
    db._employees = {}
    db._tickets = {}
    db._assignments = {}
    db._employee_counter = 1
    db._ticket_counter = 1
    db._assignment_counter = 1

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_employee_data() -> dict:
    """
    Provide sample employee data for testing.

    Returns:
        dict: Sample employee data
    """
    return {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "department": "IT",
        "position": "Software Developer",
        "status": EmployeeStatus.ACTIVE,
    }


@pytest.fixture
def sample_ticket_data() -> dict:
    """
    Provide sample ticket data for testing.

    Returns:
        dict: Sample ticket data
    """
    return {
        "title": "Server Maintenance",
        "description": "Routine server maintenance and updates",
        "scheduled_date": date(2025, 12, 1),
        "scheduled_time": time(14, 0),
        "duration_minutes": 120,
        "location": "Data Center A",
        "priority": 3,
    }


@pytest.fixture
def sample_assignment_data() -> dict:
    """
    Provide sample assignment data for testing.

    Returns:
        dict: Sample assignment data
    """
    return {"ticket_id": 1, "employee_id": 1, "notes": "Primary technician"}


@pytest.fixture
def created_employee(test_db: DatabaseService, sample_employee_data: dict):
    """
    Create a test employee in the database.

    Args:
        test_db: Database service instance
        sample_employee_data: Sample employee data

    Returns:
        Employee: Created employee instance
    """
    employee_create = EmployeeCreate(**sample_employee_data)
    return test_db.create_employee(employee_create)


@pytest.fixture
def created_ticket(test_db: DatabaseService, sample_ticket_data: dict):
    """
    Create a test ticket in the database.

    Args:
        test_db: Database service instance
        sample_ticket_data: Sample ticket data

    Returns:
        Ticket: Created ticket instance
    """
    ticket_create = TicketCreate(**sample_ticket_data)
    return test_db.create_ticket(ticket_create)


@pytest.fixture
def created_assignment(test_db: DatabaseService, created_employee, created_ticket):
    """
    Create a test assignment in the database.

    Args:
        test_db: Database service instance
        created_employee: Created employee instance
        created_ticket: Created ticket instance

    Returns:
        Assignment: Created assignment instance
    """
    assignment_data = AssignmentCreate(
        ticket_id=created_ticket.id,
        employee_id=created_employee.id,
        notes="Test assignment",
    )
    return test_db.create_assignment(assignment_data)
