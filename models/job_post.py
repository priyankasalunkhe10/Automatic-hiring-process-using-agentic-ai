from database.db import db
from datetime import datetime

class JobPost(db.Model):
    __tablename__ = "job_posts"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    skills = db.Column(db.Text, nullable=False)
    experience = db.Column(db.String(50), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    posted_on = db.Column(db.String(100), default="Linkedin") 
    posting_date = db.Column(db.DateTime, default=db.func.current_timestamp())
    status = db.Column(db.String(50), default="Draft")  

    candidates = db.relationship("Candidate", backref="job_post", lazy=True)
