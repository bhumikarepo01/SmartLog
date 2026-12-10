
# SmartLog - Log File Reader

# Open the log file in read mode
with open("logs/application.log", "r") as file:

    # Read all lines from the file
    logs = file.readlines()

# Display total number of log entries
print("Total Log Entries:", len(logs))

# Display each log entry
print("\n--- Application Logs ---")

for log in logs:
    print(log.strip())
