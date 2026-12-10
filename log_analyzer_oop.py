
import mysql.connector
from os.path import basename
import hashlib
from datetime import datetime
import json
import os

class LogAnalyzer:

    def __init__(self):

        # Initialize attributes
        self.log_counts = {
            "INFO": 0,
            "WARNING": 0,
            "ERROR": 0
        }

        self.error_counts = {}
        self.logs = []

    # Extract log information
    
    def analyze_log_line(self, line):

        line = line.strip()
        parts = line.split(maxsplit=3)

        if len(parts) < 4:
            return None

        timestamp = parts[0] + " " + parts[1]
        level = parts[2]
        message = parts[3]

        if level not in self.log_counts:
            return None

        # Validate timestamp format
        try:
            datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return None

        return {
            "timestamp": timestamp,
            "level": level,
            "message": message
        }


    def generate_fingerprint(self, log, source_file):

        unique_data = (
            log["timestamp"] + "|" +
            log["level"] + "|" +
            log["message"] + "|" +
            source_file
        )

        fingerprint = hashlib.sha256(
            unique_data.encode("utf-8")
        ).hexdigest()

        return fingerprint

    
   
    def generate_json_report(self):
        report = {
            "total_logs": len(self.logs),
            "log_levels": self.log_counts,
            "frequent_errors": []
        }

        for message, count in self.error_counts.items():
            report["frequent_errors"].append({
                "message": message,
                "occurrences": count
            })

        try:
            with open("logs/smartlog_report.json", "w") as file:
                json.dump(report, file, indent=4)

            print("\nJSON report generated successfully!")

        except OSError as error:
            print("JSON report error:", error)

    # Read and process log file
    def process_file(self, file_path):

        self.logs = []

        self.log_counts = {
            "INFO": 0,
            "WARNING": 0,
            "ERROR": 0
        }

        self.error_counts = {}

        try:
            with open(file_path, "r") as file:

                for line in file:

                    log = self.analyze_log_line(line)

                    if log:

                        self.logs.append(log)

                        level = log["level"]

                        # Count log levels
                        if level in self.log_counts:
                            self.log_counts[level] += 1

                        # Detect duplicate errors
                        if level == "ERROR":

                            message = log["message"]

                            if message in self.error_counts:
                                self.error_counts[message] += 1
                            else:
                                self.error_counts[message] = 1

            print("Log file processed successfully!")

        except FileNotFoundError:
            print("Error: Log file not found!")

        except PermissionError:
            print("Error: Permission denied!")

        except OSError as e:
            print("File system error:", e)

    
    
    def save_logs_to_database(self, file_path):
        connection = None
        cursor = None

        try:
            password = os.environ.get("SMARTLOG_DB_PASSWORD")

            if not password:
                print("Error: Database password is not configured.")
                return

            connection = mysql.connector.connect(
                host="localhost",
                user="smartlog_user",
                password=password,
                database="smartlog_db"
            )

            cursor = connection.cursor()

            source_file = basename(file_path)

            query = """
            INSERT IGNORE INTO log_entries
            (log_timestamp, log_level, message, source_file, log_fingerprint)
            VALUES (%s, %s, %s, %s, %s)
            """

            values = []

            for log in self.logs:
                fingerprint = self.generate_fingerprint(log, source_file)

                values.append((
                    log["timestamp"],
                    log["level"],
                    log["message"],
                    source_file,
                    fingerprint
                ))

            if not values:
                print("No valid logs to insert.")
                return

            cursor.executemany(query, values)

            inserted = cursor.rowcount
            skipped = len(values) - inserted

            connection.commit()

            print("\nDatabase insertion completed!")
            print("Inserted records:", inserted)
            print("Skipped existing records:", skipped)

        except mysql.connector.Error:
            if connection is not None:
                connection.rollback()

            print("Database error: Unable to save logs.")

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

    # Generate report using database records
    def generate_database_report(self):
        connection = None
        cursor = None

        try:
            password = os.environ.get("SMARTLOG_DB_PASSWORD")

            if not password:
                print("Error: Database password is not configured.")
                return

            connection = mysql.connector.connect(
                host="localhost",
                user="smartlog_user",
                password=password,
                database="smartlog_db"
            )

            cursor = connection.cursor()

            cursor.execute("""
                SELECT log_level, COUNT(*)
                FROM log_entries
                GROUP BY log_level
            """)

            results = cursor.fetchall()

            print("\n========== DATABASE REPORT ==========")

            total_logs = 0

            for level, count in results:
                print(level, "Logs:", count)
                total_logs += count

            print("Total Database Logs:", total_logs)
            print("=====================================")

        except mysql.connector.Error:
            print("Database report error: Unable to retrieve report.")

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


    # Generate analysis report
    def generate_report(self):

        print("\n========== SMARTLOG REPORT ==========")

        print("Total Logs:", len(self.logs))

        for level, count in self.log_counts.items():
            print(level, "Logs:", count)

        print("\n========== DUPLICATE ERRORS ==========")

        duplicate_found = False

        for message, count in self.error_counts.items():

            if count > 1:
                duplicate_found = True
                print("Error:", message)
                print("Occurrences:", count)

        if not duplicate_found:
            print("No duplicate errors found.")

        print("=====================================")



if __name__ == "__main__":

    analyzer = LogAnalyzer()

    analyzer.process_file("logs/application.log")

    analyzer.save_logs_to_database("logs/application.log")

    analyzer.generate_report()

    analyzer.generate_database_report()

    analyzer.generate_json_report()

