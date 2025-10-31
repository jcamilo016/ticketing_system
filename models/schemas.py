"""
Pydantic models for the ticketing system
"""

from datetime import datetime, date, time
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, validator


class EmployeeStatus(str, Enum):
    """Employee status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ON_LEAVE = "on_leave"


class TicketStatus(str, Enum):
    """Ticket status enumeration"""
    AVAILABLE = "available"
    ASSIGNED = "assigned"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class AssignmentStatus(str, Enum):
    """Assignment status enumeration"""
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESCHEDULED = "rescheduled"


# Employee Models
class EmployeeBase(BaseModel):
    """Base employee model"""
    name: str = Field(..., min_length=1, max_length=100, description="Employee name")
    email: EmailStr = Field(..., description="Employee email address")
    department: str = Field(..., min_length=1, max_length=50, description="Department")
    position: str = Field(..., min_length=1, max_length=100, description="Job position")
    status: EmployeeStatus = Field(default=EmployeeStatus.ACTIVE, description="Employee status")


class EmployeeCreate(EmployeeBase):
    """Employee creation model"""
    pass


class EmployeeUpdate(BaseModel):
    """Employee update model"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    department: Optional[str] = Field(None, min_length=1, max_length=50)
    position: Optional[str] = Field(None, min_length=1, max_length=100)
    status: Optional[EmployeeStatus] = None


class Employee(EmployeeBase):
    """Employee response model"""
    id: int = Field(..., description="Employee ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True


# Ticket Models
class TicketBase(BaseModel):
    """Base ticket model"""
    title: str = Field(..., min_length=1, max_length=200, description="Ticket title")
    description: Optional[str] = Field(None, max_length=1000, description="Ticket description")
    scheduled_date: date = Field(..., description="Scheduled date")
    scheduled_time: time = Field(..., description="Scheduled time")
    duration_minutes: int = Field(..., gt=0, le=480, description="Duration in minutes (max 8 hours)")
    location: Optional[str] = Field(None, max_length=200, description="Location")
    priority: int = Field(default=1, ge=1, le=5, description="Priority level (1-5)")

    @validator('scheduled_date')
    @classmethod
    def validate_future_date(cls, v: date) -> date:
        """Validate that the scheduled date is not in the past"""
        if v < date.today():
            raise ValueError('Scheduled date cannot be in the past')
        return v


class TicketCreate(TicketBase):
    """Ticket creation model"""
    pass


class TicketUpdate(BaseModel):
    """Ticket update model"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    scheduled_date: Optional[date] = None
    scheduled_time: Optional[time] = None
    duration_minutes: Optional[int] = Field(None, gt=0, le=480)
    location: Optional[str] = Field(None, max_length=200)
    priority: Optional[int] = Field(None, ge=1, le=5)
    status: Optional[TicketStatus] = None

    @validator('scheduled_date')
    @classmethod
    def validate_future_date(cls, v: Optional[date]) -> Optional[date]:
        """Validate that the scheduled date is not in the past"""
        if v and v < date.today():
            raise ValueError('Scheduled date cannot be in the past')
        return v


class Ticket(TicketBase):
    """Ticket response model"""
    id: int = Field(..., description="Ticket ID")
    status: TicketStatus = Field(..., description="Ticket status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True


# Assignment Models
class AssignmentBase(BaseModel):
    """Base assignment model"""
    ticket_id: int = Field(..., description="Ticket ID")
    employee_id: int = Field(..., description="Employee ID")
    notes: Optional[str] = Field(None, max_length=500, description="Assignment notes")


class AssignmentCreate(AssignmentBase):
    """Assignment creation model"""
    pass


class AssignmentReschedule(BaseModel):
    """Assignment reschedule model"""
    new_ticket_id: int = Field(..., description="New ticket ID to assign")
    notes: Optional[str] = Field(None, max_length=500, description="Reschedule notes")


class Assignment(AssignmentBase):
    """Assignment response model"""
    id: int = Field(..., description="Assignment ID")
    status: AssignmentStatus = Field(..., description="Assignment status")
    assigned_at: datetime = Field(..., description="Assignment timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    employee: Employee = Field(..., description="Assigned employee")
    ticket: Ticket = Field(..., description="Assigned ticket")

    class Config:
        from_attributes = True


# Response Models
class EmployeeList(BaseModel):
    """Employee list response"""
    employees: List[Employee]
    total: int


class TicketList(BaseModel):
    """Ticket list response"""
    tickets: List[Ticket]
    total: int


class AssignmentList(BaseModel):
    """Assignment list response"""
    assignments: List[Assignment]
    total: int


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str