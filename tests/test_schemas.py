"""
Unit tests for Pydantic schema models and validation
"""

from datetime import date, time, timedelta

import pytest
from pydantic import ValidationError

from models.schemas import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeStatus,
    TicketCreate,
    TicketUpdate,
    TicketStatus,
    AssignmentCreate,
    AssignmentReschedule,
    AssignmentStatus,
)


class TestEmployeeSchemas:
    """Test suite for employee schema models"""

    def test_employee_create_valid(self):
        """Test creating a valid employee"""
        employee = EmployeeCreate(
            name="John Doe",
            email="john.doe@example.com",
            department="IT",
            position="Developer",
        )

        assert employee.name == "John Doe"
        assert employee.email == "john.doe@example.com"
        assert employee.department == "IT"
        assert employee.position == "Developer"
        assert employee.status == EmployeeStatus.ACTIVE  # Default value

    def test_employee_create_with_custom_status(self):
        """Test creating employee with custom status"""
        employee = EmployeeCreate(
            name="Jane Smith",
            email="jane@example.com",
            department="HR",
            position="Manager",
            status=EmployeeStatus.ON_LEAVE,
        )

        assert employee.status == EmployeeStatus.ON_LEAVE

    def test_employee_create_invalid_email(self):
        """Test that invalid email raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            EmployeeCreate(
                name="John Doe",
                email="invalid-email",
                department="IT",
                position="Developer",
            )

        errors = exc_info.value.errors()
        assert any("email" in str(error["loc"]) for error in errors)

    def test_employee_create_empty_name(self):
        """Test that empty name raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            EmployeeCreate(
                name="", email="john@example.com", department="IT", position="Developer"
            )

        errors = exc_info.value.errors()
        assert any("name" in str(error["loc"]) for error in errors)

    def test_employee_create_name_too_long(self):
        """Test that name exceeding max length raises validation error"""
        with pytest.raises(ValidationError):
            EmployeeCreate(
                name="a" * 101,  # Max is 100
                email="john@example.com",
                department="IT",
                position="Developer",
            )

    def test_employee_update_partial(self):
        """Test partial employee update"""
        update = EmployeeUpdate(name="New Name")

        assert update.name == "New Name"
        assert update.email is None
        assert update.department is None
        assert update.position is None
        assert update.status is None

    def test_employee_update_all_fields(self):
        """Test updating all employee fields"""
        update = EmployeeUpdate(
            name="Updated Name",
            email="updated@example.com",
            department="Finance",
            position="CFO",
            status=EmployeeStatus.INACTIVE,
        )

        assert update.name == "Updated Name"
        assert update.email == "updated@example.com"
        assert update.department == "Finance"
        assert update.position == "CFO"
        assert update.status == EmployeeStatus.INACTIVE

    def test_employee_status_enum_values(self):
        """Test that employee status enum has expected values"""
        assert EmployeeStatus.ACTIVE == "active"
        assert EmployeeStatus.INACTIVE == "inactive"
        assert EmployeeStatus.ON_LEAVE == "on_leave"


