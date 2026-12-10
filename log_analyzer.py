
# SmartLog - Log Analysis Report

def analyze_log_line(line):

    line = line.strip()
    parts = line.split(maxsplit=3)

    if len(parts) < 4:
        return None

    timestamp = parts[0] + " " + parts[1]
    log_level = parts[2]
    message = parts[3]

    return {
        "timestamp": timestamp,
        "level": log_level,
        "message": message
    }


# Initialize log counters
log_counts = {
    "INFO": 0,
    "WARNING": 0,
    "ERROR": 0
}

# Store error message frequencies
error_counts = {}


# Read and analyze logs
with open("logs/application.log", "r") as file:

    for line in file:

        log = analyze_log_line(line)

        if log:

            level = log["level"]

            # Count log levels
            if level in log_counts:
                log_counts[level] += 1

            # Detect duplicate errors
            if level == "ERROR":

                message = log["message"]

                if message in error_counts:
                    error_counts[message] += 1
                else:
                    error_counts[message] = 1


# Generate analysis report
print("\n========== SMARTLOG REPORT ==========")

total_logs = sum(log_counts.values())

print("Total Logs:", total_logs)
print("INFO Logs:", log_counts["INFO"])
print("WARNING Logs:", log_counts["WARNING"])
print("ERROR Logs:", log_counts["ERROR"])

print("=====================================")


# Display duplicate errors
print("\n========== DUPLICATE ERRORS ==========")

for message, count in error_counts.items():

    if count > 1:
        print("Error:", message)
        print("Occurrences:", count)

print("======================================")
