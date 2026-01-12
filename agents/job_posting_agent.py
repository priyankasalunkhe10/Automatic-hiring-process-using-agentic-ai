from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from agents.job_description_agent import job_description_graph
import requests, os
from dotenv import load_dotenv

load_dotenv()

LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN")
LINKEDIN_URN = os.getenv("LINKEDIN_URN")

class PostState(TypedDict):
    job_description: str  
    status: str


def post_to_linkedin(state: PostState):
    job_description = state["job_description"]
    url = 'https://api.linkedin.com/v2/ugcPosts'
    post_data = {
    "author": 'urn:li:person:'+LINKEDIN_URN,
    "lifecycleState": "PUBLISHED",
    "specificContent": {
        "com.linkedin.ugc.ShareContent": {
            "shareCommentary": {
                "text": job_description
            },
            "shareMediaCategory": "NONE"
        }
    },
    "visibility": {
        "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
    }
    }
    headers = {
    'Authorization': f'Bearer {LINKEDIN_ACCESS_TOKEN}',
    'Content-Type': 'application/json',
    'X-Restli-Protocol-Version': '2.0.0'
    }

    response = requests.post(url, headers=headers, json=post_data)

    if response.status_code == 201:
        print("Post shared successfully on LinkedIn!")
    else:
        print("Error:", response.status_code, response.text)

graph = StateGraph(PostState)
graph.add_node("post_to_linkedin", post_to_linkedin)
graph.set_entry_point("post_to_linkedin")
graph.add_edge("post_to_linkedin", END)

job_posting_graph = graph.compile()