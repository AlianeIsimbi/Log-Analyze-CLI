import json 
import argparse
from datetime import datetime
import csv

parser = argparse.ArgumentParser()

parser.add_argument("-file", required=True)

parser.add_argument("--level")

parser.add_argument("--from", dest="from_time")

parser.add_argument("--to")

parser.add_argument("-export")

args = parser.parse_args()


# Reading the log file
with open(args.file, "r") as file:

    for line in file:
        print(line)

# Detecting the log format and extracting different fields
def parse_line(line):

    try:
        data = json.loads(line)

        timestamp = data["timestamp"]
        level = data["level"]
        message = data["message"]

        return timestamp, level, message

    except json.JSONDecodeError:

        parts = line.strip().split(" ", 3)

        timestamp = parts[0] + " " + parts[1]
        level = parts[2]
        message = parts[3]

        return timestamp, level, message
    
with open(args.file, "r") as file:

    for line in file:

        timestamp, level, message = parse_line(line)

        print("Timestamp:", timestamp)
        print("Level:", level)
        print("Message:", message)
        print("------")

# Count log levels
errors = 0
warnings = 0
info = 0

with open(args.file, "r") as file:

    for line in file:

        timestamp, level, message = parse_line(line)

        if level == "ERROR":
            errors += 1

        elif level == "WARNING":
            warnings += 1

        elif level == "INFO":
            info += 1

print("Errors:", errors)
print("Warnings:", warnings)
print("Info:", info)


# Find most common error
error_messages = {}

with open(args.file, "r") as file:

    for line in file:

        timestamp, level, message = parse_line(line)

        if level == "ERROR":

            if message not in error_messages:
                error_messages[message] = 0

            error_messages[message] += 1


most_common_error = max(
    error_messages,
    key=error_messages.get
)

print('Most frequent error:', most_common_error)

# Filter logs

from_filter = None
to_filter = None

if args.from_time:

    from_filter = datetime.strptime(
        args.from_time,
        "%Y-%m-%d %H:%M"
    )

if args.to:

    to_filter = datetime.strptime(
        args.to,
        "%Y-%m-%d %H:%M"
    )

print("Filtered logs:")

with open(args.file, "r") as file:

    for line in file:

        timestamp, level, message = parse_line(line)

        log_time = datetime.strptime(
            timestamp,
            "%Y-%m-%d %H:%M:%S"
        )

        # Filter by level
        if args.level:

            if level != args.level:
                continue

        # Filter by starting time
        if from_filter:

            if log_time < from_filter:
                continue

        # Filter by ending time
        if to_filter:

            if log_time > to_filter:
                continue

        print(timestamp, level, message)


# Export to CSV

total_logs = errors + warnings + info

if args.export:

    with open(args.export, "w", newline="") as csvfile:

        writer = csv.writer(csvfile)

        writer.writerow(["metric", "value"])

        writer.writerow(["total_logs", total_logs])

        writer.writerow(["errors", errors])

        writer.writerow(["warnings", warnings])

        writer.writerow(["info", info])

        writer.writerow([
            "most_common_error",
            most_common_error
        ])

    print("CSV export completed.")
