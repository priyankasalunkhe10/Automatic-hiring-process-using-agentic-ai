from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = [
    "https://mail.google.com/",
    "https://www.googleapis.com/auth/calendar"
]

def get_services():
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    gmail_service = build("gmail", "v1", credentials=creds)
    calendar_service = build("calendar", "v3", credentials=creds)

    return gmail_service, calendar_service