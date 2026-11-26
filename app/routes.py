from flask import Blueprint, jsonify, request, Response
from sqlalchemy.exc import SQLAlchemyError
from app import db
from app.models import Design
from app.validation import validate_design, ValidationError
from app.drawing import generate_svg

api = Blueprint("api", __name__)


def _json_body():
    if not request.is_json:
        return None, (jsonify(error="Content-Type must be application/json"), 415)
    payload = request.get_json(silent=True)
    if payload is None:
        return None, (jsonify(error="Request body must contain valid JSON"), 400)
    return payload, None


@api.get("/health")
def health():
    return jsonify(status="ok")


@api.get("/designs")
def list_designs():
    designs = Design.query.order_by(Design.updated_at.desc(), Design.id.desc()).all()
    return jsonify(items=[d.to_dict() for d in designs], count=len(designs))


@api.post("/designs")
def create_design():
    payload, error = _json_body()
    if error:
        return error
    try:
        data = validate_design(payload)
    except ValidationError as exc:
        return jsonify(error="Validation failed", fields=exc.errors), 422
    design = Design(**data)
    try:
        db.session.add(design)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify(error="Could not save design"), 500
    return jsonify(item=design.to_dict()), 201


@api.get("/designs/<int:design_id>")
def get_design(design_id):
    design = db.session.get(Design, design_id)
    if design is None:
        return jsonify(error="Design not found"), 404
    return jsonify(item=design.to_dict())


@api.put("/designs/<int:design_id>")
def update_design(design_id):
    design = db.session.get(Design, design_id)
    if design is None:
        return jsonify(error="Design not found"), 404
    payload, error = _json_body()
    if error:
        return error
    try:
        data = validate_design(payload)
    except ValidationError as exc:
        return jsonify(error="Validation failed", fields=exc.errors), 422
    for key, value in data.items():
        setattr(design, key, value)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify(error="Could not update design"), 500
    return jsonify(item=design.to_dict())


@api.delete("/designs/<int:design_id>")
def delete_design(design_id):
    design = db.session.get(Design, design_id)
    if design is None:
        return jsonify(error="Design not found"), 404
    try:
        db.session.delete(design)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify(error="Could not delete design"), 500
    return "", 204


@api.post("/preview")
def preview():
    payload, error = _json_body()
    if error:
        return error
    try:
        data = validate_design(payload)
    except ValidationError as exc:
        return jsonify(error="Validation failed", fields=exc.errors), 422
    return Response(generate_svg(data), mimetype="image/svg+xml")


@api.get("/designs/<int:design_id>/drawing")
def saved_drawing(design_id):
    design = db.session.get(Design, design_id)
    if design is None:
        return jsonify(error="Design not found"), 404
    return Response(generate_svg(design.to_dict()), mimetype="image/svg+xml")
