from flask import Flask, render_template, request, redirect, jsonify, url_for, session,flash
from flask_bcrypt import Bcrypt
from datetime import datetime
from config import Config
from sqlalchemy import text
from extensions import db , bcrypt

from flask_migrate import Migrate


from agents.job_description_agent import job_description_graph
from agents.job_posting_agent import job_posting_graph

from models.job_post import JobPost
from models.user import User
from models.interview import Interview
from models.candidate import Candidate

from routes.auth_routes import auth_bp
from routes.job_post_routes import job_post_bp
from routes.candidate_routes import candidate_bp
from routes.interview_routes import interview_bp


app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
bcrypt.init_app(app)

migrate = Migrate(app,db)

app.register_blueprint(auth_bp, url_prefix="/api/auth_bp")
app.register_blueprint(job_post_bp, url_prefix="/api/jobposts")
app.register_blueprint(candidate_bp, url_prefix="/api/candidates")
app.register_blueprint(interview_bp, url_prefix="/api/interviews")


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

@app.route('/technical')
def technical_dashboard():
    if "user_id" not in session or session.get("role") != "technical":
        return "<script>alert('Access denied! Login as Technical team.'); window.location.href='/';</script>"
    return render_template('technical.html')

@app.route("/create_job_description", methods = ['POST'])
def create_job_description():
    try:
        data = request.get_json()
        designation = data['designation']
        technical_skills = data['technical_skills']
        experience_level = data['experience_level']

        inputs = {
            "designation":designation,
            "technical_skills":technical_skills,
            "experience_level":experience_level,
            "job_description":""
        }
        
        result = job_description_graph.invoke(inputs)
        job_description = result.get("job_description", "no description generated")
    
        return jsonify({"success": True,"designation":designation,"technical_skills":technical_skills,"experience_level":experience_level,"job_description":job_description})
    except Exception as e:
        return jsonify({
            "success": False,
            "error":str(e)
        }),500
    
@app.route("/post_to_linkedin", methods=["POST"])
def post_to_linkedin_route():
    try:
        data = request.get_json()
        job_id = data["job_id"]
        job_description = data.get("job_description", "")

        if not job_description:
            return jsonify({"success": False, "error": "Job description missing"}), 400

        result = job_posting_graph.invoke({
            "job_description": job_description
            
        })
        job = JobPost.query.get(job_id)
        job.status = "Posted"
        job.posted_on = "LinkedIn"
        job.posting_date = datetime.utcnow()

        db.session.commit()

        return jsonify({
            "success": True,
            "status": result.get("status", "No response from agent.")
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__=="__main__": 
    app.run(debug=True)