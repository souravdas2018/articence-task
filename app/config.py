import os

from dotenv import load_dotenv

from app.utils.logger import setup_logger

# Load variables from .env into the process environment
load_dotenv()

config_logger = setup_logger('config_logger', 'config')


class Config:
    """
    Flask application configuration.

    All settings are read exclusively from environment variables (populated
    from the .env file via python-dotenv). No hardcoded fallbacks.
    """

    try:
        SQLALCHEMY_DATABASE_URI: str = os.environ['DATABASE_URL']
    except KeyError as e:
        config_logger.warning(f'Missing required env var: {e}')
        SQLALCHEMY_DATABASE_URI = ''
    except Exception as e:
        config_logger.error(f'Error during configuration setup: {e}')
        SQLALCHEMY_DATABASE_URI = ''

    # Disable modification tracking for better performance
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False

    CELERY: dict = dict(
        broker_url=os.environ.get('CELERY_BROKER_URL'),
        result_backend=os.environ.get('CELERY_RESULT_BACKEND'),
        task_ignore_result=True,
    )
