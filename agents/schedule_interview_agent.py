from langgraph.graph import StateGraph, END
from extensions import db
from langchain_groq import ChatGroq
from models.candidate import Candidate
from models.interview import Interview
from google_auth import get_services
import os
from typing import TypedDict
import datetime
import base64
from email.mime.text import MIMEText


# ================= STATE =================
class InterviewState(TypedDict):
    interview_date: str
    interview_time: str
    candidates: list
    meet_links: dict
    reply: dict

llm = ChatGroq(model="llama-3.1-8b-instant",
               api_key=os.getenv("GROQ_API_KEY"))


# ================= STEP 1 =================
def fetch_shortlisted(state: InterviewState):
    candidates = Candidate.query.all()

    print("\n===== ALL CANDIDATES =====")

    for c in candidates:
        print(c.id, c.Name, c.screening_status)

    shortlisted = Candidate.query.filter_by(
        screening_status="Selected"
    ).all()

    result = []

    for c in shortlisted:
        result.append({
            "id": c.id,
            "name": c.Name,
            "email": c.candidate_email,
            "job_id": c.job_id
        })

    print(f"✅ {len(result)} shortlisted candidates fetched")

    return {"candidates": result}


# ================= STEP 2 =================
def generate_meet_links(state: InterviewState):

    gmail_service, calendar_service = get_services()

    meet_links = {}

    for c in state["candidates"]:

        print("DATE:", state["interview_date"])
        print("TIME:", state["interview_time"])

        start_time = datetime.datetime.strptime(
            f"{state['interview_date']} {state['interview_time']}",
            "%Y-%m-%d %H:%M"
        )

        end_time = start_time + datetime.timedelta(minutes=30)

        event = {
            'summary': 'HireMind AI Interview',
            'description': 'Interview Round',
            'start': {
                'dateTime': start_time.isoformat(),
                'timeZone': 'Asia/Kolkata',
            },
            'end': {
                'dateTime': end_time.isoformat(),
                'timeZone': 'Asia/Kolkata',
            },
            'attendees': [
                {'email': c["email"]}
            ],
            'conferenceData': {
                'createRequest': {
                    'requestId': f"hiremind-{datetime.datetime.now().timestamp()}",
                    'conferenceSolutionKey': {
                        'type': 'hangoutsMeet'
                    }
                }
            }
        }

        event = calendar_service.events().insert(
            calendarId='primary',
            body=event,
            conferenceDataVersion=1
        ).execute()

        print("\n===== EVENT CREATED =====")
        print(event)

        meet_link = ""

        if 'conferenceData' in event:
            entry_points = event['conferenceData'].get('entryPoints', [])

            for entry in entry_points:
                if entry.get('entryPointType') == 'video':
                    meet_link = entry.get('uri')
                    break

        meet_links[c["id"]] = meet_link

        print(f"✅ Meet link for {c['name']}: {meet_link}")

    return {"meet_links": meet_links}


# ================= STEP 3 =================
def save_interviews(state: InterviewState):

    print("\n===== SAVE INTERVIEW STATE =====")
    print(state)

    print("\n===== CANDIDATES =====")
    print(state["candidates"])

    for c in state["candidates"]:

        print("Saving candidate:", c)

        interview = Interview(
            candidate_id=c["id"],
            job_id=c["job_id"],
            interview_date=state["interview_date"],
            interview_time=state["interview_time"],
            google_meet_link=state["meet_links"][c["id"]],
            interviewer_name="Technical Team",
            interview_status="Scheduled"
        )

        db.session.add(interview)

        # update candidate
        candidate = Candidate.query.get(c["id"])
        if candidate:
            candidate.interview_status = "Scheduled"

    db.session.commit()

    print("✅ Interviews saved")

    return {"status": "saved"}


# ================= STEP 4 =================
def generate_email(state: InterviewState):

    reply = {}

    for c in state["candidates"]:

        meet_link = state["meet_links"][c["id"]]

        prompt = f"""
        Dear {c['name']},

        Congratulations! 🎉

        You have been shortlisted for the next round.

        📅 Interview Date: {state['interview_date']}
        ⏰ Time: {state['interview_time']}
        🔗 Google Meet Link: {meet_link}

        Please be available on time.

        Best Regards,  
        TechHire TechnologyS
        """

        response = llm.invoke(prompt)
        reply[c["id"]] = response.content

        print("\n==============================")
        print(f"Candidate: {c['name']}")
        print(f"Email: {c['email']}")
        print(f"Google Meet Link: {meet_link}")
        print("Generated Email:")
        print(response.content)
        print("==============================\n")

    return {"reply": reply}

def send_email(state: InterviewState):
        gmail_service, _ = get_services()

        for c in state["candidates"]:

            body = state["reply"][c["id"]]

            message = MIMEText(body)
            message['to'] = c["email"]
            message['from'] = "techhiretechnology@gmail.com"
            message['subject'] = "Interview Scheduled"

            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

            gmail_service.users().messages().send(
                userId='me',
                body={'raw': raw}
            ).execute()

        print("✅ Emails sent")

        return {"status": "emails_sent"}


# ================= GRAPH =================
builder = StateGraph(InterviewState)

builder.add_node("fetch_shortlisted", fetch_shortlisted)
builder.add_node("generate_meet_links", generate_meet_links)
builder.add_node("save_interviews", save_interviews)
builder.add_node("generate_email", generate_email)
builder.add_node("send_email", send_email)

builder.set_entry_point("fetch_shortlisted")

builder.add_edge("fetch_shortlisted", "generate_meet_links")
builder.add_edge("generate_meet_links", "save_interviews")
builder.add_edge("save_interviews", "generate_email")
builder.add_edge("generate_email", "send_email")
builder.add_edge("send_email", END)

interview_graph = builder.compile()