from extensions import db

class Interview(db.Model):
    __tablename__ = "interview"

    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey("candidate.id"))
    job_id = db.Column(db.Integer, db.ForeignKey("job_post.id"))

    interview_date = db.Column(db.String(100))
    interview_time = db.Column(db.String(20))
    google_meet_link = db.Column(db.String(300))
    interviewer_name = db.Column(db.String(100))
    feedback = db.Column(db.Text)
    interview_status = db.Column(db.String(50), default="Scheduled")