class TestTicketSchemas:
    """Test suite for ticket schema models"""

    def test_ticket_create_valid(self):
        """Test creating a valid ticket"""
        future_date = date.today() + timedelta(days=1)
        ticket = TicketCreate(
            title="Server Maintenance",
            description="Routine maintenance",
            scheduled_date=future_date,
            scheduled_time=time(14, 0),
            duration_minutes=120,
            location="Data Center",
            priority=3,
        )

        assert ticket.title == "Server Maintenance"
        assert ticket.description == "Routine maintenance"
        assert ticket.scheduled_date == future_date
        assert ticket.scheduled_time == time(14, 0)
        assert ticket.duration_minutes == 120
        assert ticket.location == "Data Center"
        assert ticket.priority == 3

    def test_ticket_create_minimal_fields(self):
        """Test creating ticket with only required fields"""
        future_date = date.today() + timedelta(days=1)
        ticket = TicketCreate(
            title="Minimal Ticket",
            scheduled_date=future_date,
            scheduled_time=time(10, 0),
            duration_minutes=60,
        )

        assert ticket.title == "Minimal Ticket"
        assert ticket.description is None
        assert ticket.location is None
        assert ticket.priority == 1  # Default value

    def test_ticket_create_past_date_validation(self):
        """Test that past date raises validation error"""
        past_date = date.today() - timedelta(days=1)

        with pytest.raises(ValidationError) as exc_info:
            TicketCreate(
                title="Past Ticket",
                scheduled_date=past_date,
                scheduled_time=time(10, 0),
                duration_minutes=60,
            )

        errors = exc_info.value.errors()
        assert any("scheduled_date" in str(error["loc"]) for error in errors)
        assert any("past" in str(error["msg"]).lower() for error in errors)

    def test_ticket_create_today_date_valid(self):
        """Test that today's date is valid"""
        ticket = TicketCreate(
            title="Today Ticket",
            scheduled_date=date.today(),
            scheduled_time=time(10, 0),
            duration_minutes=60,
        )

        assert ticket.scheduled_date == date.today()

    def test_ticket_create_invalid_duration(self):
        """Test that invalid duration raises validation error"""
        future_date = date.today() + timedelta(days=1)

        # Duration must be greater than 0
        with pytest.raises(ValidationError):
            TicketCreate(
                title="Invalid Duration",
                scheduled_date=future_date,
                scheduled_time=time(10, 0),
                duration_minutes=0,
            )

        # Duration must be <= 480 (8 hours)
        with pytest.raises(ValidationError):
            TicketCreate(
                title="Too Long Duration",
                scheduled_date=future_date,
                scheduled_time=time(10, 0),
                duration_minutes=481,
            )

    def test_ticket_create_invalid_priority(self):
        """Test that invalid priority raises validation error"""
        future_date = date.today() + timedelta(days=1)

        # Priority must be >= 1
        with pytest.raises(ValidationError):
            TicketCreate(
                title="Invalid Priority",
                scheduled_date=future_date,
                scheduled_time=time(10, 0),
                duration_minutes=60,
                priority=0,
            )

        # Priority must be <= 5
        with pytest.raises(ValidationError):
            TicketCreate(
                title="Invalid Priority",
                scheduled_date=future_date,
                scheduled_time=time(10, 0),
                duration_minutes=60,
                priority=6,
            )

    def test_ticket_create_empty_title(self):
        """Test that empty title raises validation error"""
        future_date = date.today() + timedelta(days=1)

        with pytest.raises(ValidationError):
            TicketCreate(
                title="",
                scheduled_date=future_date,
                scheduled_time=time(10, 0),
                duration_minutes=60,
            )

    def test_ticket_update_partial(self):
        """Test partial ticket update"""
        update = TicketUpdate(title="Updated Title", priority=5)

        assert update.title == "Updated Title"
        assert update.priority == 5
        assert update.description is None
        assert update.scheduled_date is None
        assert update.status is None

    def test_ticket_update_status(self):
        """Test updating ticket status"""
        update = TicketUpdate(status=TicketStatus.COMPLETED)

        assert update.status == TicketStatus.COMPLETED

    def test_ticket_update_past_date_validation(self):
        """Test that updating to past date raises validation error"""
        past_date = date.today() - timedelta(days=1)

        with pytest.raises(ValidationError) as exc_info:
            TicketUpdate(scheduled_date=past_date)

        errors = exc_info.value.errors()
        assert any("scheduled_date" in str(error["loc"]) for error in errors)

    def test_ticket_status_enum_values(self):
        """Test that ticket status enum has expected values"""
        assert TicketStatus.AVAILABLE == "available"
        assert TicketStatus.ASSIGNED == "assigned"
        assert TicketStatus.COMPLETED == "completed"
        assert TicketStatus.CANCELLED == "cancelled"


