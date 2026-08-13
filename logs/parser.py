from datetime import datetime

VALID_LEVELS = {"INFO", "DEBUG", "WARN", "ERROR"}

def parse_log_line(line):
    try:
        parts = line.split()

        if len(parts) != 8:
            return None

        timestamp = parts[0] + " " + parts[1]
        level = parts[2]
        service = parts[3].strip("[]")

        if level not in VALID_LEVELS:
            return None

        if not parts[4].startswith("user="):
            return None

        if not parts[5].startswith("action="):
            return None

        if not parts[6].startswith("status="):
            return None

        if not parts[7].startswith("duration_ms="):
            return None

        user = parts[4].split("=", 1)[1]
        action = parts[5].split("=", 1)[1]
        status = int(parts[6].split("=", 1)[1])
        duration_ms = int(parts[7].split("=", 1)[1])

        return {
            "timestamp": timestamp,
            "level": level,
            "service": service,
            "user": user,
            "action": action,
            "status": status,
            "duration_ms": duration_ms
        }

    except (IndexError, ValueError):
        return None

def get_summary(file_path):
    total_lines = 0
    valid_lines = 0
    bad_lines = 0

    with open(file_path, "r") as file:
        for line in file:
            total_lines += 1

            parsed = parse_log_line(line.strip())

            if parsed is None:
                bad_lines += 1
            else:
                valid_lines += 1

    return {
        "total_lines": total_lines,
        "valid_lines": valid_lines,
        "bad_lines": bad_lines
    }

def get_level_counts(file_path):
    counts = {
        "INFO": 0,
        "DEBUG": 0,
        "ERROR": 0,
        "WARN": 0
    }
    total = 0

    with open(file_path, "r") as file:
        for line in file:
            parsed = parse_log_line(line.strip())
            if parsed is None:
                continue
            level = parsed["level"]
            counts[level] += 1
            total += 1

    sorted_counts = dict(
        sorted(
            counts.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )
    return{
        "counts" : sorted_counts,
        "total" : total 
    }


def get_services(file_path):
    services = {}

    with open(file_path,"r") as file:
        for line in file:
            parsed = parse_log_line(line.strip())
            if parsed is None:
                continue
            service = parsed["service"]
            if service not in services:
                services[service] = {
                    "count":0,
                    "error_count":0,
                    "total_duration":0
                }
            services[service]["count"] += 1
            if parsed["level"] == "ERROR":
                services[service]["error_count"] +=1
            services[service]["total_duration"] += parsed["duration_ms"]
    result = []

    for service, data in services.items():
        average = data["total_duration"] / data["count"]
        result.append({
            "service" : service,
            "count" : data["count"],
            "error_count":data["error_count"],
            "avg_duration_ms" : round(average, 2)
        })

    result.sort(
        key=lambda item: item["count"],

        reverse=True
    )
    
    return result

def get_top_users(file_path, limit):
    users = {}
    with open(file_path,"r") as file:
        for line in file:
            parsed = parse_log_line(line.strip())
            if parsed is None:
                continue
            user = parsed["user"]
            if user not in users:
                users[user] = 0 
            users[user] += 1
    user_list = []
    for user, count in users.items():
        user_list.append({
            "user": user,
            "count":count
        })
    user_list.sort(
        key=lambda item: item["count"],
        reverse=True
    )
    return user_list[:limit]


def analyze_log_file(file_path):
    total_lines = 0
    valid_lines = 0
    bad_lines = 0

    level_counts = {
        "INFO":0,
        "DEBUG":0,
        "ERROR": 0,
        "WARN": 0
    }
    services = {}
    users = {}
    with open(file_path,"r") as file:
        for line in file:
            total_lines += 1
            parsed = parse_log_line(line.strip())
            if parsed is None:
                bad_lines += 1
                continue
            valid_lines +=1

            # level
            level = parsed["level"]
            level_counts[level] += 1

            # Service
            service = parsed["service"]
            duration = parsed["duration_ms"]
            if service not in services:
                services[service] = {
                    "count": 0,
                    "error_count": 0,
                    "total_duration": 0
                }
            services[service]["count"] += 1
            if level == "ERROR":
                services[service]["error_count"] += 1
            services[service]["total_duration"] += duration

            # user
            user = parsed["user"]
            if user not in users:
                users[user] = 0
            users[user] +=1

    # Prepare services
    service_list = []
    for service, data in services.items():
        average_duration = (data["total_duration"]/data["count"]) 
        service_list.append({
            "service" : service,
            "count" : data["count"],
            "error_count" : data["error_count"],
            "avg_duration_ms" : round(average_duration,2)
        })
    service_list.sort(
        key=lambda item: item["count"],
        reverse=True
    )

    # Prepare top users
    user_list = []
    for user, count in users.items():
        user_list.append({"user" : user, "count" : count})
    user_list.sort(
        key=lambda item: item["count"],
        reverse=True
    )

    top_users = user_list[:5]

    return {
        "summary": {
            "total_lines": total_lines,
            "valid_lines": valid_lines,
            "bad_lines": bad_lines
        },
        "levels": level_counts,
        "services": service_list,
        "top_users": top_users
    }

def get_hourly_stats(file_path):
    hours = {}
    with open(file_path, "r") as file:
        for line in file:
            parsed = parse_log_line(line.strip())
            if parsed is None:
                continue

            timestamp = datetime.strptime(
                parsed["timestamp"],
                "%Y-%m-%d %H:%M:%S"
            )
            hour = timestamp.replace(minute=0,second=0)
            hour_key = hour.strftime("%Y-%m-%d %H:%M")
            if hour_key not in hours:
                hours[hour_key] = 0
            hours[hour_key] +=1
            
    if not hours:
        return {
            "busiest_hour": None,
            "count": 0,
            "hours": {}
        }
    busiest_hour = max(hours,key=hours.get)
    return {
        "busiest_hour": busiest_hour,
        "count": hours[busiest_hour],
        "hours": hours
    }

def get_server_error_count(file_path):
    count = 0
    with open(file_path, "r") as file:
        for line in file:
            parsed = parse_log_line(line.strip())
            if parsed is None:
                continue
            if parsed["status"] >=500:
                count += 1
    return count