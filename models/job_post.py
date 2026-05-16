from extensions import db
from datetime import datetime

class JobPost(db.Model):
    __tablename__ = "job_post"

    id = db.Column(db.Integer, primary_key=True)
    designation = db.Column(db.String(100))
    experience_level = db.Column(db.String(50))
    technical_skills = db.Column(db.Text)
    hr_id = db.Column(db.Integer, db.ForeignKey("user.id"))

