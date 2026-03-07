from flask import Blueprint, request, jsonify
from models import LineageEdge
from database import db

openlineage_bp = Blueprint("openlineage", __name__)

@openlineage_bp.route("/openlineage/events", methods=["POST"])
def receive_openlineage():

    event = request.json

    inputs = event.get("inputs", [])
    outputs = event.get("outputs", [])

    for inp in inputs:
        for out in outputs:

            edge = LineageEdge(
                source_dataset_id=inp.get("name"),
                target_dataset_id=out.get("name"),
                edge_type="INPUT_TO_OUTPUT"
            )

            db.session.add(edge)

    db.session.commit()

    return jsonify({"status": "lineage recorded"})