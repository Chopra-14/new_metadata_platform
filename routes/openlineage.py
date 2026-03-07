from flask import Blueprint, request, jsonify

openlineage_bp = Blueprint("openlineage", __name__)

@openlineage_bp.route("/openlineage/events", methods=["POST"])
def receive_openlineage():

    event = request.json

    print("Received OpenLineage event:", event)

    return jsonify({"status": "event received"})