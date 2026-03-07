from flask import Blueprint, jsonify

lineage_bp = Blueprint("lineage", __name__)

@lineage_bp.route("/datasets/<dataset_id>/lineage", methods=["GET"])
def get_lineage(dataset_id):

    return jsonify({
        "dataset_id": dataset_id,
        "upstream": [],
        "downstream": []
    })