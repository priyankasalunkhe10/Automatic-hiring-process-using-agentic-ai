from database.db import db

class Interview(db.Model):
    __tablename__ = "interviews"

    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey("candidates.id"))
    job_id = db.Column(db.Integer, db.ForeignKey("job_posts.id"))

    interview_date = db.Column(db.String(100))
    google_meet_link = db.Column(db.String(300))
    interviewer_name = db.Column(db.String(100))
    interview_status = db.Column(db.String(50), default="Scheduled")
