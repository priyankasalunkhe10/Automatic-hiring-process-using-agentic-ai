from flask import Blueprint, request, jsonify
from models.job_post import JobPost
from extensions import db

job_post_bp = Blueprint("job_post_bp", __name__)

@job_post_bp.route("/save_job", methods=["POST"])
def save_job():
    try:

        data = request.get_json() or {}
        print("data:", data)

        new_job = JobPost(
            title=data["designation"],
            skills=",".join(data["technical_skills"]),
            experience=data["experience_level"],
            job_description=data["job_description"],
            hr_id=data.get("hr_id"),
            status="Draft"
        )

        db.session.add(new_job)
        db.session.commit()
        db.session.refresh(new_job)

        print("Saved Job ID:", new_job.id)

        return jsonify({"success": True, "id": new_job.id})
    except Exception as e:
        db.session.rollback()
        print("DB ERROR:", e)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@job_post_bp.route("/all_jobs", methods=["GET"])
def get_all_jobs():
    jobs = JobPost.query.order_by(JobPost.id.desc()).all()

    result = []
    for job in jobs:
        result.append({
            "job_id": job.id,
            "designation": job.designation,
            "experience_level": job.experience_level,
            "technical_skills": job.technical_skills,
            "hr_id": job.hr_id
        })

    return jsonify(result)
