from flask import Blueprint, request, jsonify
from extensions import db
from models.job_description import JobDescription

job_description_bp = Blueprint("job_description_bp", __name__)

@job_description_bp.route("/save_description", methods=["POST"])
def save_description():
    data = request.get_json()

    jd = JobDescription(
        description=data["job_description"],
        job_id=data["job_id"]
    )

    db.session.add(jd)
    db.session.commit()

    return jsonify({
        "success": True,
        "description_id": jd.id
    })

@job_description_bp.route("/get_all", methods=["GET"])
def get_all_descriptions():
    jobs = JobDescription.query.all()

    data = []
    for r in jobs:
        data.append({ "id": r.id,
            "job_id": r.job_id,
            "description": r.description,
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M")
        })

    return jsonify(data)