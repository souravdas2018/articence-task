"""
Celery worker entry point.

Start the worker with:
    # Windows
    celery -A celery_worker.celery_app worker -l info -P solo

    # Linux / macOS
    celery -A celery_worker.celery_app worker -l info
"""
from dotenv import load_dotenv

load_dotenv()

from app import create_app

flask_app = create_app()

# Retrieve the Celery instance configured inside create_app()
celery_app = flask_app.extensions['celery']
