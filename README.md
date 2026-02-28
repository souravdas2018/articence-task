# Articence Task — Sales Order Management API

A Flask-based REST API for managing sales orders, backed by PostgreSQL, with asynchronous CSV file processing powered by Celery and Redis.

---

## Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Configuration](#configuration)
- [Getting Started](#getting-started)
- [API Endpoints](#api-endpoints)
- [CSV File Format](#csv-file-format)
- [Database Schema](#database-schema)
- [Logging](#logging)
- [Testing](#testing)

---

## Overview

This application provides a RESTful API to:
- Create individual sales orders via JSON payloads.
- Bulk-create sales orders by uploading a CSV file (processed asynchronously via Celery).
- Retrieve a specific sales order by its sales number.
- Retrieve a full report of all sales orders.

---

## Project Structure

```
articence-task/
├── README.md
├── .env.example                  # Environment variable template
├── .gitignore
├── requirements.txt              # Python dependencies
├── run.py                        # Flask application entry point
├── celery_worker.py              # Celery worker entry point
│
├── app/                          # Main application package
│   ├── __init__.py               # Application factory (create_app)
│   ├── config.py                 # Configuration class
│   ├── extensions.py             # Shared extensions (SQLAlchemy db instance)
│   │
│   ├── models/                   # ORM models
│   │   ├── __init__.py
│   │   └── sales_order.py        # SalesOrder model
│   │
│   ├── routes/                   # Flask Blueprints
│   │   ├── __init__.py
│   │   └── sales.py              # Sales endpoints
│   │
│   ├── tasks/                    # Celery async tasks
│   │   ├── __init__.py
│   │   └── file_tasks.py         # CSV file processing task
│   │
│   └── utils/                    # Shared utilities
│       ├── __init__.py
│       └── logger.py             # Logger setup utility
│
├── scripts/
│   └── generate_test_data.py     # Data generation & integration script
│
├── tests/
│   └── __init__.py               # Test package
│
├── logs/                         # Auto-created at runtime
└── uploads/                      # Uploaded CSV files (auto-created)
```

---

## Tech Stack

| Component       | Technology                  |
|-----------------|-----------------------------|
| Web Framework   | Flask 3.0                   |
| ORM / Database  | SQLAlchemy 2.0 + PostgreSQL |
| Async Tasks     | Celery 5.4                  |
| Message Broker  | Redis                       |
| File Handling   | Werkzeug                    |
| Logging         | Python `logging` module     |

---

## Prerequisites

- Python 3.9+
- PostgreSQL (with schema `articence` and table `sales_orders`)
- Redis

---

## Configuration

All settings are driven by the `.env` file — no hardcoded values anywhere in the codebase.

Copy the template and fill in your values:

```bash
copy .env.example .env
```

| Variable               | Description                              | Example                                          |
|------------------------|------------------------------------------|--------------------------------------------------|
| `DATABASE_URL`         | PostgreSQL connection string             | `postgresql://user:pass@localhost/dbname`        |
| `CELERY_BROKER_URL`    | Redis URL for the Celery message broker  | `redis://localhost:6380`                         |
| `CELERY_RESULT_BACKEND`| Redis URL for Celery result storage      | `redis://localhost:6380`                         |
| `FLASK_APP`            | Flask application entry point            | `run.py`                                         |
| `FLASK_ENV`            | Environment (`development`/`production`) | `development`                                    |
| `APP_HOST`             | Host the Flask server binds to           | `localhost`                                      |
| `APP_PORT`             | Port the Flask server listens on         | `8002`                                           |

---

## Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
copy .env.example .env
# Edit .env — see the Configuration section for all variables
```

### 3. Start Redis

```bash
# Windows
redis-server.exe --port 6380
```

### 4. Start the Celery worker

```bash
# Windows (use -P solo to avoid multiprocessing issues)
celery -A celery_worker.celery_app worker -l info -P solo
```

### 5. Start the Flask application

```bash
python run.py
```

The server runs on **http://localhost:8002**.

---

## API Endpoints

### Health Check

| Method | URL     | Description            |
|--------|---------|------------------------|
| GET    | `/test` | Verify the server is running |

---

### Sales Orders

#### Create a Sales Order

```
POST /api/sales
Content-Type: application/json
```

**Request body:**

```json
{
  "sales_number": 9001,
  "date": "2024-09-07",
  "productid": 106,
  "customer_id": 202,
  "sales_amount": 150.00,
  "origin": "interactive_entry"
}
```

| Field          | Type    | Required | Description                        |
|----------------|---------|----------|------------------------------------|
| `sales_number` | integer | Yes      | Unique identifier for the order    |
| `date`         | string  | Yes      | Date in `YYYY-MM-DD` format        |
| `productid`    | integer | Yes      | Product identifier                 |
| `customer_id`  | integer | Yes      | Customer identifier                |
| `sales_amount` | number  | Yes      | Sale amount (up to 2 decimal places)|
| `origin`       | string  | Yes      | Origin of the sale                 |

**Response:** `201 Created`

```json
{ "message": "Sales order created successfully!" }
```

---

#### Upload Sales Orders via CSV (Async)

```
POST /api/sales/upload
Content-Type: multipart/form-data
```

- Upload a CSV file as form field `file`.
- The file is processed asynchronously by a Celery worker.
- Returns a `task_id` for tracking.

**Response:** `202 Accepted`

```json
{ "task_id": "<celery-task-id>" }
```

---

#### Get Sales Order by Sales Number

```
GET /api/sales/<sales_number>
```

**Response:** `200 OK`

```json
{
  "sales_number": 9001,
  "date": "2024-09-07",
  "productid": 106,
  "customer_id": 202,
  "sales_amount": "150.00",
  "origin": "interactive_entry"
}
```

---

#### Get All Sales Orders (Report)

```
GET /api/sales/report
```

**Response:** `200 OK` — JSON array of all sales orders.

---

## CSV File Format

The CSV file for bulk upload must include the following headers:

```csv
sales_number,date,productid,customer_id,sales_amount,origin
9001,2024-09-07,106,202,150.00,file_upload
9002,2024-09-08,107,203,200.00,file_upload
```

---

## Database Schema

**Schema:** `articence`  
**Table:** `sales_orders`

| Column         | Type           | Constraints             |
|----------------|----------------|-------------------------|
| `sales_id`     | Integer        | Primary key, auto-increment |
| `sales_number` | Integer        | Not null                |
| `date`         | Date           | Not null                |
| `productid`    | Integer        | Not null                |
| `customer_id`  | Integer        | Not null                |
| `sales_amount` | Numeric(10, 2) | Not null                |
| `origin`       | Text           | Nullable                |

---

## Logging

Logs are written to the `flask-app/logs/` directory:

| Log File      | Module              |
|---------------|---------------------|
| `app.log`     | Flask API routes    |
| `models.log`  | Database ORM layer  |
| `task.log`    | Celery async tasks  |
| `config.log`  | Configuration setup |

Log format: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`

---

## Testing

`scripts/generate_test_data.py` provides utilities to:
- Generate random sales data and upload two CSV files via `POST /api/sales/upload`.
- Create sales orders interactively via `POST /api/sales`.
- Fetch and print the full sales report via `GET /api/sales/report`.
- Query a specific order via `GET /api/sales/<sales_number>`.
- Verify the total record count directly in the database.

```bash
# Ensure the Flask server is running first
python scripts/generate_test_data.py
```
