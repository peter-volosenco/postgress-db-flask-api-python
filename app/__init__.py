from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from .config import settings
from .auth import auth_bp
from .routes.items import items_bp
from .db import init_pool

def create_app() -> Flask:
    app = Flask(__name__)

    app.config["JWT_SECRET_KEY"] = settings.JWT_SECRET_KEY
    
    JWTManager(app)

    # Blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(items_bp)

    # Basic health
    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    # Error handlers (simple)
    @app.errorhandler(400)
    def bad_request(e): return jsonify({"error": "bad_request"}), 400

    @app.errorhandler(404)
    def not_found(e): return jsonify({"error": "not_found"}), 404

    @app.errorhandler(500)
    def server_error(e): return jsonify({"error": "server_error"}), 500

    init_pool(minconn=1, maxconn=10)

    return app
