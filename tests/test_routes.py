
import pytest
import mysql.connector

from unittest.mock import patch, MagicMock
from datetime import datetime

from run import app


# --------------------------------------------------
# Test Fixture
# --------------------------------------------------

@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


# --------------------------------------------------
# Helper Function: Create Mock Database Connection
# --------------------------------------------------

def create_mock_connection(
    total_records=2,
    logs=None,
    statistics=None,
    errors=None
):
    fake_connection = MagicMock()
    fake_cursor = MagicMock()

    fake_connection.cursor.return_value = fake_cursor

    fake_cursor.fetchone.return_value = {
        "total_records": total_records
    }

    fake_cursor.fetchall.return_value = logs if logs is not None else []

    if statistics is not None:
        fake_cursor.fetchall.return_value = statistics

    if errors is not None:
        fake_cursor.fetchall.return_value = errors

    return fake_connection, fake_cursor


# --------------------------------------------------
# 1. Test API Health
# --------------------------------------------------

def test_home_test_api(client):
    response = client.get("/api/test")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["message"] == "SmartLog API is working!"


# --------------------------------------------------
# 2. Invalid Log Level
# --------------------------------------------------

def test_invalid_log_level(client):
    with patch("app.routes.get_db_connection") as mock_db:
        response = client.get("/api/logs?level=INVALID")

    assert response.status_code == 400
    assert response.get_json()["status"] == "error"


# --------------------------------------------------
# 3. Invalid Page
# --------------------------------------------------

def test_invalid_page(client):
    with patch("app.routes.get_db_connection") as mock_db:
        response = client.get("/api/logs?page=0")

    assert response.status_code == 400
    assert response.get_json()["status"] == "error"


# --------------------------------------------------
# 4. Get All Logs
# --------------------------------------------------

