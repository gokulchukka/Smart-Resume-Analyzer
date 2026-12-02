from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge

from app.config import Config
from app.models import db
from app.routes.analyses import analyses_bp
from app.routes.health import health_bp


def create_app(config_object=None) -> Flask:
    """Flask application factory."""
    app = Flask(__name__)
    app.config.from_object(config_object or Config)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config.get("CORS_ORIGINS", ["*"])}},
    )

    db.init_app(app)

    app.register_blueprint(health_bp)
    app.register_blueprint(analyses_bp)

    with app.app_context():
        db.create_all()

    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(_err):
        max_mb = app.config.get("MAX_UPLOAD_SIZE_MB", 5)
        return (
            jsonify(
                {"error": f"Uploaded request exceeds maximum file limit of {max_mb} MB."}
            ),
            413,
        )

    @app.errorhandler(404)
    def handle_not_found(_err):
        return jsonify({"error": "Requested endpoint or resource was not found."}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_err):
        return jsonify({"error": "HTTP method is not allowed for this endpoint."}), 405

    return app
