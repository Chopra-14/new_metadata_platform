from flask import Blueprint, request, jsonify
from models import Dataset, Column
from database import db

datasets_bp = Blueprint("datasets", __name__)

@datasets_bp.route("/datasets", methods=["POST"])
def create_dataset():

    data = request.json

    dataset = Dataset(
        name=data["name"],
        uri=data["uri"],
        description=data.get("description")
    )

    db.session.add(dataset)
    db.session.commit()

    for col in data["schema"]:
        column = Column(
            dataset_id=dataset.id,
            column_name=col["name"],
            data_type=col["type"]
        )
        db.session.add(column)

    db.session.commit()

    return jsonify({"dataset_id": dataset.id}), 201