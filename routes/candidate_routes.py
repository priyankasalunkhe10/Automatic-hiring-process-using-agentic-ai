from flask import Blueprint, request, jsonify
from models.candidate import Candidate
from database.db import db

candidate_bp = Blueprint("candidate_bp", __name__)

@candidate_bp.get("/all")
def get_all_candidates():
    candidates = Candidate.query.all()
    return jsonify([c.to_dict() for c in candidates])

@candidate_bp.get("/job/<int:job_id>")
def candidates_by_job(job_id):
    candidates = Candidate.query.filter_by(job_id=job_id).all()
    return jsonify([c.to_dict() for c in candidates])

@candidate_bp.post("/add")
def add_candidate():
    data = request.get_json()
    new_candidate = Candidate(
        job_id=data["job_id"],
        email=data["email"],
        resume_link=data["resume_link"]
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
