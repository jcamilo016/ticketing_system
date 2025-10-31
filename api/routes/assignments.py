"""
Assignment API routes
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from models.schemas import (
    Assignment, AssignmentCreate, AssignmentReschedule, AssignmentList, MessageResponse
)
from services.database import db

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/assignments/",
    response_model=Assignment,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new assignment",
    description="Assign a ticket to an employee",
)
async def create_assignment(assignment_data: AssignmentCreate) -> Assignment:
    """Create a new assignment (assign ticket to employee)"""
    try:
        # Validate employee exists
        if not db.employee_exists(assignment_data.employee_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID {assignment_data.employee_id} not found"
            )
        
        # Validate ticket exists
        if not db.ticket_exists(assignment_data.ticket_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticket with ID {assignment_data.ticket_id} not found"
            )
        
        # Validate ticket is available
        if not db.is_ticket_available(assignment_data.ticket_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ticket with ID {assignment_data.ticket_id} is not available for assignment"
            )
        
        assignment = db.create_assignment(assignment_data)
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create assignment"
            )
        
        logger.info(f"Assignment created successfully: {assignment.id}")
        return assignment
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating assignment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/assignments/",
    response_model=AssignmentList,
    summary="List all assignments",
    description="Retrieve a list of all assignments in the system",
)
async def get_assignments() -> AssignmentList:
    """Get all assignments"""
    try:
        assignments = db.get_all_assignments()
        logger.info(f"Retrieved {len(assignments)} assignments")
        return AssignmentList(assignments=assignments, total=len(assignments))
    
    except Exception as e:
        logger.error(f"Error retrieving assignments: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/assignments/{assignment_id}",
    response_model=Assignment,
    summary="Get assignment by ID",
    description="Retrieve details of a specific assignment",
)
async def get_assignment(assignment_id: int) -> Assignment:
    """Get assignment by ID"""
    try:
        assignment = db.get_assignment(assignment_id)
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Assignment with ID {assignment_id} not found"
            )
        
        logger.info(f"Retrieved assignment: {assignment_id}")
        return assignment
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving assignment {assignment_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.patch(
    "/assignments/{assignment_id}/cancel",
    response_model=Assignment,
    summary="Cancel assignment",
    description="Cancel an active assignment and make the ticket available again",
)
async def cancel_assignment(assignment_id: int) -> Assignment:
    """Cancel an assignment"""
    try:
        # Check if assignment exists
        existing_assignment = db.get_assignment(assignment_id)
        if not existing_assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Assignment with ID {assignment_id} not found"
            )
        
        # Check if assignment can be cancelled
        if existing_assignment.status.value != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Assignment with ID {assignment_id} is not active and cannot be cancelled"
            )
        
        cancelled_assignment = db.cancel_assignment(assignment_id)
        if not cancelled_assignment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to cancel assignment"
            )
        
        logger.info(f"Assignment cancelled successfully: {assignment_id}")
        return cancelled_assignment
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling assignment {assignment_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.patch(
    "/assignments/{assignment_id}/reschedule",
    response_model=Assignment,
    summary="Reschedule assignment",
    description="Reschedule an assignment to a different ticket",
)
async def reschedule_assignment(assignment_id: int, reschedule_data: AssignmentReschedule) -> Assignment:
    """Reschedule an assignment to a different ticket"""
    try:
        # Check if assignment exists
        existing_assignment = db.get_assignment(assignment_id)
        if not existing_assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Assignment with ID {assignment_id} not found"
            )
        
        # Check if assignment can be rescheduled
        if existing_assignment.status.value != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Assignment with ID {assignment_id} is not active and cannot be rescheduled"
            )
        
        # Validate new ticket exists
        if not db.ticket_exists(reschedule_data.new_ticket_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticket with ID {reschedule_data.new_ticket_id} not found"
            )
        
        # Validate new ticket is available
        if not db.is_ticket_available(reschedule_data.new_ticket_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ticket with ID {reschedule_data.new_ticket_id} is not available for assignment"
            )
        
        # Check if trying to reschedule to the same ticket
        if existing_assignment.ticket_id == reschedule_data.new_ticket_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot reschedule assignment to the same ticket"
            )
        
        rescheduled_assignment = db.reschedule_assignment(
            assignment_id, 
            reschedule_data.new_ticket_id, 
            reschedule_data.notes
        )
        if not rescheduled_assignment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to reschedule assignment"
            )
        
        logger.info(f"Assignment rescheduled successfully: {assignment_id} -> ticket {reschedule_data.new_ticket_id}")
        return rescheduled_assignment
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error rescheduling assignment {assignment_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )