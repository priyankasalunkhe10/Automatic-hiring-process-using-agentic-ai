from database.db import db

class Candidate(db.Model):
    __tablename__ = "candidates"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("job_posts.id"))
    hr_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    candidate_email = db.Column(db.String(200), nullable=False)
    resume_link = db.Column(db.String(300))

    screening_status = db.Column(db.String(50), default="Pending")
    interview_status = db.Column(db.String(50), default="Pending")
    final_result = db.Column(db.String(50), default="Pending")

    interviews = db.relationship("Interview", backref="candidate", lazy=True)
