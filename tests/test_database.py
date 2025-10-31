"""
Unit tests for database service
"""

from datetime import date, time, datetime

import pytest

from services.database import DatabaseService
from models.schemas import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeStatus,
    TicketCreate,
    TicketUpdate,
    TicketStatus,
    AssignmentCreate,
    AssignmentStatus,
)


class TestEmployeeOperations:
    """Test suite for employee CRUD operations"""

    def test_create_employee(
        self, test_db: DatabaseService, sample_employee_data: dict
    ):
        """Test creating a new employee"""
        employee_data = EmployeeCreate(**sample_employee_data)
        employee = test_db.create_employee(employee_data)

        assert employee.id == 1
        assert employee.name == sample_employee_data["name"]
        assert employee.email == sample_employee_data["email"]
        assert employee.department == sample_employee_data["department"]
        assert employee.position == sample_employee_data["position"]
        assert employee.status == EmployeeStatus.ACTIVE
        assert employee.created_at is not None
        assert employee.updated_at is not None

    def test_create_multiple_employees(self, test_db: DatabaseService):
        """Test creating multiple employees with incrementing IDs"""
        emp1 = test_db.create_employee(
            EmployeeCreate(
                name="John Doe",
                email="john@example.com",
                department="IT",
                position="Developer",
            )
        )
        emp2 = test_db.create_employee(
            EmployeeCreate(
                name="Jane Smith",
                email="jane@example.com",
                department="HR",
                position="Manager",
            )
        )

        assert emp1.id == 1
        assert emp2.id == 2
        assert emp1.id != emp2.id

    def test_get_employee(self, test_db: DatabaseService, created_employee):
        """Test retrieving an employee by ID"""
        employee = test_db.get_employee(created_employee.id)

        assert employee is not None
        assert employee.id == created_employee.id
        assert employee.name == created_employee.name
        assert employee.email == created_employee.email

    def test_get_employee_not_found(self, test_db: DatabaseService):
        """Test retrieving a non-existent employee"""
        employee = test_db.get_employee(999)
        assert employee is None

    def test_get_all_employees(self, test_db: DatabaseService):
        """Test retrieving all employees"""
        # Create multiple employees
        test_db.create_employee(
            EmployeeCreate(
                name="Employee 1",
                email="emp1@example.com",
                department="IT",
                position="Dev",
            )
        )
        test_db.create_employee(
            EmployeeCreate(
                name="Employee 2",
                email="emp2@example.com",
                department="HR",
                position="Manager",
            )
        )

        employees = test_db.get_all_employees()
        assert len(employees) == 2
        assert employees[0].name == "Employee 1"
        assert employees[1].name == "Employee 2"

    def test_get_all_employees_empty(self, test_db: DatabaseService):
        """Test retrieving all employees when database is empty"""
        employees = test_db.get_all_employees()
        assert len(employees) == 0

    def test_update_employee(self, test_db: DatabaseService, created_employee):
        """Test updating employee information"""
        update_data = EmployeeUpdate(name="Updated Name", position="Senior Developer")

        updated_employee = test_db.update_employee(created_employee.id, update_data)

        assert updated_employee is not None
        assert updated_employee.name == "Updated Name"
        assert updated_employee.position == "Senior Developer"
        assert updated_employee.email == created_employee.email  # Unchanged
        assert updated_employee.updated_at > created_employee.updated_at

    def test_update_employee_status(self, test_db: DatabaseService, created_employee):
        """Test updating employee status"""
        update_data = EmployeeUpdate(status=EmployeeStatus.INACTIVE)

        updated_employee = test_db.update_employee(created_employee.id, update_data)

        assert updated_employee.status == EmployeeStatus.INACTIVE

    def test_update_employee_not_found(self, test_db: DatabaseService):
        """Test updating a non-existent employee"""
        update_data = EmployeeUpdate(name="New Name")
        result = test_db.update_employee(999, update_data)

        assert result is None

    def test_update_employee_no_changes(
        self, test_db: DatabaseService, created_employee
    ):
        """Test updating employee with no actual changes"""
        original_updated_at = created_employee.updated_at
        update_data = EmployeeUpdate()

        updated_employee = test_db.update_employee(created_employee.id, update_data)

        assert updated_employee is not None
        assert updated_employee.name == created_employee.name

    def test_delete_employee(self, test_db: DatabaseService, created_employee):
        """Test deleting an employee"""
        result = test_db.delete_employee(created_employee.id)

        assert result is True
        assert test_db.get_employee(created_employee.id) is None

    def test_delete_employee_not_found(self, test_db: DatabaseService):
        """Test deleting a non-existent employee"""
        result = test_db.delete_employee(999)
        assert result is False

    def test_delete_employee_with_active_assignments(
        self, test_db: DatabaseService, created_employee, created_ticket
    ):
        """Test that employee with active assignments cannot be deleted"""
        # Create an assignment
        assignment_data = AssignmentCreate(
            ticket_id=created_ticket.id, employee_id=created_employee.id, notes="Test"
        )
        test_db.create_assignment(assignment_data)

        # Try to delete employee
        result = test_db.delete_employee(created_employee.id)

        assert result is False
        assert test_db.get_employee(created_employee.id) is not None

    def test_employee_exists(self, test_db: DatabaseService, created_employee):
        """Test checking if employee exists"""
        assert test_db.employee_exists(created_employee.id) is True
        assert test_db.employee_exists(999) is False


