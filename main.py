from flask import Flask, render_template, request, redirect, jsonify
from agents.job_description import job_description_graph

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("login.html")

@app.route("/hr.html")
def HR_dashborad():
    return render_template("HR.html")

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

        return jsonify({"designation":designation,"technical_skills":technical_skills,"experience_level":experience_level,"job_description":job_description})
    except Exception as e:
        return jsonify({
            "success": False,
            "error":str(e)
        }),500

@app.route("/view_description")
def view_description():
    designation = request.args.get("designation")
    technical_skills = request.args.get("skills")
    experience_level = request.args.get("experience")
    job_description = request.args.get("job_description")

    return render_template(
        "view_description.html",
        designation=designation,
        technical_skills=technical_skills,
        experience_level=experience_level,
        job_description=job_description
    )

if __name__=="__main__":
    app.run(debug=True)