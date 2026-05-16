from langgraph.graph import StateGraph, END
from typing import TypedDict
from models.candidate import Candidate
from extensions import db
from langchain_groq import ChatGroq
import os
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.lib.pagesizes import letter

import os


class OfferState(TypedDict):
    candidates:list
    offers:dict
    pdfs: dict


llm = ChatGroq(

    model="llama-3.1-8b-instant",

    api_key=os.getenv("GROQ_API_KEY")

)


def fetch_selected(state):

    candidates = Candidate.query.filter_by(

        final_result="Selected"

    ).all()

    result = []

    for c in candidates:

        result.append({

            "id":c.id,

            "name":c.Name,

            "email":c.candidate_email,

            "role":c.role_applied

        })

    return {

        "candidates":result

    }

def create_offer_pdf(candidate_name, content):

    folder = "static/offers"

    os.makedirs(folder, exist_ok=True)

    safe_name = candidate_name.replace(" ", "_")

    file_path = f"{folder}/{safe_name}.pdf"

    doc = SimpleDocTemplate(

        file_path,

        pagesize=letter

    )

    styles = getSampleStyleSheet()

    story = []

    title = Paragraph(

        "<b>Offer Letter</b>",

        styles['Title']

    )

    story.append(title)

    story.append(Spacer(1, 20))

    para = Paragraph(

        content.replace("\n", "<br/>"),

        styles['BodyText']

    )

    story.append(para)

    doc.build(story)

    return file_path

def generate_offer(state):

    offers = {}

    pdfs = {}

    for c in state["candidates"]:

        prompt = f"""

Create a professional corporate Offer Letter document for the selected candidate.

Design Style:
- Modern HR document
- Official company formatting
- Elegant and professional layout
- White background with subtle blue border
- Bold centered heading: "Offer Letter"
- Realistic corporate letter appearance
- Proper spacing and typography

Company Details:
Company Name: TechHire Technology

Candidate Information:
Candidate Name: {c['name']}
Role: {c['role']}

Include the following sections:

1. Offer Letter Heading

2. Current Date

3. Greeting:
Dear {c['name']},

4. Congratulations paragraph mentioning that the candidate has been selected for the role of {c['role']} at TechHire Technology after successful interview evaluation.

5. Mention:
- joining date
- work location
- salary package
- probation period
- reporting manager
- company policies

6. Add professional paragraph about growth opportunities and company expectations.

7. Required Documents Section:
- Government ID Proof
- Passport Size Photos
- Educational Certificates
- Experience Certificates
- Previous Company Relieving Letter
- Medical Fitness Certificate

8. Closing paragraph:
"We are excited to welcome you to the TechHire Technology team and look forward to your successful career with us."

9. Add:
Thank you,
HR Team
TechHire Technology

10. Signature section:
HR Manager Signature
Candidate Acceptance Signature

Generate highly realistic professional offer letter document with clean typography, A4 page format, soft shadows, and official HR styling.

"""

        response = llm.invoke(prompt)

        offer_text = response.content

        offers[c["id"]] = offer_text

        # CREATE PDF

        pdf_path = create_offer_pdf(

            c["name"],

            offer_text

        )

        pdfs[c["id"]] = pdf_path

        print(f"✅ PDF Created: {pdf_path}")

    return {

        "offers": offers,

        "pdfs": pdfs

    }
def save_offer(state):

    for c in state["candidates"]:

        candidate = Candidate.query.get(

            c["id"]

        )

        candidate.offer_letter = state[
            "offers"
        ][c["id"]]

        candidate.offer_letter_pdf = state[
            "pdfs"
        ][c["id"]]

        candidate.offer_status = "Generated"

    db.session.commit()

    print("✅ Offer Letters Saved")

    return {

        "status": "saved"

    }


# =========================================
# GRAPH
# =========================================

builder = StateGraph(OfferState)

builder.add_node(
    "fetch_selected",
    fetch_selected
)

builder.add_node(
    "generate_offer",
    generate_offer
)

builder.add_node(
    "save_offer",
    save_offer
)

builder.set_entry_point(
    "fetch_selected"
)

builder.add_edge(
    "fetch_selected",
    "generate_offer"
)

builder.add_edge(
    "generate_offer",
    "save_offer"
)

builder.add_edge(
    "save_offer",
    END
)

offer_graph = builder.compile()