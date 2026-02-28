from flask_sqlalchemy import SQLAlchemy

# Shared SQLAlchemy instance — initialised in create_app() via db.init_app(app)
db: SQLAlchemy = SQLAlchemy()
