# Testing Documentation

## Overview

This project includes a comprehensive test suite with **90.48% code coverage**, exceeding the minimum requirement of 70%. The test suite uses `pytest` as the testing framework with additional plugins for async support, coverage reporting, and HTTP client testing.

## Test Structure

```
tests/
├── __init__.py              # Test package initialization
├── conftest.py              # Shared fixtures and pytest configuration
├── test_database.py         # Unit tests for database service
├── test_schemas.py          # Unit tests for Pydantic models
├── test_employees_routes.py # Integration tests for employee API
├── test_tickets_routes.py   # Integration tests for ticket API
├── test_assignments_routes.py # Integration tests for assignment API
└── test_main.py            # Tests for main application and health checks
```

## Test Coverage

The test suite includes **136 tests** covering:

- **Unit Tests** (62 tests)
  - Database CRUD operations
  - Pydantic model validation
  - Business logic edge cases
  
- **Integration Tests** (74 tests)
  - API endpoints for all resources
  - Request/response validation
  - Error handling and status codes
  - Authentication and authorization flows

### Coverage by Module

| Module | Coverage |
|--------|----------|
| `services/database.py` | 100.00% |
| `main.py` | 100.00% |
| `models/schemas.py` | 99.05% |
| `api/routes/employees.py` | 80.77% |
| `api/routes/tickets.py` | 80.26% |
| `api/routes/assignments.py` | 79.12% |
| **TOTAL** | **90.48%** |

## Running Tests

### Prerequisites

Ensure you have installed all dependencies:

```powershell
# Activate virtual environment
.venv\Scripts\activate

# Install dependencies (including test libraries)
pip install -r requirements.txt
```

### Run All Tests

```powershell
pytest
```

### Run Tests with Verbose Output

```powershell
pytest -v
```

### Run Specific Test File

```powershell
pytest tests/test_database.py
pytest tests/test_employees_routes.py
```

### Run Specific Test Class or Function

```powershell
# Run specific test class
pytest tests/test_database.py::TestEmployeeOperations

# Run specific test function
pytest tests/test_database.py::TestEmployeeOperations::test_create_employee
```

### Run Tests with Coverage Report

```powershell
# Run with coverage (already configured in pytest.ini)
pytest

# Generate HTML coverage report
pytest --cov-report=html

# Open HTML coverage report
start htmlcov/index.html
```

### Run Tests by Markers

```powershell
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

## Test Configuration

### pytest.ini

The `pytest.ini` file contains pytest configuration:
- Test discovery patterns
- Coverage settings
- Output formatting
- Custom markers

### .coveragerc

The `.coveragerc` file configures coverage reporting:
- Source code to measure
- Files to exclude (tests, virtual environments)
- Coverage thresholds (minimum 70%)
- Report formatting

## Writing New Tests

### Example Unit Test

```python
def test_create_employee(test_db: DatabaseService, sample_employee_data: dict):
    """Test creating a new employee"""
    employee_data = EmployeeCreate(**sample_employee_data)
    employee = test_db.create_employee(employee_data)
    
    assert employee.id == 1
    assert employee.name == sample_employee_data["name"]
    assert employee.email == sample_employee_data["email"]
```

### Example Integration Test

```python
def test_create_employee_success(client: TestClient):
    """Test successful employee creation via API"""
    employee_data = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "department": "IT",
        "position": "Developer"
    }
    
    response = client.post("/api/v1/employees/", json=employee_data)
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == employee_data["name"]
    assert "id" in data
```

## Continuous Integration

The test suite is designed to run in CI/CD pipelines. Example GitHub Actions workflow:

```yaml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.13'
      - run: pip install -r requirements.txt
      - run: pytest
```

## Best Practices

1. **Isolation**: Each test should be independent and not rely on other tests
2. **Fixtures**: Use fixtures from `conftest.py` for common setup
3. **Clear Names**: Test names should clearly describe what they test
4. **Arrange-Act-Assert**: Follow the AAA pattern in tests
5. **Edge Cases**: Test both happy paths and error conditions
6. **Documentation**: Add docstrings to explain complex test scenarios

## Common Issues

### Database State

Tests automatically reset the database state using fixtures in `conftest.py`. Each test gets a clean database instance.

### Async Tests

The project uses `pytest-asyncio` to handle async tests automatically. No special configuration needed.

### Import Errors

If you see import errors, ensure:
1. Virtual environment is activated
2. All dependencies are installed
3. You're running pytest from the project root directory

## Additional Commands

### Stop on First Failure

```powershell
pytest -x
```

### Show Local Variables on Failure

```powershell
pytest -l
```

### Run Tests in Parallel (requires pytest-xdist)

```powershell
pip install pytest-xdist
pytest -n auto
```

### Generate XML Coverage Report (for CI tools)

```powershell
pytest --cov-report=xml
```

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Pytest-Asyncio](https://pytest-asyncio.readthedocs.io/)
- [Coverage.py](https://coverage.readthedocs.io/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
