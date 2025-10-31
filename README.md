# Ticketing System API

A FastAPI-based REST API for managing employee ticket assignments with schedules.

## Features

- **Employee Management**: Create, read, update, and delete employees
- **Ticket Management**: Create and manage tickets with scheduling information
- **Assignment Management**: Assign tickets to employees and manage those assignments
- **In-Memory Database**: Simple Python dict/list-based storage for easy setup
- **Data Validation**: Pydantic models for request/response validation
- **Error Handling**: Comprehensive error handling with appropriate HTTP status codes
- **Logging**: Request logging for monitoring and debugging

## Project Structure

```
tickets_system/
├── main.py                      # FastAPI application entry point
├── requirements.txt             # Python dependencies
├── README.md                   # This file
├── models/
│   ├── __init__.py
│   └── schemas.py              # Pydantic models
├── services/
│   ├── __init__.py
│   └── database.py             # In-memory database service
└── api/
    ├── __init__.py
    └── routes/
        ├── __init__.py
        ├── employees.py        # Employee endpoints
        ├── tickets.py          # Ticket endpoints
        └── assignments.py      # Assignment endpoints
```

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd tickets_system
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Linux/macOS
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Start the server with uvicorn:

```bash
uvicorn main:app --reload
```

The API will be available at:
- **Base URL**: http://localhost:8000
- **Interactive API Documentation**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc

## API Endpoints

### Health Check
- `GET /` - Health check endpoint

### Employees
- `POST /api/v1/employees/` - Create a new employee
- `GET /api/v1/employees/` - List all employees
- `GET /api/v1/employees/{employee_id}` - Get employee by ID
- `PUT /api/v1/employees/{employee_id}` - Update employee
- `DELETE /api/v1/employees/{employee_id}` - Delete employee

### Tickets
- `POST /api/v1/tickets/` - Create a new ticket
- `GET /api/v1/tickets/` - List all tickets (with optional status filter)
- `GET /api/v1/tickets/{ticket_id}` - Get ticket by ID
- `PUT /api/v1/tickets/{ticket_id}` - Update ticket
- `DELETE /api/v1/tickets/{ticket_id}` - Delete ticket

### Assignments
- `POST /api/v1/assignments/` - Create a new assignment
- `GET /api/v1/assignments/` - List all assignments
- `GET /api/v1/assignments/{assignment_id}` - Get assignment by ID
- `PATCH /api/v1/assignments/{assignment_id}/cancel` - Cancel assignment
- `PATCH /api/v1/assignments/{assignment_id}/reschedule` - Reschedule assignment

## Example Usage

### 1. Create an Employee

```bash
curl -X POST "http://localhost:8000/api/v1/employees/" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "John Doe",
       "email": "john.doe@example.com",
       "department": "IT",
       "position": "Software Developer"
     }'
```

### 2. Create a Ticket

```bash
curl -X POST "http://localhost:8000/api/v1/tickets/" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Server Maintenance",
       "description": "Routine server maintenance and updates",
       "scheduled_date": "2025-10-15",
       "scheduled_time": "14:00:00",
       "duration_minutes": 120,
       "location": "Data Center A",
       "priority": 3
     }'
```

### 3. Create an Assignment

```bash
curl -X POST "http://localhost:8000/api/v1/assignments/" \
     -H "Content-Type: application/json" \
     -d '{
       "ticket_id": 1,
       "employee_id": 1,
       "notes": "Primary technician for this maintenance"
     }'
```

## Data Models

### Employee
- `id`: Unique identifier
- `name`: Employee name
- `email`: Email address (unique)
- `department`: Department name
- `position`: Job position
- `status`: Employee status (active, inactive, on_leave)

### Ticket
- `id`: Unique identifier
- `title`: Ticket title
- `description`: Optional description
- `scheduled_date`: Date for the scheduled work
- `scheduled_time`: Time for the scheduled work
- `duration_minutes`: Duration in minutes
- `location`: Optional location
- `priority`: Priority level (1-5)
- `status`: Ticket status (available, assigned, completed, cancelled)

### Assignment
- `id`: Unique identifier
- `ticket_id`: Reference to assigned ticket
- `employee_id`: Reference to assigned employee
- `notes`: Optional assignment notes
- `status`: Assignment status (active, completed, cancelled, rescheduled)

## Business Rules

1. **Email Uniqueness**: Employee emails must be unique
2. **Future Dates**: Tickets can only be scheduled for current date or future dates
3. **Assignment Constraints**: Only available tickets can be assigned
4. **Deletion Rules**: Employees and tickets with active assignments cannot be deleted
5. **Status Transitions**: Certain status changes are restricted based on current state

## Error Handling

The API returns appropriate HTTP status codes:
- `200`: Success
- `201`: Created
- `400`: Bad Request (validation errors, business rule violations)
- `404`: Not Found
- `500`: Internal Server Error

## Logging

All requests are logged with timestamps and relevant information for monitoring and debugging purposes.

## Development

For development, you can run the server with auto-reload:

```bash
uvicorn main:app --reload --log-level debug
```

This will automatically restart the server when you make changes to the code.