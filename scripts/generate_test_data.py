"""
Data generation and integration-test script.

Exercises the running Flask API by:
  - Generating two CSV files and uploading them via POST /api/sales/upload
  - Creating sales orders interactively via POST /api/sales
  - Fetching the full sales report via GET /api/sales/report
  - Querying a single order via GET /api/sales/<sales_number>
  - Counting records directly in the database

Usage (ensure the Flask server is running on localhost:8002):
    python scripts/generate_test_data.py
"""

import csv
import os
import random
from datetime import datetime, timedelta

import requests
from dotenv import load_dotenv
from sqlalchemy import MetaData, Table, create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

_host = os.environ.get('APP_HOST', 'localhost')
_port = os.environ.get('APP_PORT', '8002')
BASE_URL = f'http://{_host}:{_port}'
DATABASE_URL = os.environ['DATABASE_URL']


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _random_date() -> str:
    offset = random.randint(0, 365)
    return (datetime.now() - timedelta(days=offset)).strftime('%Y-%m-%d')


def _random_order(origin: str) -> dict:
    """Generate a single random sales order dict."""
    if origin == 'file_upload':
        sales_range = (8000, 10000)
        product_range = (14000, 15000)
        customer_range = (15000, 18000)
    else:
        sales_range = (11000, 13000)
        product_range = (8000, 10000)
        customer_range = (10000, 15000)

    return {
        'sales_number': random.randint(*sales_range),
        'date': _random_date(),
        'productid': random.randint(*product_range),
        'customer_id': random.randint(*customer_range),
        'sales_amount': round(random.uniform(15000.0, 16000.0), 2),
        'origin': origin,
    }


def _generate_data(rows: int, origin: str) -> list[dict]:
    return [_random_order(origin) for _ in range(rows)]


# ---------------------------------------------------------------------------
# Actions
# ---------------------------------------------------------------------------

def create_and_upload_csv(file_name: str, data: list[dict]) -> None:
    """Write data to a CSV file and upload it to the sales upload endpoint."""
    headers = ['sales_number', 'date', 'productid', 'customer_id', 'sales_amount', 'origin']
    url = f'{BASE_URL}/api/sales/upload'

    try:
        with open(file_name, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(data)
        print(f'CSV created: {file_name}')

        with open(file_name, 'rb') as f:
            response = requests.post(url, files={'file': f}, timeout=10)
            response.raise_for_status()
            task_id = response.json().get('task_id')
            if task_id:
                print(f'Uploaded {file_name} — task_id: {task_id}')
            else:
                print(f'Upload problem: no task_id returned for {file_name}')

    except (OSError, requests.RequestException, ValueError) as e:
        print(f'Error uploading {file_name}: {e}')


def upload_sales_data(number_of_sales: int) -> None:
    """Generate and upload two CSV files with random sales data."""
    create_and_upload_csv('sales_data_1.csv', _generate_data(number_of_sales, 'file_upload'))
    create_and_upload_csv('sales_data_2.csv', _generate_data(number_of_sales, 'file_upload'))


def interactive_sales_creation(rows: int) -> None:
    """Create sales orders one-by-one via the JSON API endpoint."""
    url = f'{BASE_URL}/api/sales'
    for index in range(rows):
        record = _random_order('interactive_entry')
        try:
            response = requests.post(url, json=record, timeout=10)
            response.raise_for_status()
            print(f'[{index}] Created: {record} — status {response.status_code}')
        except (requests.RequestException, ValueError) as e:
            print(f'[{index}] Failed: {record} — {e}')


def report_endpoint() -> None:
    """Fetch and print all sales orders from the report endpoint."""
    try:
        response = requests.get(f'{BASE_URL}/api/sales/report', timeout=10)
        if response.status_code == 200:
            for index, row in enumerate(response.json()):
                print(f'Record {index} | origin: {row["origin"]} | {row}')
        else:
            print(f'Failed to fetch report. Status: {response.status_code}')
    except requests.RequestException as e:
        print(f'Error: {e}')


def check_db_count() -> None:
    """Print the total number of sales order records in the database."""
    try:
        engine = create_engine(DATABASE_URL)
        Session = sessionmaker(bind=engine)
        session = Session()
        metadata = MetaData(schema='articence')
        sales_orders = Table('sales_orders', metadata, autoload_with=engine)
        count = session.query(sales_orders).count()
        print(f'\nDatabase contains {count} sales record(s).')
    except Exception as e:
        print(f'Database error: {e}')
    finally:
        session.close()


def get_order_by_sales_number(sales_number: int) -> None:
    """Retrieve and print a single order by its sales number."""
    try:
        response = requests.get(f'{BASE_URL}/api/sales/{sales_number}', timeout=10)
        response.raise_for_status()
        if response.status_code == 200:
            print(f'Sales data: {response.json()}')
        else:
            print(f'Unexpected status: {response.status_code}')
    except requests.RequestException as e:
        print(f'Error fetching sales_number {sales_number}: {e}')


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    upload_sales_data(5)
    interactive_sales_creation(10)
    # report_endpoint()
    # check_db_count()
    # get_order_by_sales_number(11132)
