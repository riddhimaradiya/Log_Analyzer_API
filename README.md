# Machine Task — Log Analyzer API

## Description

Log Analyzer API is a Django REST Framework application that allows users to upload log files and analyze their contents through REST APIs.

The application processes log files line by line and provides:

* Log file summary
* Log level statistics
* Service-wise analytics
* Top users
* Complete report
* Hourly statistics
* Server error count
* File management APIs

The application is designed to efficiently process large log files without loading the entire file into memory.

---

## Features

* Upload `.log` files
* Process files line by line
* Detect valid and invalid log lines
* Generate log summary
* Count log levels (INFO, DEBUG, ERROR, WARN)
* Generate service statistics
* Calculate average response duration
* Find top users
* Generate complete report
* Calculate hourly traffic
* Find busiest hour
* Count server errors (`status >= 500`)
* List uploaded files
* Delete uploaded files
* Handle invalid requests and missing files

---

## Technologies Used

* Python
* Django
* Django REST Framework
* SQLite
* Postman
* Git
* GitHub

---

## Project Structure

```text
log-analyzer-api/
│
├── manage.py
├── requirements.txt
├── README.md
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── logs/
│   ├── views.py
│   ├── urls.py
│   ├── parser.py
│   ├── serializers.py
│   └── ...
│
├── uploads/
│
└── db.sqlite3
```

---

## Installation

### Clone Repository

```bash
git clone <your-github-repository-url>
cd log-analyzer-api
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

Linux / Mac:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Migrations

```bash
python manage.py migrate
```

### Start Server

```bash
python manage.py runserver
```

Server:

```text
http://127.0.0.1:8000/
```

---

## API Endpoints

| Method | Endpoint                                | Description         |
| ------ | --------------------------------------- | ------------------- |
| GET    | `/api/health`                           | Check API health    |
| POST   | `/api/logs`                             | Upload log file     |
| GET    | `/api/logs`                             | List uploaded files |
| DELETE | `/api/logs/<file_id>`                   | Delete log file     |
| GET    | `/api/logs/<file_id>/summary`           | Log summary         |
| GET    | `/api/logs/<file_id>/levels`            | Log levels          |
| GET    | `/api/logs/<file_id>/services`          | Service statistics  |
| GET    | `/api/logs/<file_id>/users/top?limit=5` | Top users           |
| GET    | `/api/logs/<file_id>/report`            | Complete report     |
| GET    | `/api/logs/<file_id>/hourly`            | Hourly statistics   |

---

## Upload Log File

### Endpoint

```text
POST /api/logs
```

### Request

Use `multipart/form-data`

```text
file = sample.log
```

### Example Response

```json
{
    "message": "file uploaded successfully",
    "file_id": "sample.log"
}
```

---

## Summary API

### Endpoint

```text
GET /api/logs/sample.log/summary
```

### Example Response

```json
{
    "file_id": "sample.log",
    "total_lines": 64,
    "valid_lines": 59,
    "bad_lines": 5
}
```

---

## Levels API

### Endpoint

```text
GET /api/logs/sample.log/levels
```

### Example Response

```json
{
    "counts": {
        "INFO": 35,
        "DEBUG": 10,
        "ERROR": 7,
        "WARN": 7
    },
    "total": 59
}
```

---

## Services API

### Endpoint

```text
GET /api/logs/sample.log/services
```

### Example Response

```json
{
    "services": [
        {
            "service": "payment-service",
            "count": 23,
            "error_count": 6,
            "avg_duration_ms": 1152.43
        },
        {
            "service": "auth-service",
            "count": 17,
            "error_count": 0,
            "avg_duration_ms": 90.18
        }
    ]
}
```

---

## Top Users API

### Endpoint

```text
GET /api/logs/sample.log/users/top?limit=5
```

### Example Response

```json
{
    "limit": 5,
    "users": [
        {
            "user": "2044",
            "count": 10
        },
        {
            "user": "8821",
            "count": 7
        }
    ]
}
```

---

## Hourly Statistics API

### Endpoint

```text
GET /api/logs/sample.log/hourly
```

### Example Response

```json
{
    "busiest_hour": "2026-08-04 10:00",
    "count": 34,
    "hours": {
        "2026-08-04 09:00": 25,
        "2026-08-04 10:00": 34
    }
}
```

---

## Log Format

Valid log format:

```text
YYYY-MM-DD HH:MM:SS LEVEL [service] user=USER_ID action=ACTION status=STATUS duration_ms=DURATION
```

Example:

```text
2026-08-04 09:41:12 INFO [boards-service] user=5510 action=fetch status=204 duration_ms=17
```

Invalid lines are ignored during analysis.

---

## Processing Approach

The application processes log files line by line instead of loading the complete file into memory.

Processing flow:

```text
Log File
   ↓
Read One Line
   ↓
Parse Line
   ↓
Validate
   ↓
Analyze
   ↓
Read Next Line
```

This approach makes the application efficient for handling large log files.

---

## Error Handling

The API handles:

* Missing files
* Invalid log lines
* Invalid parameters
* Incorrect requests
* File not found errors

HTTP status codes:

* `200 OK`
* `400 Bad Request`
* `404 Not Found`

---

## Testing

The APIs were tested using Postman.

Expected values using `sample.log`:

* Total lines: 64
* Valid lines: 59
* Bad lines: 5
* INFO: 35
* DEBUG: 10
* ERROR: 7
* WARN: 7
* Busiest hour: `2026-08-04 10:00`
* Busiest hour count: `34`
* Server error count (`status >= 500`): `7`

---
