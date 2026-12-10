from flask import Blueprint, jsonify, request


api = Blueprint("api", __name__)

@api.route("/api/test", methods=["GET"])
def test_api():
    return jsonify({
        "status": "success",
        "message": "SmartLog API is working!"
    })


from app.database import get_db_connection
import mysql.connector


@api.route("/api/logs", methods=["GET"])
def get_all_logs():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        level = request.args.get("level")

        if level:
            level = level.upper()

            allowed_levels = ["INFO", "WARNING", "ERROR"]

            if level not in allowed_levels:
                return jsonify({
                    "status": "error",
                    "message": "Invalid log level. Allowed values: INFO, WARNING, ERROR"
                }), 400

        page_value = request.args.get("page", "1")
        per_page_value = request.args.get("per_page", "5")

        if not page_value.isdigit() or not per_page_value.isdigit():
            return jsonify({
                "status": "error",
                "message": "Pagination parameters must be valid integers."
            }), 400

        page = int(page_value)
        per_page = int(per_page_value)

        if page < 1 or per_page < 1 or per_page > 100:
            return jsonify({
                "status": "error",
                "message": "Invalid pagination parameters."
            }), 400

        offset = (page - 1) * per_page

        # Count all matching records
        count_query = "SELECT COUNT(*) AS total_records FROM log_entries"
        params = ()

        if level:
            count_query += " WHERE log_level = %s"
            params = (level,)

        cursor.execute(count_query, params)
        total_records = cursor.fetchone()["total_records"]

        # Fetch paginated records
        query = """
        SELECT id, log_timestamp, log_level, message, source_file
        FROM log_entries
        """

        if level:
            query += " WHERE log_level = %s"

        query += " ORDER BY id LIMIT %s OFFSET %s"

        if level:
            cursor.execute(query, (level, per_page, offset))
        else:
            cursor.execute(query, (per_page, offset))

        logs = cursor.fetchall()

        for log in logs:
            log["log_timestamp"] = log["log_timestamp"].isoformat()

        return jsonify({
            "status": "success",
            "total": total_records,
            "page": page,
            "per_page": per_page,
            "logs": logs
        })

    except mysql.connector.Error:
        return jsonify({
            "status": "error",
            "message": "Database connection or query failed."
        }), 500

    except Exception:
        return jsonify({
            "status": "error",
            "message": "An unexpected server error occurred."
        }), 500

    finally:
        if cursor is not None:
            try:
                cursor.close()
            except mysql.connector.Error:
                pass

        if connection is not None:
            try:
                connection.close()
            except mysql.connector.Error:
                pass


@api.route("/api/logs/stats", methods=["GET"])
def get_log_statistics():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
        SELECT log_level, COUNT(*)
        FROM log_entries
        GROUP BY log_level
        """

        cursor.execute(query)
        results = cursor.fetchall()

        statistics = {
            "INFO": 0,
            "WARNING": 0,
            "ERROR": 0
        }

        for level, count in results:
            statistics[level] = count

        total_logs = sum(statistics.values())

        return jsonify({
            "status": "success",
            "statistics": statistics,
            "total_logs": total_logs
        })

    
    except mysql.connector.Error:
        return jsonify({
            "status": "error",
            "message": "Database connection or query failed."
        }), 500

    except Exception:
        return jsonify({
            "status": "error",
            "message": "An unexpected server error occurred."
        }), 500


    
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except mysql.connector.Error:
                pass

        if connection is not None:
            try:
                connection.close()
            except mysql.connector.Error:
                pass




@api.route("/api/logs/errors", methods=["GET"])
def get_frequent_errors():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
        SELECT message, COUNT(*) AS occurrences
        FROM log_entries
        WHERE log_level = 'ERROR'
        GROUP BY message
        ORDER BY occurrences DESC
        """

        cursor.execute(query)
        errors = cursor.fetchall()

        return jsonify({
            "status": "success",
            "total_error_types": len(errors),
            "errors": errors
        })

    
    except mysql.connector.Error:
        return jsonify({
            "status": "error",
            "message": "Database connection or query failed."
        }), 500

    except Exception:
        return jsonify({
            "status": "error",
            "message": "An unexpected server error occurred."
        }), 500


    
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except mysql.connector.Error:
                pass

        if connection is not None:
            try:
                connection.close()
            except mysql.connector.Error:
                pass