def test_get_all_logs(client):
    logs = [
        {
            "id": 1,
            "log_timestamp": datetime(2026, 12, 10, 10, 0, 0),
            "log_level": "INFO",
            "message": "Application started",
            "source_file": "application.log"
        },
        {
            "id": 2,
            "log_timestamp": datetime(2026, 12, 10, 10, 5, 0),
            "log_level": "ERROR",
            "message": "Database connection failed",
            "source_file": "application.log"
        }
    ]

    connection, cursor = create_mock_connection(
        total_records=2,
        logs=logs
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["total"] == 2
    assert len(data["logs"]) == 2
    assert data["logs"][0]["log_level"] == "INFO"
    assert data["logs"][1]["log_level"] == "ERROR"

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# --------------------------------------------------
# 5. Log Statistics
# --------------------------------------------------

def test_log_statistics(client):
    connection, cursor = create_mock_connection(
        statistics=[
            ("INFO", 5),
            ("WARNING", 2),
            ("ERROR", 3)
        ]
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs/stats")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["statistics"]["INFO"] == 5
    assert data["statistics"]["WARNING"] == 2
    assert data["statistics"]["ERROR"] == 3
    assert data["total_logs"] == 10

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# --------------------------------------------------
# 6. Frequent Errors
# --------------------------------------------------

def test_frequent_errors(client):
    connection, cursor = create_mock_connection(
        errors=[
            {
                "message": "Database connection failed",
                "occurrences": 2
            },
            {
                "message": "Failed to process request",
                "occurrences": 1
            }
        ]
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs/errors")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["total_error_types"] == 2
    assert len(data["errors"]) == 2
    assert data["errors"][0]["occurrences"] == 2

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# --------------------------------------------------
# 7. Pagination Metadata
# --------------------------------------------------

def test_pagination_metadata(client):
    logs = [
        {
            "id": i,
            "log_timestamp": datetime(2026, 12, 10, 10, i, 0),
            "log_level": "INFO",
            "message": f"Test log {i}",
            "source_file": "application.log"
        }
        for i in range(1, 6)
    ]

    connection, cursor = create_mock_connection(
        total_records=12,
        logs=logs
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs?page=1&per_page=5")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["total"] == 12
    assert data["page"] == 1
    assert data["per_page"] == 5
    assert len(data["logs"]) == 5

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# --------------------------------------------------
# 8. Invalid Page Text
# --------------------------------------------------

def test_invalid_page_text(client):
    with patch("app.routes.get_db_connection") as mock_db:
        response = client.get("/api/logs?page=abc")

    assert response.status_code == 400
    assert response.get_json()["status"] == "error"


# --------------------------------------------------
# 9. Invalid Per Page
# --------------------------------------------------

def test_invalid_per_page(client):
    with patch("app.routes.get_db_connection") as mock_db:
        response = client.get("/api/logs?per_page=xyz")

    assert response.status_code == 400
    assert response.get_json()["status"] == "error"


# --------------------------------------------------
# 10. Per Page Exceeds Limit
# --------------------------------------------------

def test_per_page_exceeds_limit(client):
    with patch("app.routes.get_db_connection") as mock_db:
        response = client.get("/api/logs?per_page=101")

    assert response.status_code == 400
    assert response.get_json()["status"] == "error"


# --------------------------------------------------
# 11. Out of Range Page
# --------------------------------------------------

def test_out_of_range_page(client):
    connection, cursor = create_mock_connection(
        total_records=10,
        logs=[]
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs?page=999")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["total"] == 10
    assert data["page"] == 999
    assert data["logs"] == []

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# --------------------------------------------------
# 12. Filter Logs By ERROR Level
# --------------------------------------------------

def test_filter_logs_by_error_level(client):
    logs = [
        {
            "id": 1,
            "log_timestamp": datetime(2026, 12, 10, 10, 0, 0),
            "log_level": "ERROR",
            "message": "Database connection failed",
            "source_file": "application.log"
        },
        {
            "id": 2,
            "log_timestamp": datetime(2026, 12, 10, 10, 5, 0),
            "log_level": "ERROR",
            "message": "Failed to process request",
            "source_file": "application.log"
        }
    ]

    connection, cursor = create_mock_connection(
        total_records=2,
        logs=logs
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs?level=ERROR")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["total"] == 2

    for log in data["logs"]:
        assert log["log_level"] == "ERROR"

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# --------------------------------------------------
# 13. Pagination Returns Different Records
# --------------------------------------------------

def test_pagination_returns_different_records(client):

    def create_page_connection(record_id):
        logs = [
            {
                "id": record_id,
                "log_timestamp": datetime(2026, 12, 10, 10, 0, 0),
                "log_level": "INFO",
                "message": f"Test log {record_id}",
                "source_file": "application.log"
            }
        ]

        return create_mock_connection(
            total_records=10,
            logs=logs
        )

    page1_connection, page1_cursor = create_page_connection(1)
    page2_connection, page2_cursor = create_page_connection(6)

    with patch(
        "app.routes.get_db_connection",
        side_effect=[page1_connection, page2_connection]
    ):
        page1_response = client.get("/api/logs?page=1&per_page=5")
        page2_response = client.get("/api/logs?page=2&per_page=5")

    assert page1_response.status_code == 200
    assert page2_response.status_code == 200

    page1 = page1_response.get_json()
    page2 = page2_response.get_json()

    ids_page1 = {log["id"] for log in page1["logs"]}
    ids_page2 = {log["id"] for log in page2["logs"]}

    assert ids_page1.isdisjoint(ids_page2)

    page1_cursor.close.assert_called_once()
    page1_connection.close.assert_called_once()

    page2_cursor.close.assert_called_once()
    page2_connection.close.assert_called_once()


# --------------------------------------------------
# 14. Mock Database Success
# --------------------------------------------------

def test_get_logs_with_mock_database(client):
    logs = [
        {
            "id": 1,
            "log_timestamp": datetime(2026, 12, 10, 10, 0, 0),
            "log_level": "INFO",
            "message": "Test log 1",
            "source_file": "application.log"
        },
        {
            "id": 2,
            "log_timestamp": datetime(2026, 12, 10, 10, 5, 0),
            "log_level": "ERROR",
            "message": "Test log 2",
            "source_file": "application.log"
        }
    ]

    connection, cursor = create_mock_connection(
        total_records=2,
        logs=logs
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs")

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 2
    assert len(data["logs"]) == 2

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# --------------------------------------------------
# 15. Database Connection Failure
# --------------------------------------------------

def test_database_connection_failure(client):
    with patch(
        "app.routes.get_db_connection",
        side_effect=mysql.connector.Error("Connection failed")
    ):
        response = client.get("/api/logs")

    assert response.status_code == 500

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "Database connection or query failed."


# --------------------------------------------------
# 16. Database Query Failure
# --------------------------------------------------

def test_database_query_failure(client):
    connection, cursor = create_mock_connection()

    cursor.execute.side_effect = mysql.connector.Error(
        "Query execution failed"
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs")

    assert response.status_code == 500

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "Database connection or query failed."

    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# --------------------------------------------------
# 17. Database Connection: Missing Password
# --------------------------------------------------

def test_database_missing_password(monkeypatch):
    from app.database import get_db_connection

    monkeypatch.delenv("SMARTLOG_DB_PASSWORD", raising=False)

    with pytest.raises(
        ValueError,
        match="Database password is not configured."
    ):
        get_db_connection()


# --------------------------------------------------
# 18. Database Connection: Successful Connection
# --------------------------------------------------

def test_database_connection_success(monkeypatch):
    from app.database import get_db_connection

    fake_connection = MagicMock()

    monkeypatch.setenv("SMARTLOG_DB_PASSWORD", "test_password")

    with patch(
        "app.database.mysql.connector.connect",
        return_value=fake_connection
    ) as mock_connect:

        connection = get_db_connection()

    assert connection is fake_connection

    mock_connect.assert_called_once_with(
        host="localhost",
        user="smartlog_user",
        password="test_password",
        database="smartlog_db"
    )


# --------------------------------------------------
# 19. Database Connection: MySQL Failure
# --------------------------------------------------

def test_database_connection_mysql_failure(monkeypatch):
    from app.database import get_db_connection

    monkeypatch.setenv("SMARTLOG_DB_PASSWORD", "test_password")

    with patch(
        "app.database.mysql.connector.connect",
        side_effect=mysql.connector.Error("Connection failed")
    ):
        with pytest.raises(mysql.connector.Error):
            get_db_connection()



# --------------------------------------------------
# 20. Cursor Cleanup Failure
# --------------------------------------------------

def test_cursor_close_failure(client):
    connection, cursor = create_mock_connection(
        total_records=0,
        logs=[]
    )

    cursor.close.side_effect = mysql.connector.Error(
        "Cursor close failed"
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs")

    assert response.status_code == 200
    assert response.get_json()["status"] == "success"

    cursor.close.assert_called_once()
    connection.close.assert_called_once()



# --------------------------------------------------
# 21. Database Connection Cleanup Failure
# --------------------------------------------------

def test_connection_close_failure(client):
    connection, cursor = create_mock_connection(
        total_records=0,
        logs=[]
    )

    connection.close.side_effect = mysql.connector.Error(
        "Connection close failed"
    )

    with patch(
        "app.routes.get_db_connection",
        return_value=connection
    ):
        response = client.get("/api/logs")

    assert response.status_code == 200
    assert response.get_json()["status"] == "success"

    cursor.close.assert_called_once()
    connection.close.assert_called_once()



# --------------------------------------------------
# 22. Unexpected Application Error
# --------------------------------------------------

def test_unexpected_application_error(client):
    with patch(
        "app.routes.get_db_connection",
        side_effect=RuntimeError("Unexpected failure")
    ):
        response = client.get("/api/logs")

    assert response.status_code == 500

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "An unexpected server error occurred."



# --------------------------------------------------
# 23. Statistics Database Failure
# --------------------------------------------------

def test_statistics_database_failure(client):
    with patch(
        "app.routes.get_db_connection",
        side_effect=mysql.connector.Error("Statistics DB failure")
    ):
        response = client.get("/api/logs/stats")

    assert response.status_code == 500

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "Database connection or query failed."


# --------------------------------------------------
# 24. Statistics Unexpected Error
# --------------------------------------------------

def test_statistics_unexpected_error(client):
    with patch(
        "app.routes.get_db_connection",
        side_effect=RuntimeError("Unexpected statistics failure")
    ):
        response = client.get("/api/logs/stats")

    assert response.status_code == 500

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "An unexpected server error occurred."



# --------------------------------------------------
# 25. Frequent Errors Database Failure
# --------------------------------------------------

def test_frequent_errors_database_failure(client):
    with patch(
        "app.routes.get_db_connection",
        side_effect=mysql.connector.Error("Errors DB failure")
    ):
        response = client.get("/api/logs/errors")

    assert response.status_code == 500

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "Database connection or query failed."


# --------------------------------------------------
# 26. Frequent Errors Unexpected Error
# --------------------------------------------------

def test_frequent_errors_unexpected_error(client):
    with patch(
        "app.routes.get_db_connection",
        side_effect=RuntimeError("Unexpected errors failure")
    ):
        response = client.get("/api/logs/errors")

    assert response.status_code == 500

    data = response.get_json()

    assert data["status"] == "error"
    assert data["message"] == "An unexpected server error occurred."
