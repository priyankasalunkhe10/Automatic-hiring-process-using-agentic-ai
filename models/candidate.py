from extensions import db


class Candidate(db.Model):
    __tablename__ = "candidate"

    id = db.Column(db.Integer, primary_key=True)

    job_id = db.Column(db.Integer, db.ForeignKey("job_post.id"))
    hr_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    Name = db.Column(db.String(200))
    candidate_email = db.Column(db.String(200), nullable=False)
    role_applied = db.Column(db.String(200))
    
    resume = db.Column(db.String(300))
    match_score = db.Column(db.Float)

    screening_status = db.Column(db.String(50), default="Pending")
    interview_status = db.Column(db.String(50), default="Pending")
    final_result = db.Column(db.String(50), default="Pending")
    offer_letter = db.Column(db.Text)
    offer_letter_pdf = db.Column(db.String(500))
    offer_status = db.Column(db.String(100))

    interviews = db.relationship("Interview", backref="candidate", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "Name": self.Name,
            "candidate_email": self.candidate_email,
            "role_applied": self.role_applied,
            "resume": self.resume,
            "match_score": self.match_score,         
            "screening_status": self.screening_status,
            "interview_status": self.interview_status,
            "final_result": self.final_result
        }