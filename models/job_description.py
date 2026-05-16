from extensions import db
from datetime import datetime

class JobDescription(db.Model):
    __tablename__ = "job_description"

    id = db.Column(db.Integer, primary_key=True)

    description = db.Column(db.Text, nullable=False)

    job_id = db.Column(
        db.Integer,
        db.ForeignKey("job_post.id")
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
