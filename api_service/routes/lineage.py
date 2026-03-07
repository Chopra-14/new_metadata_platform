from flask import Blueprint, jsonify

lineage_bp = Blueprint("lineage", __name__)

@lineage_bp.route("/datasets/<dataset_id>/lineage", methods=["GET"])
def get_lineage(dataset_id):

    try:
        # Since we may not have real lineage yet
        return jsonify({
            "dataset_id": dataset_id,
            "upstream": [],
            "downstream": []
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500