class TestTicketOperations:
    """Test suite for ticket CRUD operations"""

    def test_create_ticket(self, test_db: DatabaseService, sample_ticket_data: dict):
        """Test creating a new ticket"""
        ticket_data = TicketCreate(**sample_ticket_data)
        ticket = test_db.create_ticket(ticket_data)

        assert ticket.id == 1
        assert ticket.title == sample_ticket_data["title"]
        assert ticket.description == sample_ticket_data["description"]
        assert ticket.scheduled_date == sample_ticket_data["scheduled_date"]
        assert ticket.scheduled_time == sample_ticket_data["scheduled_time"]
        assert ticket.duration_minutes == sample_ticket_data["duration_minutes"]
        assert ticket.location == sample_ticket_data["location"]
        assert ticket.priority == sample_ticket_data["priority"]
        assert ticket.status == TicketStatus.AVAILABLE
        assert ticket.created_at is not None
        assert ticket.updated_at is not None

    def test_create_multiple_tickets(self, test_db: DatabaseService):
        """Test creating multiple tickets with incrementing IDs"""
        ticket1 = test_db.create_ticket(
            TicketCreate(
                title="Ticket 1",
                scheduled_date=date(2025, 12, 1),
                scheduled_time=time(10, 0),
                duration_minutes=60,
                priority=1,
            )
        )
        ticket2 = test_db.create_ticket(
            TicketCreate(
                title="Ticket 2",
                scheduled_date=date(2025, 12, 2),
                scheduled_time=time(14, 0),
                duration_minutes=90,
                priority=2,
            )
        )

        assert ticket1.id == 1
        assert ticket2.id == 2

    def test_get_ticket(self, test_db: DatabaseService, created_ticket):
        """Test retrieving a ticket by ID"""
        ticket = test_db.get_ticket(created_ticket.id)

        assert ticket is not None
        assert ticket.id == created_ticket.id
        assert ticket.title == created_ticket.title

    def test_get_ticket_not_found(self, test_db: DatabaseService):
        """Test retrieving a non-existent ticket"""
        ticket = test_db.get_ticket(999)
        assert ticket is None

    def test_get_all_tickets(self, test_db: DatabaseService):
        """Test retrieving all tickets"""
        test_db.create_ticket(
            TicketCreate(
                title="Ticket 1",
                scheduled_date=date(2025, 12, 1),
                scheduled_time=time(10, 0),
                duration_minutes=60,
                priority=1,
            )
        )
        test_db.create_ticket(
            TicketCreate(
                title="Ticket 2",
                scheduled_date=date(2025, 12, 2),
                scheduled_time=time(14, 0),
                duration_minutes=90,
                priority=2,
            )
        )

        tickets = test_db.get_all_tickets()
        assert len(tickets) == 2

    def test_get_all_tickets_with_status_filter(self, test_db: DatabaseService):
        """Test retrieving tickets filtered by status"""
        ticket1 = test_db.create_ticket(
            TicketCreate(
                title="Ticket 1",
                scheduled_date=date(2025, 12, 1),
                scheduled_time=time(10, 0),
                duration_minutes=60,
                priority=1,
            )
        )
        ticket2 = test_db.create_ticket(
            TicketCreate(
                title="Ticket 2",
                scheduled_date=date(2025, 12, 2),
                scheduled_time=time(14, 0),
                duration_minutes=90,
                priority=2,
            )
        )

        # Change status of one ticket
        test_db.update_ticket(ticket1.id, TicketUpdate(status=TicketStatus.COMPLETED))

        # Filter by available status
        available_tickets = test_db.get_all_tickets(
            status_filter=TicketStatus.AVAILABLE
        )
        assert len(available_tickets) == 1
        assert available_tickets[0].id == ticket2.id

        # Filter by completed status
        completed_tickets = test_db.get_all_tickets(
            status_filter=TicketStatus.COMPLETED
        )
        assert len(completed_tickets) == 1
        assert completed_tickets[0].id == ticket1.id

    def test_update_ticket(self, test_db: DatabaseService, created_ticket):
        """Test updating ticket information"""
        update_data = TicketUpdate(title="Updated Title", priority=5)

        updated_ticket = test_db.update_ticket(created_ticket.id, update_data)

        assert updated_ticket is not None
        assert updated_ticket.title == "Updated Title"
        assert updated_ticket.priority == 5
        assert updated_ticket.description == created_ticket.description  # Unchanged

    def test_update_ticket_status(self, test_db: DatabaseService, created_ticket):
        """Test updating ticket status"""
        update_data = TicketUpdate(status=TicketStatus.COMPLETED)

        updated_ticket = test_db.update_ticket(created_ticket.id, update_data)

        assert updated_ticket.status == TicketStatus.COMPLETED

    def test_update_ticket_not_found(self, test_db: DatabaseService):
        """Test updating a non-existent ticket"""
        update_data = TicketUpdate(title="New Title")
        result = test_db.update_ticket(999, update_data)

        assert result is None

    def test_delete_ticket(self, test_db: DatabaseService, created_ticket):
        """Test deleting a ticket"""
        result = test_db.delete_ticket(created_ticket.id)

        assert result is True
        assert test_db.get_ticket(created_ticket.id) is None

    def test_delete_ticket_not_found(self, test_db: DatabaseService):
        """Test deleting a non-existent ticket"""
        result = test_db.delete_ticket(999)
        assert result is False

    def test_delete_ticket_with_active_assignments(
        self, test_db: DatabaseService, created_employee, created_ticket
    ):
        """Test that ticket with active assignments cannot be deleted"""
        # Create an assignment
        assignment_data = AssignmentCreate(
            ticket_id=created_ticket.id, employee_id=created_employee.id, notes="Test"
        )
        test_db.create_assignment(assignment_data)

        # Try to delete ticket
        result = test_db.delete_ticket(created_ticket.id)

        assert result is False
        assert test_db.get_ticket(created_ticket.id) is not None

    def test_ticket_exists(self, test_db: DatabaseService, created_ticket):
        """Test checking if ticket exists"""
        assert test_db.ticket_exists(created_ticket.id) is True
        assert test_db.ticket_exists(999) is False

    def test_is_ticket_available(self, test_db: DatabaseService, created_ticket):
        """Test checking if ticket is available for assignment"""
        assert test_db.is_ticket_available(created_ticket.id) is True

        # Update ticket status
        test_db.update_ticket(
            created_ticket.id, TicketUpdate(status=TicketStatus.ASSIGNED)
        )
        assert test_db.is_ticket_available(created_ticket.id) is False


