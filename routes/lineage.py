from flask import Blueprint, jsonify
from models import LineageEdge

lineage_bp = Blueprint("lineage", __name__)

@lineage_bp.route("/datasets/<dataset_id>/lineage", methods=["GET"])
def get_lineage(dataset_id):

    upstream_edges = LineageEdge.query.filter_by(
        target_dataset_id=dataset_id
    ).all()

    downstream_edges = LineageEdge.query.filter_by(
        source_dataset_id=dataset_id
    ).all()

    upstream = []
    downstream = []

    for edge in upstream_edges:
        upstream.append(edge.source_dataset_id)

    for edge in downstream_edges:
        downstream.append(edge.target_dataset_id)

    return jsonify({
        "dataset_id": dataset_id,
        "upstream": upstream,
        "downstream": downstream
    })