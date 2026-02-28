from celery import Celery, Task
from flask import Flask

from app.config import Config
from app.extensions import db


def create_app(config_class: type = Config) -> Flask:
    """
    Application factory.

    Creates and fully configures the Flask application, including:
    - SQLAlchemy database binding
    - Celery initialisation with Flask app context
    - Blueprint registration

    Args:
        config_class: Configuration class to load (defaults to Config).

    Returns:
        Configured Flask application instance.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # ------------------------------------------------------------------
    # Extensions
    # ------------------------------------------------------------------
    db.init_app(app)
    _init_celery(app)

    # ------------------------------------------------------------------
    # Blueprints
    # ------------------------------------------------------------------
    from app.routes import sales_bp  # noqa: PLC0415 (local import avoids circular refs)
    app.register_blueprint(sales_bp)

    return app


def _init_celery(app: Flask) -> Celery:
    """
    Configure a Celery instance to run tasks inside the Flask app context.

    Args:
        app: The Flask application instance.

    Returns:
        Configured Celery instance (also stored in app.extensions['celery']).
    """
    class FlaskTask(Task):
        def __call__(self, *args: object, **kwargs: object) -> object:
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app = Celery(app.name, task_cls=FlaskTask)
    celery_app.config_from_object(app.config['CELERY'])
    celery_app.set_default()
    app.extensions['celery'] = celery_app
    return celery_app
