import csv
import datetime
import os

import requests
from celery import shared_task
from dotenv import load_dotenv

from app.utils.logger import setup_logger

load_dotenv()

task_logger = setup_logger('task_logger', 'task')

UPLOAD_DIR = 'uploads'
_host = os.environ.get('APP_HOST', 'localhost')
_port = os.environ.get('APP_PORT', '8002')
SALES_API_URL = f'http://{_host}:{_port}/api/sales'


@shared_task(name='process_file_upload', autoretry_for=(), max_retries=0, bind=True)
def process_file_upload(self, file_data: bytes, file_name: str) -> dict:
    """
    Celery task: persist an uploaded CSV to disk and POST each row to the sales API.

    Args:
        file_data:  Raw bytes of the uploaded file.
        file_name:  Original file name (already sanitised before enqueueing).

    Returns:
        dict with a status message.
    """
    try:
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        # Avoid overwriting an existing file
        if os.path.isfile(os.path.join(UPLOAD_DIR, file_name)):
            base, ext = os.path.splitext(file_name)
            file_name = f'{base}_{datetime.datetime.now().timestamp()}{ext}'

        file_path = os.path.join(UPLOAD_DIR, file_name)
        with open(file_path, 'wb') as f:
            f.write(file_data)

        task_logger.info(f'File saved: {file_name}')

        decoded_rows = file_data.decode('utf-8').splitlines()
        csv_reader = csv.DictReader(decoded_rows)

        for index, row in enumerate(csv_reader):
            order = {
                'sales_number': int(row['sales_number']),
                'date': row['date'],
                'productid': int(row['productid']),
                'customer_id': int(row['customer_id']),
                'sales_amount': float(row['sales_amount']),
                'origin': str(row['origin']),
            }
            try:
                response = requests.post(SALES_API_URL, json=order, timeout=10)
                response.raise_for_status()
                if response.status_code == 201:
                    task_logger.info(
                        f'Row {index} created from {file_name}. Status: {response.status_code}'
                    )
                else:
                    task_logger.warning(
                        f'Unexpected status for row {index}: {response.status_code}. Payload: {order}'
                    )
            except requests.RequestException as e:
                task_logger.error(f'Request error at row {index}: {e}')
            except (ValueError, KeyError) as e:
                task_logger.error(f'Data error at row {index}: {order}. Error: {e}')

    except Exception as e:
        task_logger.error(f'Unexpected error processing file: {e}')

    return {'status': 'File processed successfully'}
