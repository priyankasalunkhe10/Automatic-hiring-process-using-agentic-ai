from flask import Flask, render_template, request, redirect, jsonify, url_for, session,flash
from flask_bcrypt import Bcrypt
from datetime import datetime
from config import Config
from sqlalchemy import text
from extensions import db , bcrypt
from flask_migrate import Migrate
from flask import send_from_directory
from flask import send_file


from agents.job_description_agent import job_description_graph
from agents.job_posting_agent import job_posting_graph
from agents.resume_extractor_agent import resume_graph
from agents.reply_email_agent import reply_graph
from agents.schedule_interview_agent import interview_graph
from agents.generate_offer_agent import (offer_graph)
from agents.send_offer_agent import (send_offer_graph)

from routes.job_description_routes import job_description_bp
from routes.auth_routes import auth_bp
from routes.job_post_routes import job_post_bp
from routes.candidate_routes import candidate_bp
from routes.interview_routes import interview_bp

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)
bcrypt.init_app(app)

from models.user import User
from models.job_post import JobPost
from models.job_description import JobDescription
from models.candidate import Candidate
from models.interview import Interview


with app.app_context():
    db.create_all()

app.register_blueprint(auth_bp, url_prefix="/api/auth_bp")
app.register_blueprint(job_description_bp, url_prefix="/api/job_description_bp")
app.register_blueprint(job_post_bp, url_prefix="/api/job_post_bp")
app.register_blueprint(candidate_bp, url_prefix="/api/candidate_bp")
app.register_blueprint(interview_bp, url_prefix="/api/interview")


@app.route('/')
def home():
    return render_template("home.html")

@app.route("/hr")
def HR_dashborad():
    if 'user_id' not in session or session.get('role') != 'hr':
        return "<script>alert('Access denied! Please login as HR first.'); window.location.href='/';</script>"
    return render_template('HR.html')

@app.route("/hr/dashboard")
def hr_dashboard():
    return render_template("HR_dashboard.html")

@app.route("/hr/resumes")
def view_resumes_page():
    return render_template("resumes.html")

@app.route('/resumes/<path:filename>')
def get_resume(filename):
    return send_from_directory('resumes', filename)

@app.route("/hr/shortlisted")
def shortlisted_page():
    return render_template("shortlisted_resume.html")

@app.route('/technical')
def technical_dashboard():
    if "user_id" not in session or session.get("role") != "technical":
        return "<script>alert('Access denied! Login as Technical team.'); window.location.href='/';</script>"
    candidates = Interview.query.all()
    return render_template('technical_team.html', candidates=candidates)


@app.route("/create_job_description", methods = ['POST'])
def create_job_description():
    try:
        data = request.get_json()
        designation = data['designation']
        technical_skills = data['technical_skills']
        experience_level = data['experience_level']
    

        hr = User.query.filter_by(email=data.get("hr_username")).first()
        if not hr:
            return jsonify({"success": False, "error": "HR not found"}), 404

        inputs = {
            "designation":designation,
            "technical_skills":technical_skills,
            "experience_level":experience_level,
            "job_description":""
        }
        
        result = job_description_graph.invoke(inputs)
        job_description = result.get("job_description")

        job = JobPost(
            designation=designation,
            technical_skills=technical_skills,
            experience_level=experience_level,
            hr_id=hr.id   
        )
        db.session.add(job)
        db.session.commit()

        jd = JobDescription(
            job_id=job.id,
            description=job_description
        )
        db.session.add(jd)
        db.session.commit()

        return jsonify({"success": True,"job_id": job.id, "job_description":job_description})
    except Exception as e:
        return jsonify({
            "success": False,
            "error":str(e)
        }),500
    
@app.route("/post_to_linkedin", methods=["POST"])
def post_to_linkedin_route():
    try:
        data = request.get_json()
        job_id = data.get("job_id")

        job = db.session.get(JobDescription, job_id)
        if not job:
            return jsonify({"success": False, "error": "Invalid job id"}), 404

        if not job.description:
            return jsonify({"success": False, "error": "Job description missing"}), 400
        result = job_posting_graph.invoke({
            "job_description": job.description    
        })

        if not job:
            return jsonify({"success": False, "error": "Invalid job id"}), 404
    
        job.status = "Posted"
        job.posted_on = "LinkedIn"
        job.posting_date = datetime.utcnow()

        db.session.commit()

        return jsonify({
            "success": True,
            "status": "Job successfully posted on LinkedIn"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/extract_resumes", methods=["POST"])
def extract_resumes():
    result = resume_graph.invoke({"messages": [], "downloaded_files": []})
    return jsonify({
       "success": True,
        "saved": result.get("saved", [])
    })

@app.route('/send_reply', methods=['POST'])
def send_bulk_replies():

    latest_job = JobDescription.query.order_by(JobDescription.id.desc()).first()

    if not latest_job:
        return jsonify({"error": "No job found"}), 404

    candidates = Candidate.query.filter_by(job_id=latest_job.id).all()

    if not candidates:
        return jsonify({"error": "No candidates found"}), 404

    results = []

    for c in candidates:

        if c.screening_status != "Selected":
            continue

        candidate_data = {
            "email": c.candidate_email,
            "name": c.Name,
            "status": c.screening_status,
            "position": c.role_applied,  
            "company": "TechHire Technology"
        }

        result = reply_graph.invoke(candidate_data)

        results.append({
            "email": c.candidate_email,
            "status": c.screening_status
        })

    return jsonify({
        "message": "Emails sent to selected candidates only",
        "data": results
    })

@app.route('/schedule-interview', methods=['POST'])
def schedule_all():

    data = request.json

    result = interview_graph.invoke({
        "interview_date": data["interview_date"],
        "interview_time": data["interview_time"]
    })

    return jsonify({
        "message": "All interviews scheduled"
    })

@app.route("/submit-feedback", methods=["POST"])
def submit_feedback():

    data = request.json

    interview = Interview.query.get(
        data["id"]
    )

    marks = int(data["marks"])

    interview.feedback = marks

    # FINAL RESULT LOGIC

    candidate = Candidate.query.get(
        interview.candidate_id
    )

    if marks >= 7:

        candidate.final_result = "Selected"

    else:

        candidate.final_result = "Rejected"

    db.session.commit()

    return jsonify({
        "message":"Result Saved"
    })


@app.route(
    "/generate-offers",
    methods=["POST"]
)
def generate_offers():

    offer_graph.invoke({})

    return jsonify({

        "message":
        "Offer Letters Generated"

    })

@app.route("/offer-details")
def offer_details():

    candidates = Candidate.query.filter_by(
        final_result="Selected"
    ).all()

    return render_template(

        "offer_details.html",

        candidates=candidates

    )

@app.route("/view-offer/<int:id>")
def view_offer(id):

    candidate = Candidate.query.get(id)

    if not candidate:

        return "Candidate not found"

    pdf_path = candidate.offer_letter_pdf

    return send_file(

        candidate.offer_letter_pdf,

        as_attachment=False

    )



@app.route(
    "/send-offers",
    methods=["POST"]
)
def send_offers():

    send_offer_graph.invoke({})

    return jsonify({

        "message":
        "Offer Letters Sent"

    })

if __name__=="__main__": 
    app.run(debug=True)