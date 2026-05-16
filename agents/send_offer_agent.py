# =========================================
# send_offer_agent.py
# =========================================

from langgraph.graph import StateGraph, END
from typing import TypedDict

from models.candidate import Candidate
from extensions import db

from google_auth import get_services

import base64

from email.mime.text import MIMEText

from email.mime.multipart import MIMEMultipart

from email.mime.base import MIMEBase

from email import encoders


# =========================================
# STATE
# =========================================

class EmailState(TypedDict):

    candidates: list


# =========================================
# FETCH GENERATED OFFERS
# =========================================

def fetch_generated_offers(state):

    candidates = Candidate.query.filter_by(

        offer_status="Generated"

    ).all()

    result = []

    for c in candidates:

        result.append({

            "id": c.id,

            "name": c.Name,

            "email": c.candidate_email,

            "pdf": c.offer_letter_pdf

        })

    print(f"✅ {len(result)} offers ready to send")

    return {

        "candidates": result

    }


# =========================================
# SEND EMAIL WITH PDF
# =========================================

def send_offer_email(state):

    gmail_service, _ = get_services()

    for c in state["candidates"]:

        message = MIMEMultipart()

        message['to'] = c["email"]

        message['from'] = (
            "techhiretechnology@gmail.com"
        )

        message['subject'] = (
            "Offer Letter - TechHire Technology"
        )

        body = f"""

        Dear {c['name']},

        Congratulations!

        We are pleased to offer you
        a position at TechHire Technology.

        Please find attached
        your official offer letter.

        Regards,
        HR Team
        TechHire Technology

        """

        message.attach(

            MIMEText(body, 'plain')

        )

        # =====================================
        # ATTACH PDF
        # =====================================

        pdf_path = c["pdf"]

        with open(pdf_path, "rb") as f:

            part = MIMEBase(

                'application',

                'octet-stream'

            )

            part.set_payload(f.read())

        encoders.encode_base64(part)

        filename = pdf_path.split("/")[-1]

        part.add_header(

            'Content-Disposition',

            f'attachment; filename={filename}'

        )

        message.attach(part)

        raw = base64.urlsafe_b64encode(

            message.as_bytes()

        ).decode()

        gmail_service.users().messages().send(

            userId='me',

            body={'raw': raw}

        ).execute()

        # UPDATE STATUS

        candidate = Candidate.query.get(
            c["id"]
        )

        candidate.offer_status = "Sent"

        print(f"✅ Email sent to {c['email']}")

    db.session.commit()

    return {

        "status": "emails_sent"

    }


# =========================================
# GRAPH
# =========================================

builder = StateGraph(EmailState)

builder.add_node(
    "fetch_generated_offers",
    fetch_generated_offers
)

builder.add_node(
    "send_offer_email",
    send_offer_email
)

builder.set_entry_point(
    "fetch_generated_offers"
)

builder.add_edge(
    "fetch_generated_offers",
    "send_offer_email"
)

builder.add_edge(
    "send_offer_email",
    END
)

send_offer_graph = builder.compile()