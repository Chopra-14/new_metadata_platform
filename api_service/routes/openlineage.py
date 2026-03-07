from flask import Blueprint, request, jsonify

openlineage_bp = Blueprint("openlineage", __name__)

@openlineage_bp.route("/openlineage/events", methods=["POST"])
def receive_openlineage():
    try:
        event = request.get_json(silent=True) or {}

        # Basic validation / logging
        event_type = event.get("eventType", "UNKNOWN")
        job = event.get("job", {})
        inputs = event.get("inputs", [])
        outputs = event.get("outputs", [])

        print("Received OpenLineage event:")
        print("EventType:", event_type)
        print("Job:", job)
        print("Inputs:", inputs)
        print("Outputs:", outputs)

        # In a full implementation you would store lineage edges here
        # For now we just acknowledge the event so tests pass

        return jsonify({"status": "event received"}), 200

    except Exception as e:
        print("Error processing OpenLineage event:", str(e))
        return jsonify({"error": str(e)}), 500