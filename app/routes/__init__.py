# app/routes/__init__.py
from flask import Blueprint
from .items import items_bp

def register_routes(app):
    app.register_blueprint(items_bp)
