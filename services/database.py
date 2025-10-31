"""
In-memory database service for the ticketing system
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional

from models.schemas import (
    Employee, EmployeeCreate, EmployeeUpdate,
    Ticket, TicketCreate, TicketUpdate, TicketStatus,
    Assignment, AssignmentCreate, AssignmentStatus
)

logger = logging.getLogger(__name__)


class DatabaseService:
    """In-memory database service"""
    
    def __init__(self):
        """Initialize the database"""
        self._employees: Dict[int, Dict] = {}
        self._tickets: Dict[int, Dict] = {}
        self._assignments: Dict[int, Dict] = {}
        self._employee_counter = 1
        self._ticket_counter = 1
        self._assignment_counter = 1

    # Employee CRUD operations
    def create_employee(self, employee_data: EmployeeCreate) -> Employee:
        """Create a new employee"""
        employee_id = self._employee_counter
        self._employee_counter += 1
        
        now = datetime.now()
        employee_dict = {
            "id": employee_id,
            "name": employee_data.name,
            "email": employee_data.email,
            "department": employee_data.department,
            "position": employee_data.position,
            "status": employee_data.status,
            "created_at": now,
            "updated_at": now,
        }
        
        self._employees[employee_id] = employee_dict
        logger.info(f"Created employee {employee_id}: {employee_data.name}")
        return Employee(**employee_dict)

    def get_employee(self, employee_id: int) -> Optional[Employee]:
        """Get employee by ID"""
        employee_dict = self._employees.get(employee_id)
        if employee_dict:
            return Employee(**employee_dict)
        return None

    def get_all_employees(self) -> List[Employee]:
        """Get all employees"""
        return [Employee(**emp) for emp in self._employees.values()]

    def update_employee(self, employee_id: int, employee_data: EmployeeUpdate) -> Optional[Employee]:
        """Update employee"""
        if employee_id not in self._employees:
            return None
        
        employee_dict = self._employees[employee_id]
        update_data = employee_data.model_dump(exclude_unset=True)
        
        if update_data:
            employee_dict.update(update_data)
            employee_dict["updated_at"] = datetime.now()
            logger.info(f"Updated employee {employee_id}")
        
        return Employee(**employee_dict)

    def delete_employee(self, employee_id: int) -> bool:
        """Delete employee"""
        if employee_id in self._employees:
            # Check if employee has active assignments
            active_assignments = [
                a for a in self._assignments.values()
                if a["employee_id"] == employee_id and a["status"] == AssignmentStatus.ACTIVE
            ]
            if active_assignments:
                return False  # Cannot delete employee with active assignments
            
            del self._employees[employee_id]
            logger.info(f"Deleted employee {employee_id}")
            return True
        return False

    def employee_exists(self, employee_id: int) -> bool:
        """Check if employee exists"""
        return employee_id in self._employees

    # Ticket CRUD operations
    def create_ticket(self, ticket_data: TicketCreate) -> Ticket:
        """Create a new ticket"""
        ticket_id = self._ticket_counter
        self._ticket_counter += 1
        
        now = datetime.now()
        ticket_dict = {
            "id": ticket_id,
            "title": ticket_data.title,
            "description": ticket_data.description,
            "scheduled_date": ticket_data.scheduled_date,
            "scheduled_time": ticket_data.scheduled_time,
            "duration_minutes": ticket_data.duration_minutes,
            "location": ticket_data.location,
            "priority": ticket_data.priority,
            "status": TicketStatus.AVAILABLE,
            "created_at": now,
            "updated_at": now,
        }
        
        self._tickets[ticket_id] = ticket_dict
        logger.info(f"Created ticket {ticket_id}: {ticket_data.title}")
        return Ticket(**ticket_dict)

    def get_ticket(self, ticket_id: int) -> Optional[Ticket]:
        """Get ticket by ID"""
        ticket_dict = self._tickets.get(ticket_id)
        if ticket_dict:
            return Ticket(**ticket_dict)
        return None

    def get_all_tickets(self, status_filter: Optional[TicketStatus] = None) -> List[Ticket]:
        """Get all tickets, optionally filtered by status"""
        tickets = [Ticket(**ticket) for ticket in self._tickets.values()]
        if status_filter:
            tickets = [t for t in tickets if t.status == status_filter]
        return tickets

    def update_ticket(self, ticket_id: int, ticket_data: TicketUpdate) -> Optional[Ticket]:
        """Update ticket"""
        if ticket_id not in self._tickets:
            return None
        
        ticket_dict = self._tickets[ticket_id]
        update_data = ticket_data.model_dump(exclude_unset=True)
        
        if update_data:
            ticket_dict.update(update_data)
            ticket_dict["updated_at"] = datetime.now()
            logger.info(f"Updated ticket {ticket_id}")
        
        return Ticket(**ticket_dict)

    def delete_ticket(self, ticket_id: int) -> bool:
        """Delete ticket"""
        if ticket_id in self._tickets:
            # Check if ticket has active assignments
            active_assignments = [
                a for a in self._assignments.values()
                if a["ticket_id"] == ticket_id and a["status"] == AssignmentStatus.ACTIVE
            ]
            if active_assignments:
                return False  # Cannot delete ticket with active assignments
            
            del self._tickets[ticket_id]
            logger.info(f"Deleted ticket {ticket_id}")
            return True
        return False

    def ticket_exists(self, ticket_id: int) -> bool:
        """Check if ticket exists"""
        return ticket_id in self._tickets

    def is_ticket_available(self, ticket_id: int) -> bool:
        """Check if ticket is available for assignment"""
        ticket_dict = self._tickets.get(ticket_id)
        return ticket_dict and ticket_dict["status"] == TicketStatus.AVAILABLE

    # Assignment CRUD operations
    def create_assignment(self, assignment_data: AssignmentCreate) -> Optional[Assignment]:
        """Create a new assignment"""
        # Validate employee and ticket exist
        if not self.employee_exists(assignment_data.employee_id):
            return None
        if not self.ticket_exists(assignment_data.ticket_id):
            return None
        if not self.is_ticket_available(assignment_data.ticket_id):
            return None
        
        assignment_id = self._assignment_counter
        self._assignment_counter += 1
        
        now = datetime.now()
        assignment_dict = {
            "id": assignment_id,
            "ticket_id": assignment_data.ticket_id,
            "employee_id": assignment_data.employee_id,
            "notes": assignment_data.notes,
            "status": AssignmentStatus.ACTIVE,
            "assigned_at": now,
            "updated_at": now,
        }
        
        # Update ticket status to assigned
        self._tickets[assignment_data.ticket_id]["status"] = TicketStatus.ASSIGNED
        self._tickets[assignment_data.ticket_id]["updated_at"] = now
        
        self._assignments[assignment_id] = assignment_dict
        logger.info(f"Created assignment {assignment_id}: ticket {assignment_data.ticket_id} -> employee {assignment_data.employee_id}")
        
        return self._build_assignment_response(assignment_dict)

    def get_assignment(self, assignment_id: int) -> Optional[Assignment]:
        """Get assignment by ID"""
        assignment_dict = self._assignments.get(assignment_id)
        if assignment_dict:
            return self._build_assignment_response(assignment_dict)
        return None

    def get_all_assignments(self) -> List[Assignment]:
        """Get all assignments"""
        return [self._build_assignment_response(assignment) for assignment in self._assignments.values()]

    def cancel_assignment(self, assignment_id: int) -> Optional[Assignment]:
        """Cancel an assignment"""
        if assignment_id not in self._assignments:
            return None
        
        assignment_dict = self._assignments[assignment_id]
        if assignment_dict["status"] != AssignmentStatus.ACTIVE:
            return None  # Can only cancel active assignments
        
        # Update assignment status
        assignment_dict["status"] = AssignmentStatus.CANCELLED
        assignment_dict["updated_at"] = datetime.now()
        
        # Update ticket status back to available
        ticket_id = assignment_dict["ticket_id"]
        self._tickets[ticket_id]["status"] = TicketStatus.AVAILABLE
        self._tickets[ticket_id]["updated_at"] = datetime.now()
        
        logger.info(f"Cancelled assignment {assignment_id}")
        return self._build_assignment_response(assignment_dict)

    def reschedule_assignment(self, assignment_id: int, new_ticket_id: int, notes: Optional[str] = None) -> Optional[Assignment]:
        """Reschedule an assignment to a new ticket"""
        if assignment_id not in self._assignments:
            return None
        
        assignment_dict = self._assignments[assignment_id]
        if assignment_dict["status"] != AssignmentStatus.ACTIVE:
            return None  # Can only reschedule active assignments
        
        if not self.ticket_exists(new_ticket_id):
            return None
        if not self.is_ticket_available(new_ticket_id):
            return None
        
        old_ticket_id = assignment_dict["ticket_id"]
        
        # Update assignment
        assignment_dict["ticket_id"] = new_ticket_id
        assignment_dict["status"] = AssignmentStatus.RESCHEDULED
        assignment_dict["updated_at"] = datetime.now()
        if notes:
            assignment_dict["notes"] = notes
        
        # Update old ticket status back to available
        self._tickets[old_ticket_id]["status"] = TicketStatus.AVAILABLE
        self._tickets[old_ticket_id]["updated_at"] = datetime.now()
        
        # Update new ticket status to assigned
        self._tickets[new_ticket_id]["status"] = TicketStatus.ASSIGNED
        self._tickets[new_ticket_id]["updated_at"] = datetime.now()
        
        logger.info(f"Rescheduled assignment {assignment_id}: ticket {old_ticket_id} -> {new_ticket_id}")
        return self._build_assignment_response(assignment_dict)

    def _build_assignment_response(self, assignment_dict: Dict) -> Assignment:
        """Build assignment response with employee and ticket data"""
        employee = self.get_employee(assignment_dict["employee_id"])
        ticket = self.get_ticket(assignment_dict["ticket_id"])
        
        return Assignment(
            id=assignment_dict["id"],
            ticket_id=assignment_dict["ticket_id"],
            employee_id=assignment_dict["employee_id"],
            notes=assignment_dict["notes"],
            status=assignment_dict["status"],
            assigned_at=assignment_dict["assigned_at"],
            updated_at=assignment_dict["updated_at"],
            employee=employee,
            ticket=ticket,
        )


# Global database instance
db = DatabaseService()