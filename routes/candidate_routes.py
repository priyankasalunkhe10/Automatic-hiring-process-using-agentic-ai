from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from models.candidate import Candidate
from models.job_description import JobDescription
from services.resume_screening import calculate_semantic_score
from services.resume_parser import extract_text
from extensions import db

candidate_bp = Blueprint("candidate_bp", __name__)

@candidate_bp.get("/all")
def get_all_candidates():
    candidates = Candidate.query.all()
    return jsonify([c.to_dict() for c in candidates])

@candidate_bp.route("/shortlist", methods=["POST"])
def shortlist_candidates():
    
    job = JobDescription.query.order_by(JobDescription.id.desc()).first()
    candidates = Candidate.query.filter_by(job_id=job.job_id).all()

    if not job:
        return jsonify({"success": False, "error": "No job found"})

    for c in candidates:

        try:
           
            text = extract_text(c.resume)

            score = calculate_semantic_score(job.description, text)

    
            if score >= 60:
                decision = "Selected"
            else:
                decision = "Rejected"

            c.match_score = score
            c.screening_status = decision

        except Exception as e:
            print("Error:", e)

    db.session.commit()

    return jsonify({"success": True, "message": "Shortlisting completed"})

@candidate_bp.route("/shortlisted", methods=["GET"])
def get_shortlisted_candidates():

    candidates = Candidate.query.filter_by(screening_status="Shortlisted").all()

    return jsonify([c.to_dict() for c in candidates])

@candidate_bp.get("/job/<int:job_id>")
def candidates_by_job(job_id):
    candidates = Candidate.query.filter_by(job_id=job_id).all()
    return jsonify([c.to_dict() for c in candidates])

@candidate_bp.post("/add")
def add_candidate():
    data = request.get_json()
    job = db.session.get(JobDescription, data["job_id"])

    if not job:
        return jsonify({"success": False, "error": "Invalid Job ID"}), 404

    if datetime.utcnow() > job.created_at + timedelta(hours=1):
        return jsonify({
            "success": False,
            "error": "Application time expired (only valid for 1 hour)"
        }), 403
    
    new_candidate = Candidate(
        job_id=data["job_id"],
        candidate_email=data["email"],   
        resume=data["resume_link"] 
    )
    db.session.add(new_candidate)
    db.session.commit()
    return jsonify({"success": True})

@candidate_bp.put("/update/<int:id>")
def update_candidate(id):
    cand = Candidate.query.get(id)
    if not cand:
        return jsonify({"success": False}), 404
    data = request.get_json()
    for k,v in data.items():
        setattr(cand, k, v)
    db.session.commit()
    return jsonify({"success": True})

@candidate_bp.delete("/delete/<int:id>")
def delete_candidate(id):
    cand = Candidate.query.get(id)
    if not cand:
        return jsonify({"success": False}), 404
    db.session.delete(cand)
    db.session.commit()
    return jsonify({"success": True})