class TestAssignmentOperations:
    """Test suite for assignment CRUD operations"""

    def test_create_assignment(
        self, test_db: DatabaseService, created_employee, created_ticket
    ):
        """Test creating a new assignment"""
        assignment_data = AssignmentCreate(
            ticket_id=created_ticket.id,
            employee_id=created_employee.id,
            notes="Test assignment",
        )

        assignment = test_db.create_assignment(assignment_data)

        assert assignment is not None
        assert assignment.id == 1
        assert assignment.ticket_id == created_ticket.id
        assert assignment.employee_id == created_employee.id
        assert assignment.notes == "Test assignment"
        assert assignment.status == AssignmentStatus.ACTIVE
        assert assignment.assigned_at is not None
        assert assignment.employee.id == created_employee.id
        assert assignment.ticket.id == created_ticket.id

        # Verify ticket status changed
        ticket = test_db.get_ticket(created_ticket.id)
        assert ticket.status == TicketStatus.ASSIGNED

    def test_create_assignment_employee_not_found(
        self, test_db: DatabaseService, created_ticket
    ):
        """Test creating assignment with non-existent employee"""
        assignment_data = AssignmentCreate(
            ticket_id=created_ticket.id, employee_id=999, notes="Test"
        )

        assignment = test_db.create_assignment(assignment_data)
        assert assignment is None

    def test_create_assignment_ticket_not_found(
        self, test_db: DatabaseService, created_employee
    ):
        """Test creating assignment with non-existent ticket"""
        assignment_data = AssignmentCreate(
            ticket_id=999, employee_id=created_employee.id, notes="Test"
        )

        assignment = test_db.create_assignment(assignment_data)
        assert assignment is None

    def test_create_assignment_ticket_not_available(
        self, test_db: DatabaseService, created_employee, created_ticket
    ):
        """Test creating assignment when ticket is not available"""
        # Make ticket unavailable
        test_db.update_ticket(
            created_ticket.id, TicketUpdate(status=TicketStatus.COMPLETED)
        )

        assignment_data = AssignmentCreate(
            ticket_id=created_ticket.id, employee_id=created_employee.id, notes="Test"
        )

        assignment = test_db.create_assignment(assignment_data)
        assert assignment is None

    def test_get_assignment(self, test_db: DatabaseService, created_assignment):
        """Test retrieving an assignment by ID"""
        assignment = test_db.get_assignment(created_assignment.id)

        assert assignment is not None
        assert assignment.id == created_assignment.id
        assert assignment.employee is not None
        assert assignment.ticket is not None

    def test_get_assignment_not_found(self, test_db: DatabaseService):
        """Test retrieving a non-existent assignment"""
        assignment = test_db.get_assignment(999)
        assert assignment is None

    def test_get_all_assignments(self, test_db: DatabaseService, created_employee):
        """Test retrieving all assignments"""
        # Create multiple tickets and assignments
        ticket1 = test_db.create_ticket(
            TicketCreate(
                title="Ticket 1",
                scheduled_date=date(2025, 12, 1),
                scheduled_time=time(10, 0),
                duration_minutes=60,
                priority=1,
            )
        )
        ticket2 = test_db.create_ticket(
            TicketCreate(
                title="Ticket 2",
                scheduled_date=date(2025, 12, 2),
                scheduled_time=time(14, 0),
                duration_minutes=90,
                priority=2,
            )
        )

        test_db.create_assignment(
            AssignmentCreate(
                ticket_id=ticket1.id,
                employee_id=created_employee.id,
                notes="Assignment 1",
            )
        )
        test_db.create_assignment(
            AssignmentCreate(
                ticket_id=ticket2.id,
                employee_id=created_employee.id,
                notes="Assignment 2",
            )
        )

        assignments = test_db.get_all_assignments()
        assert len(assignments) == 2

    def test_cancel_assignment(self, test_db: DatabaseService, created_assignment):
        """Test cancelling an active assignment"""
        ticket_id = created_assignment.ticket_id

        cancelled = test_db.cancel_assignment(created_assignment.id)

        assert cancelled is not None
        assert cancelled.status == AssignmentStatus.CANCELLED

        # Verify ticket status changed back to available
        ticket = test_db.get_ticket(ticket_id)
        assert ticket.status == TicketStatus.AVAILABLE

    def test_cancel_assignment_not_found(self, test_db: DatabaseService):
        """Test cancelling a non-existent assignment"""
        result = test_db.cancel_assignment(999)
        assert result is None

    def test_cancel_assignment_not_active(
        self, test_db: DatabaseService, created_assignment
    ):
        """Test cancelling an already cancelled assignment"""
        # Cancel first time
        test_db.cancel_assignment(created_assignment.id)

        # Try to cancel again
        result = test_db.cancel_assignment(created_assignment.id)
        assert result is None

    def test_reschedule_assignment(
        self, test_db: DatabaseService, created_employee, created_assignment
    ):
        """Test rescheduling an assignment to a new ticket"""
        # Create a new available ticket
        new_ticket = test_db.create_ticket(
            TicketCreate(
                title="New Ticket",
                scheduled_date=date(2025, 12, 15),
                scheduled_time=time(16, 0),
                duration_minutes=60,
                priority=2,
            )
        )

        old_ticket_id = created_assignment.ticket_id

        rescheduled = test_db.reschedule_assignment(
            created_assignment.id, new_ticket.id, "Rescheduled due to conflict"
        )

        assert rescheduled is not None
        assert rescheduled.ticket_id == new_ticket.id
        assert rescheduled.status == AssignmentStatus.RESCHEDULED
        assert rescheduled.notes == "Rescheduled due to conflict"

        # Verify old ticket is available
        old_ticket = test_db.get_ticket(old_ticket_id)
        assert old_ticket.status == TicketStatus.AVAILABLE

        # Verify new ticket is assigned
        new_ticket_check = test_db.get_ticket(new_ticket.id)
        assert new_ticket_check.status == TicketStatus.ASSIGNED

    def test_reschedule_assignment_not_found(self, test_db: DatabaseService):
        """Test rescheduling a non-existent assignment"""
        result = test_db.reschedule_assignment(999, 1, "Test")
        assert result is None

    def test_reschedule_assignment_not_active(
        self, test_db: DatabaseService, created_assignment
    ):
        """Test rescheduling a cancelled assignment"""
        # Cancel the assignment
        test_db.cancel_assignment(created_assignment.id)

        # Create new ticket
        new_ticket = test_db.create_ticket(
            TicketCreate(
                title="New Ticket",
                scheduled_date=date(2025, 12, 15),
                scheduled_time=time(16, 0),
                duration_minutes=60,
                priority=2,
            )
        )

        # Try to reschedule
        result = test_db.reschedule_assignment(created_assignment.id, new_ticket.id)
        assert result is None

    def test_reschedule_assignment_new_ticket_not_found(
        self, test_db: DatabaseService, created_assignment
    ):
        """Test rescheduling to a non-existent ticket"""
        result = test_db.reschedule_assignment(created_assignment.id, 999)
        assert result is None

    def test_reschedule_assignment_new_ticket_not_available(
        self, test_db: DatabaseService, created_employee, created_assignment
    ):
        """Test rescheduling to an unavailable ticket"""
        # Create a new ticket and make it unavailable
        new_ticket = test_db.create_ticket(
            TicketCreate(
                title="New Ticket",
                scheduled_date=date(2025, 12, 15),
                scheduled_time=time(16, 0),
                duration_minutes=60,
                priority=2,
            )
        )
        test_db.update_ticket(
            new_ticket.id, TicketUpdate(status=TicketStatus.COMPLETED)
        )

        # Try to reschedule
        result = test_db.reschedule_assignment(created_assignment.id, new_ticket.id)
        assert result is None
