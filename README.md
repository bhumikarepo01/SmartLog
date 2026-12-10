# SmartLog - Automated Log Analysis and Monitoring System

SmartLog is a Python-based log analysis and monitoring system that reads application log files, identifies log levels, stores records in MySQL, prevents duplicate entries, and provides REST APIs for retrieving and analyzing logs.

## Features

- Reads and processes application log files.
- Identifies INFO, WARNING, and ERROR log levels.
- Validates log timestamps and skips malformed entries.
- Generates unique SHA-256 fingerprints to prevent duplicate database records.
- Stores log records in MySQL.
- Generates JSON reports with log statistics and frequent errors.
- Provides REST APIs using Flask.
- Supports pagination and log-level filtering.
- Handles database errors safely.
- Includes automated API tests with pytest.
- Measures test coverage using pytest-cov.

## Technology Stack

- **Language:** Python
- **Backend:** Flask
- **Database:** MySQL
- **Testing:** pytest, pytest-cov
- **Database Connector:** mysql-connector-python
- **Version Control:** Git and GitHub

## Project Structure

```text
SmartLog/
│
├── app/
│   ├── __init__.py
│   ├── database.py
│   └── routes.py
│
├── logs/
│   ├── application.log
│   └── smartlog_report.json
│
├── tests/
│   └── test_routes.py
│
├── .gitignore
├── db_connection.py
├── log_analyzer.py
├── log_analyzer_oop.py
├── log_reader.py
├── requirements.txt
├── requirements-dev.txt
├── run.py
└── README.md
```

## Prerequisites

- Python 3.14 or compatible Python version
- MySQL Server 8.0 or compatible version
- pip

## Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd SmartLog
```

### 2. Install dependencies

For application use:

```bash
python -m pip install -r requirements.txt
```

For development and testing:

```bash
python -m pip install -r requirements-dev.txt
```

### 3. Configure MySQL

Create a MySQL database named:

```sql
CREATE DATABASE smartlog_db;
```

Create a dedicated database user and grant the required permissions on the `log_entries` table.

The application expects the following MySQL configuration:

- Host: localhost
- Database: smartlog_db
- Username: smartlog_user
- Password: supplied through an environment variable

The `log_entries` table must be created before using the application.

### 4. Configure the database password

In Windows PowerShell:

```powershell
$secure = Read-Host "Enter SmartLog database password" -AsSecureString
$env:SMARTLOG_DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
```

Do not hardcode database passwords in source code.

### 5. Run the application

```powershell
python run.py
```

The Flask application runs locally at:

```text
http://127.0.0.1:5000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/test` | API health check |
| GET | `/api/logs` | Retrieve logs |
| GET | `/api/logs/stats` | Get log-level statistics |
| GET | `/api/logs/errors` | Retrieve frequent errors |

### Example API requests

Retrieve logs:

```text
http://127.0.0.1:5000/api/logs
```

Filter by log level:

```text
http://127.0.0.1:5000/api/logs?level=ERROR
```

Pagination:

```text
http://127.0.0.1:5000/api/logs?page=2&per_page=5
```

Get statistics:

```text
http://127.0.0.1:5000/api/logs/stats
```

Get frequent errors:

```text
http://127.0.0.1:5000/api/logs/errors
```

## Running Tests

Run all API tests:

```powershell
python -m pytest tests/test_routes.py -v
```

Run tests with coverage:

```powershell
python -m pytest tests/test_routes.py --cov=app --cov-report=term-missing
```

## Current Testing Results

- Automated tests: 26 passed
- Overall application coverage: 94%

## Security Practices

- Database credentials are loaded through environment variables.
- A dedicated MySQL user is used instead of the root account.
- SQL queries use parameterized inputs where applicable.
- Invalid log levels and pagination parameters are rejected.
- Generic error messages prevent exposing database details.

## Future Improvements

- Add a web-based monitoring dashboard.
- Implement configurable log retention and archival.
- Add automated monitoring alerts.
- Introduce Docker-based deployment.
- Add CI/CD automation.

## Author

Developed as a Python development portfolio project.
