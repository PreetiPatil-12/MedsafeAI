import os

from flask import Flask, jsonify
from flask_cors import CORS

import db
from config import Config
from routes.auth_routes import auth_bp
from routes.interaction_routes import interaction_bp
from routes.prescription_routes import prescription_bp
from routes.user_routes import user_bp


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.update(
        UPLOAD_FOLDER=Config.UPLOAD_FOLDER,
        ALLOWED_EXTENSIONS=Config.ALLOWED_EXTENSIONS,
        MAX_CONTENT_LENGTH=Config.MAX_CONTENT_LENGTH,
    )
    if overrides:
        app.config.update(overrides)

    CORS(app, origins=Config.CORS_ORIGINS)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(user_bp, url_prefix="/api/user")
    app.register_blueprint(prescription_bp, url_prefix="/api/prescription")
    app.register_blueprint(interaction_bp, url_prefix="/api/interactions")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.errorhandler(413)
    def too_large(_):
        return jsonify({"error": "File too large (max 10 MB)"}), 413

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def server_error(_):
        return jsonify({"error": "Internal server error"}), 500

    return app


if __name__ == "__main__":
    if Config.JWT_SECRET_IS_EPHEMERAL:
        print("WARNING: JWT_SECRET not set – using a temporary secret; "
              "logins will be invalidated on every restart.")
    app = create_app()
    try:
        db.ensure_indexes()
    except Exception as exc:
        print(f"WARNING: could not reach MongoDB at {Config.MONGO_URI}: {exc}")
    app.run(debug=os.getenv("FLASK_DEBUG", "1") == "1", port=int(os.getenv("PORT", "5000")))
