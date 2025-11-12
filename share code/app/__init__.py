from flask import Flask
from .extensions import db, login_manager, csrf
from .config import Config

def create_app(config_class=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class or Config)

    _register_extensions(app)
    _register_blueprints(app)

    with app.app_context():
        db.create_all()

    return app

def _register_extensions(app):
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "user.login"
    login_manager.login_message_category = "warning"
    csrf.init_app(app)

def _register_blueprints(app):
    from .main import main_bp
    from .user import user_bp
    from .notes import notes_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(notes_bp)
