from services.resume_parser import extract_text, extract_email, extract_name, extract_role
from google_auth import get_services
from services.resume_screening import calculate_semantic_score
from models.candidate import Candidate
from models.job_description import JobDescription
from extensions import db
from datetime import datetime
from typing import TypedDict, List
import base64, os

gmail_service, _ = get_services()

class ResumeState(TypedDict):
    messages: List[dict]
    downloaded_files: List[str]

def fetch_resume_emails(state:ResumeState):
    result = gmail_service.users().messages().list(
        userId='me',
        q="has:attachment filename:pdf OR filename:doc OR filename:docx"
    ).execute()

    return{'messages': result.get("messages",[])}

def download_resumes(state: ResumeState):
    os.makedirs("resumes", exist_ok=True)
    downloaded = []

    for msg in state["messages"]:
        message = gmail_service.users().messages().get(
            userId="me",
            id=msg["id"]
        ).execute()

        for part in message["payload"].get("parts", []):
            filename = part.get("filename")

            if filename and filename.lower().endswith((".pdf", ".doc", ".docx")):
                att_id = part["body"]["attachmentId"]

                attachment = gmail_service.users().messages().attachments().get(
                    userId="me",
                    messageId=msg["id"],
                    id=att_id
                ).execute()

                data = base64.urlsafe_b64decode(attachment["data"])
                path = f"resumes/{filename}"

                with open(path, "wb") as f:
                    f.write(data)

                downloaded.append(path)

    return {"downloaded_files": downloaded}

def parse_and_store(state: ResumeState):
    saved_candidates = []

    for file_path in state["downloaded_files"]:
        try:
            text = extract_text(file_path)
            email = extract_email(text)
            name = extract_name(text)
            role = extract_role(text)

            job = JobDescription.query.order_by(JobDescription.id.desc()).first()
           

            candidate = Candidate(
                job_id=job.id,
                Name=name,
                candidate_email=email,
                role_applied=role,
                resume=file_path
            )

            db.session.add(candidate)
            saved_candidates.append(email)

        except Exception as e:
            print("Error processing:", file_path, e)

    db.session.commit()

    return {"saved": saved_candidates}

from langgraph.graph import StateGraph, END

graph = StateGraph(ResumeState)

graph.add_node("fetch_emails", fetch_resume_emails)
graph.add_node("download_resumes", download_resumes)
graph.add_node("parse_store", parse_and_store)

graph.set_entry_point("fetch_emails")
graph.add_edge("fetch_emails", "download_resumes")
graph.add_edge("download_resumes", "parse_store")   
graph.add_edge("parse_store", END)

resume_graph = graph.compile()



