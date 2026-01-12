from flask import Blueprint, request, jsonify
from models.job_post import JobPost
from database.db import db

job_post_bp = Blueprint("job_post_bp", __name__)

@job_post_bp.route("/save_job", methods=["POST"])
def save_job():
    data = request.get_json()

    new_job = JobPost(
        title=data["designation"],
        skills=",".join(data["technical_skills"]),
        experience=data["experience_level"],
        description=data["job_description"],
        status="Draft"
    )

    db.session.add(new_job)
    db.session.commit()

    return jsonify({"success": True, "job_id": new_job.id})
