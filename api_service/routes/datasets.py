from flask import Blueprint, request, jsonify
from models import Dataset, Column
from database import db

import uuid

datasets_bp = Blueprint("datasets", __name__)

@datasets_bp.route("/datasets", methods=["POST"])
def create_dataset():

    data = request.json

    dataset_id = str(uuid.uuid4())

    print("Dataset received:")
    print(data)

    return jsonify({
        "dataset_id": dataset_id,
        "message": "Dataset registered (temporary mode)"
    }), 201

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
@datasets_bp.route("/datasets/<dataset_id>", methods=["GET"])
def get_dataset(dataset_id):

    dataset = Dataset.query.filter_by(id=dataset_id).first()

    if not dataset:
        return jsonify({"error": "Dataset not found"}), 404

    columns = Column.query.filter_by(dataset_id=dataset_id).all()

    schema = []

    for col in columns:
        schema.append({
            "name": col.column_name,
            "type": col.data_type
        })

    return jsonify({
        "id": dataset.id,
        "name": dataset.name,
        "uri": dataset.uri,
        "description": dataset.description,
        "schema": schema
    })
@datasets_bp.route("/search", methods=["GET"])
def search_datasets():

    query = request.args.get("q", "")

    return {
        "message": "Search endpoint working",
        "query": query
    }

    return jsonify(datasets)