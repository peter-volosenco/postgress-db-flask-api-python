from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from typing import Tuple, Any

from ..validators import CreateItemDTO, UpdateItemDTO
from ..db import execute_nonquery, execute_query, execute_scalar

items_bp = Blueprint("items", __name__, url_prefix="/items")

@items_bp.get("")
# @jwt_required()
def list_items():
    rows = execute_query("SELECT id, collection_id, embedding, 'document', cmetadata FROM langchain_pg_embedding ORDER BY id DESC")
    return jsonify(rows)


@items_bp.get("/<int:item_id>")
# @jwt_required()
def get_item(item_id: int):
    rows = execute_query("SELECT id, collection_id, embedding, 'document', cmetadata FROM langchain_pg_embedding FROM items WHERE id = %s", (item_id,))
    if not rows:
        return jsonify({"error": "not found"}), 404
    return jsonify(rows[0])

@items_bp.post("")
# @jwt_required()
def create_item():
    try:
        dto = CreateItemDTO.model_validate(request.get_json(silent=True) or {})
    except ValidationError as e:
        return jsonify({"error": "validation_error", "details": e.errors()}), 400

    # RETURNING for id
    new_id = execute_scalar(
        "INSERT INTO langchain_pg_embedding(id, collection_id, embedding, 'document', cmetadata) VALUES (%s, %s) RETURNING id",
        (dto.id, dto.collection_id, dto.embedding, dto.document, dto.cmetadata)
    )
    row = execute_query("SELECT id, collection_id, embedding, 'document', cmetadata FROM langchain_pg_embedding FROM items WHERE id = %s", (new_id,))
    return jsonify(row[0]), 201

@items_bp.patch("/<int:item_id>")
# @jwt_required()
def update_item(item_id: int):
    try:
        dto = UpdateItemDTO.model_validate(request.get_json(silent=True) or {})
    except ValidationError as e:
        return jsonify({"error": "validation_error", "details": e.errors()}), 400

    # Build dynamic SQL safely
    sets = []
    params: Tuple[Any, ...] = ()
    if dto.name is not None:
        sets.append("name = %s")
        params += (dto.name,)
    if dto.qty is not None:
        sets.append("qty = %s")
        params += (dto.qty,)
    if not sets:
        return jsonify({"error": "no fields to update"}), 400

    params += (item_id,)
    count = execute_nonquery(f"UPDATE items SET {', '.join(sets)} WHERE id = %s", params)
    if count == 0:
        return jsonify({"error": "not found"}), 404
    row = execute_query("SELECT id, name, qty, created_at FROM items WHERE id = %s", (item_id,))
    return jsonify(row[0])

@items_bp.delete("/<int:item_id>")
# @jwt_required()
def delete_item(item_id: int):
    count = execute_nonquery("DELETE FROM items WHERE id = %s", (item_id,))
    if count == 0:
        return jsonify({"error": "not found"}), 404
    return jsonify({"deleted": item_id})
