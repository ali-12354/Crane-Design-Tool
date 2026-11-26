import os
from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)

    from app.models import Design  # noqa: F401
    from app.routes import api
    app.register_blueprint(api, url_prefix="/api")

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(404)
    def not_found(_error):
        if request.path.startswith('/api/'):
            return jsonify(error="Not found"), 404
        return "Page not found", 404

    @app.errorhandler(500)
    def internal_error(_error):
        db.session.rollback()
        return jsonify(error="An unexpected server error occurred"), 500

    with app.app_context():
        db.create_all()

    return app
