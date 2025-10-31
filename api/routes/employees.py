"""
Employee API routes
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from models.schemas import (
    Employee, EmployeeCreate, EmployeeUpdate, EmployeeList, MessageResponse
)
from services.database import db

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/employees/",
    response_model=Employee,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new employee",
    description="Create a new employee with the provided information",
)
async def create_employee(employee_data: EmployeeCreate) -> Employee:
    """Create a new employee"""
    try:
        # Check if email already exists
        existing_employees = db.get_all_employees()
        if any(emp.email == employee_data.email for emp in existing_employees):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Employee with this email already exists"
            )
        
        employee = db.create_employee(employee_data)
        logger.info(f"Employee created successfully: {employee.id}")
        return employee
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating employee: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/employees/",
    response_model=EmployeeList,
    summary="List all employees",
    description="Retrieve a list of all employees in the system",
)
async def get_employees() -> EmployeeList:
    """Get all employees"""
    try:
        employees = db.get_all_employees()
        logger.info(f"Retrieved {len(employees)} employees")
        return EmployeeList(employees=employees, total=len(employees))
    
    except Exception as e:
        logger.error(f"Error retrieving employees: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/employees/{employee_id}",
    response_model=Employee,
    summary="Get employee by ID",
    description="Retrieve information about a specific employee",
)
async def get_employee(employee_id: int) -> Employee:
    """Get employee by ID"""
    try:
        employee = db.get_employee(employee_id)
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID {employee_id} not found"
            )
        
        logger.info(f"Retrieved employee: {employee_id}")
        return employee
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving employee {employee_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.put(
    "/employees/{employee_id}",
    response_model=Employee,
    summary="Update employee",
    description="Update information for a specific employee",
)
async def update_employee(employee_id: int, employee_data: EmployeeUpdate) -> Employee:
    """Update employee information"""
    try:
        # Check if employee exists
        existing_employee = db.get_employee(employee_id)
        if not existing_employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID {employee_id} not found"
            )
        
        # Check email uniqueness if email is being updated
        if employee_data.email:
            existing_employees = db.get_all_employees()
            if any(emp.email == employee_data.email and emp.id != employee_id for emp in existing_employees):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Employee with this email already exists"
                )
        
        updated_employee = db.update_employee(employee_id, employee_data)
        logger.info(f"Employee updated successfully: {employee_id}")
        return updated_employee
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating employee {employee_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.delete(
    "/employees/{employee_id}",
    response_model=MessageResponse,
    summary="Delete employee",
    description="Delete a specific employee from the system",
)
async def delete_employee(employee_id: int) -> MessageResponse:
    """Delete employee"""
    try:
        # Check if employee exists
        existing_employee = db.get_employee(employee_id)
        if not existing_employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID {employee_id} not found"
            )
        
        # Try to delete employee
        deleted = db.delete_employee(employee_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete employee with active assignments"
            )
        
        logger.info(f"Employee deleted successfully: {employee_id}")
        return MessageResponse(message=f"Employee {employee_id} deleted successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting employee {employee_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )