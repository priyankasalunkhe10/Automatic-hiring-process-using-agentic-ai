from flask import Blueprint, request, jsonify
from models.interview import Interview
from models.candidate import Candidate
import uuid
from extensions import db

interview_bp = Blueprint("interview_bp", __name__)



@interview_bp.get("/all")
def all_interviews():
    data = Interview.query.all()
    return jsonify([i.to_dict() for i in data])

@interview_bp.post("/schedule")
def schedule_interview():
    data = request.get_json()
    
    new_i = Interview(
        candidate_id=data["candidate_id"],
        job_id=data["job_id"],
        interview_date=data["interview_date"],
        meet_link=data["meet_link"],
        interviewer_name=data["interviewer_name"]
    )
    db.session.add(new_i)
    db.session.commit()
    return jsonify({"success": True})

@interview_bp.put("/update/<int:id>")
def update_interview(id):
    i = Interview.query.get(id)
    if not i:
        return jsonify({"success": False}), 404
    data = request.get_json()
    for k,v in data.items():
        setattr(i,k,v)
    db.session.commit()
    return jsonify({"success": True})

@interview_bp.delete("/delete/<int:id>")
def delete_interview(id):
    i = Interview.query.get(id)
    if not i:
        return jsonify({"success": False}), 404
    db.session.delete(i)
    db.session.commit()
    return jsonify({"success": True})
