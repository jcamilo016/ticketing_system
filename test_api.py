"""
Simple test script to demonstrate the Ticketing System API functionality
"""

import requests
import json
from datetime import date, time, timedelta

# API base URL
BASE_URL = "http://localhost:8000/api/v1"

def test_api():
    """Test the main API endpoints"""
    print("🚀 Testing Ticketing System API")
    print("=" * 50)
    
    # Test health check
    print("\n1. Testing health check...")
    response = requests.get("http://localhost:8000/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test employee creation
    print("\n2. Creating employees...")
    employees_data = [
        {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "department": "IT",
            "position": "Software Developer"
        },
        {
            "name": "Jane Smith",
            "email": "jane.smith@example.com",
            "department": "Operations",
            "position": "System Administrator"
        }
    ]
    
    created_employees = []
    for emp_data in employees_data:
        response = requests.post(f"{BASE_URL}/employees/", json=emp_data)
        print(f"Created employee: {response.status_code} - {response.json()['name']}")
        created_employees.append(response.json())
    
    # Test getting all employees
    print("\n3. Getting all employees...")
    response = requests.get(f"{BASE_URL}/employees/")
    employees = response.json()
    print(f"Total employees: {employees['total']}")
    for emp in employees['employees']:
        print(f"  - {emp['name']} ({emp['email']})")
    
    # Test ticket creation
    print("\n4. Creating tickets...")
    tomorrow = date.today() + timedelta(days=1)
    day_after = date.today() + timedelta(days=2)
    
    tickets_data = [
        {
            "title": "Server Maintenance",
            "description": "Routine server maintenance and updates",
            "scheduled_date": str(tomorrow),
            "scheduled_time": "14:00:00",
            "duration_minutes": 120,
            "location": "Data Center A",
            "priority": 3
        },
        {
            "title": "Database Backup",
            "description": "Weekly database backup procedure",
            "scheduled_date": str(day_after),
            "scheduled_time": "02:00:00",
            "duration_minutes": 60,
            "location": "Data Center B",
            "priority": 2
        }
    ]
    
    created_tickets = []
    for ticket_data in tickets_data:
        response = requests.post(f"{BASE_URL}/tickets/", json=ticket_data)
        print(f"Created ticket: {response.status_code} - {response.json()['title']}")
        created_tickets.append(response.json())
    
    # Test getting all tickets
    print("\n5. Getting all tickets...")
    response = requests.get(f"{BASE_URL}/tickets/")
    tickets = response.json()
    print(f"Total tickets: {tickets['total']}")
    for ticket in tickets['tickets']:
        print(f"  - {ticket['title']} ({ticket['status']}) - {ticket['scheduled_date']} {ticket['scheduled_time']}")
    
    # Test assignment creation
    print("\n6. Creating assignments...")
    assignments_data = [
        {
            "ticket_id": created_tickets[0]["id"],
            "employee_id": created_employees[0]["id"],
            "notes": "Primary technician for server maintenance"
        },
        {
            "ticket_id": created_tickets[1]["id"],
            "employee_id": created_employees[1]["id"],
            "notes": "Backup specialist"
        }
    ]
    
    created_assignments = []
    for assignment_data in assignments_data:
        response = requests.post(f"{BASE_URL}/assignments/", json=assignment_data)
        print(f"Created assignment: {response.status_code} - Ticket {assignment_data['ticket_id']} -> Employee {assignment_data['employee_id']}")
        created_assignments.append(response.json())
    
    # Test getting all assignments
    print("\n7. Getting all assignments...")
    response = requests.get(f"{BASE_URL}/assignments/")
    assignments = response.json()
    print(f"Total assignments: {assignments['total']}")
    for assignment in assignments['assignments']:
        print(f"  - {assignment['employee']['name']} assigned to '{assignment['ticket']['title']}'")
    
    # Test assignment cancellation
    print("\n8. Cancelling an assignment...")
    if created_assignments:
        assignment_id = created_assignments[0]["id"]
        response = requests.patch(f"{BASE_URL}/assignments/{assignment_id}/cancel")
        print(f"Cancelled assignment: {response.status_code}")
        if response.status_code == 200:
            cancelled = response.json()
            print(f"  Assignment status: {cancelled['status']}")
    
    # Test ticket status after cancellation
    print("\n9. Checking ticket status after cancellation...")
    response = requests.get(f"{BASE_URL}/tickets/")
    tickets = response.json()
    for ticket in tickets['tickets']:
        print(f"  - {ticket['title']}: {ticket['status']}")
    
    print("\n✅ API testing completed!")
    print("=" * 50)
    print("🌐 Access the API documentation at:")
    print("  - Swagger UI: http://localhost:8000/docs")
    print("  - ReDoc: http://localhost:8000/redoc")

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the API server.")
        print("Make sure the FastAPI server is running on http://localhost:8000")
        print("Run: python main.py")
    except Exception as e:
        print(f"❌ Error: {str(e)}")