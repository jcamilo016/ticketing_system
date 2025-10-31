"""
Ticket API routes
"""

import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException, status, Query
from fastapi.responses import JSONResponse

from models.schemas import (
    Ticket, TicketCreate, TicketUpdate, TicketList, TicketStatus, MessageResponse
)
from services.database import db

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/tickets/",
    response_model=Ticket,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new ticket",
    description="Create a new ticket with schedule information",
)
async def create_ticket(ticket_data: TicketCreate) -> Ticket:
    """Create a new ticket"""
    try:
        ticket = db.create_ticket(ticket_data)
        logger.info(f"Ticket created successfully: {ticket.id}")
        return ticket
    
    except Exception as e:
        logger.error(f"Error creating ticket: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/tickets/",
    response_model=TicketList,
    summary="List all tickets",
    description="Retrieve a list of all tickets, optionally filtered by status",
)
async def get_tickets(
    status_filter: Optional[TicketStatus] = Query(None, description="Filter tickets by status")
) -> TicketList:
    """Get all tickets with optional status filter"""
    try:
        tickets = db.get_all_tickets(status_filter=status_filter)
        logger.info(f"Retrieved {len(tickets)} tickets" + (f" with status {status_filter}" if status_filter else ""))
        return TicketList(tickets=tickets, total=len(tickets))
    
    except Exception as e:
        logger.error(f"Error retrieving tickets: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/tickets/{ticket_id}",
    response_model=Ticket,
    summary="Get ticket by ID",
    description="Retrieve details of a specific ticket",
)
async def get_ticket(ticket_id: int) -> Ticket:
    """Get ticket by ID"""
    try:
        ticket = db.get_ticket(ticket_id)
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticket with ID {ticket_id} not found"
            )
        
        logger.info(f"Retrieved ticket: {ticket_id}")
        return ticket
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving ticket {ticket_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.put(
    "/tickets/{ticket_id}",
    response_model=Ticket,
    summary="Update ticket",
    description="Update a ticket's information (time, duration, or status)",
)
async def update_ticket(ticket_id: int, ticket_data: TicketUpdate) -> Ticket:
    """Update ticket information"""
    try:
        # Check if ticket exists
        existing_ticket = db.get_ticket(ticket_id)
        if not existing_ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticket with ID {ticket_id} not found"
            )
        
        # Validate status transitions
        if ticket_data.status:
            current_status = existing_ticket.status
            if current_status == TicketStatus.ASSIGNED and ticket_data.status == TicketStatus.AVAILABLE:
                # Check if there are active assignments for this ticket
                assignments = db.get_all_assignments()
                active_assignments = [
                    a for a in assignments 
                    if a.ticket_id == ticket_id and a.status.value == "active"
                ]
                if active_assignments:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Cannot change status to available while ticket has active assignments"
                    )
        
        updated_ticket = db.update_ticket(ticket_id, ticket_data)
        logger.info(f"Ticket updated successfully: {ticket_id}")
        return updated_ticket
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating ticket {ticket_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.delete(
    "/tickets/{ticket_id}",
    response_model=MessageResponse,
    summary="Delete ticket",
    description="Delete a specific ticket from the system",
)
async def delete_ticket(ticket_id: int) -> MessageResponse:
    """Delete ticket"""
    try:
        # Check if ticket exists
        existing_ticket = db.get_ticket(ticket_id)
        if not existing_ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticket with ID {ticket_id} not found"
            )
        
        # Try to delete ticket
        deleted = db.delete_ticket(ticket_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete ticket with active assignments"
            )
        
        logger.info(f"Ticket deleted successfully: {ticket_id}")
        return MessageResponse(message=f"Ticket {ticket_id} deleted successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting ticket {ticket_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )