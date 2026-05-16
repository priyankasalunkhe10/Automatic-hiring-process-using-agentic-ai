from langchain_groq import ChatGroq
from google_auth import get_services
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
import base64
import os
from email.mime.text import MIMEText

from typing import TypedDict

class ReplyState(TypedDict):
    email: str
    name: str
    position: str
    company: str
    status: str
    reply: str

llm = ChatGroq(model="llama-3.1-8b-instant",
               api_key=os.getenv("GROQ_API_KEY")) 

def generate_reply(state: ReplyState):
    prompt = f"""
    Write a professional email.

    Candidate Name: {state['name']}
    Position: {state['position']}
    Company: {state['company']}

    Inform them that they are shortlisted for the next round (Interview).

    Mention:
    - Congratulations
    - Next steps
    - Keep it formal and short

    """

    response = llm.invoke(prompt)

    return {"reply": response.content}



def send_email(state: ReplyState):

    gmail_service, _ = get_services()

    message = MIMEText(state["reply"])
    message['to'] = state["email"]
    message['from'] = "techhiretechnology@gmail.com"
    message['subject'] = "Regarding Your Job Application"

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

    gmail_service.users().messages().send(
        userId='me',
        body={'raw': raw}
    ).execute()

    return state

builder = StateGraph(ReplyState)

builder.add_node("generate_reply", generate_reply)
builder.add_node("send_email", send_email)

builder.set_entry_point("generate_reply")
builder.add_edge("generate_reply", "send_email")
builder.add_edge("send_email", END)

reply_graph = builder.compile()