class TestAssignmentSchemas:
    """Test suite for assignment schema models"""

    def test_assignment_create_valid(self):
        """Test creating a valid assignment"""
        assignment = AssignmentCreate(
            ticket_id=1, employee_id=1, notes="Primary technician"
        )

        assert assignment.ticket_id == 1
        assert assignment.employee_id == 1
        assert assignment.notes == "Primary technician"

    def test_assignment_create_without_notes(self):
        """Test creating assignment without notes"""
        assignment = AssignmentCreate(ticket_id=1, employee_id=1)

        assert assignment.ticket_id == 1
        assert assignment.employee_id == 1
        assert assignment.notes is None

    def test_assignment_create_missing_required_fields(self):
        """Test that missing required fields raises validation error"""
        # Missing ticket_id
        with pytest.raises(ValidationError):
            AssignmentCreate(employee_id=1)

        # Missing employee_id
        with pytest.raises(ValidationError):
            AssignmentCreate(ticket_id=1)

    def test_assignment_reschedule_valid(self):
        """Test creating a valid reschedule request"""
        reschedule = AssignmentReschedule(
            new_ticket_id=2, notes="Rescheduled due to conflict"
        )

        assert reschedule.new_ticket_id == 2
        assert reschedule.notes == "Rescheduled due to conflict"

    def test_assignment_reschedule_without_notes(self):
        """Test creating reschedule request without notes"""
        reschedule = AssignmentReschedule(new_ticket_id=2)

        assert reschedule.new_ticket_id == 2
        assert reschedule.notes is None

    def test_assignment_reschedule_missing_ticket_id(self):
        """Test that missing new_ticket_id raises validation error"""
        with pytest.raises(ValidationError):
            AssignmentReschedule(notes="Some notes")

    def test_assignment_status_enum_values(self):
        """Test that assignment status enum has expected values"""
        assert AssignmentStatus.ACTIVE == "active"
        assert AssignmentStatus.COMPLETED == "completed"
        assert AssignmentStatus.CANCELLED == "cancelled"
        assert AssignmentStatus.RESCHEDULED == "rescheduled"

    def test_assignment_notes_max_length(self):
        """Test that notes exceeding max length raises validation error"""
        with pytest.raises(ValidationError):
            AssignmentCreate(ticket_id=1, employee_id=1, notes="a" * 501)  # Max is 500

    def test_assignment_reschedule_notes_max_length(self):
        """Test that reschedule notes exceeding max length raises validation error"""
        with pytest.raises(ValidationError):
            AssignmentReschedule(new_ticket_id=2, notes="a" * 501)  # Max is 500


class TestSchemaIntegration:
    """Test suite for schema integration and edge cases"""

    def test_employee_email_case_sensitivity(self):
        """Test that email validation normalizes domain to lowercase"""
        employee1 = EmployeeCreate(
            name="User 1", email="user@EXAMPLE.COM", department="IT", position="Dev"
        )
        employee2 = EmployeeCreate(
            name="User 2", email="USER@example.com", department="IT", position="Dev"
        )

        # Email validator normalizes domain part to lowercase (user part may vary)
        assert employee1.email == "user@example.com"
        assert employee2.email == "USER@example.com"

        # Both are valid emails
        assert "@example.com" in employee1.email.lower()
        assert "@example.com" in employee2.email.lower()

    def test_ticket_extreme_valid_values(self):
        """Test tickets with extreme but valid values"""
        future_date = date.today() + timedelta(days=365)

        ticket = TicketCreate(
            title="X",  # Minimum length
            scheduled_date=future_date,  # Far future
            scheduled_time=time(23, 59),  # Late time
            duration_minutes=480,  # Maximum duration (8 hours)
            priority=5,  # Maximum priority
        )

        assert ticket.title == "X"
        assert ticket.duration_minutes == 480
        assert ticket.priority == 5

    def test_ticket_description_none_vs_empty(self):
        """Test difference between None and empty string for optional fields"""
        future_date = date.today() + timedelta(days=1)

        # With None
        ticket1 = TicketCreate(
            title="Ticket 1",
            description=None,
            scheduled_date=future_date,
            scheduled_time=time(10, 0),
            duration_minutes=60,
        )
        assert ticket1.description is None

        # With empty string (should be valid)
        ticket2 = TicketCreate(
            title="Ticket 2",
            description="",
            scheduled_date=future_date,
            scheduled_time=time(10, 0),
            duration_minutes=60,
        )
        assert ticket2.description == ""
