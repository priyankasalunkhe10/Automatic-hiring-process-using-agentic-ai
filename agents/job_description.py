from typing import TypedDict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv
import requests

load_dotenv()

LINKEDIN_ACCESS_TOKEN = 'AQUsaAvrBHtyY1gRLBki4Lg2J5QsB19qeATBMMj0BfZ9ZEWHGbWumE1WMPX6bx8UJnjv2awxnMBlA1MAkPapAiXSty7IWmbLQmaBIRZwWX96UjAPTqWxRe7KgbTZzu6P1KiYxiiss1xNItJCjxtCl3ngMw3g91dAapfiBAH3b7Ufel7WcFsHnwwuG50RCoa6qWLTAQYm4E61o_xsbrVG4z9g6QN8xKGl6CQeogVpPi6p19twzLJZ1cTJ3EfpRCiUhK4CfEKMTlbJU0e8dEWg4WOqehs-_9b2AZ-HSbkwdfBkG76OUhnZYqTEoBjqAX-NMid9HwgIEO5NXDKD638LE7_gBT4b-A'
LINKEDIN_URN = 'YiP2qsmHCL'

class JobState(TypedDict):
    designation: str
    technical_skills: str
    experience_level: str
    job_description: str


llm = ChatOpenAI(model="gpt-4o-mini")  


def create_job_description(state: JobState):
    """Node to generate the job description using llm"""

    try:
        prompt = ChatPromptTemplate.from_template(
            """
                You are a professional HR assistant at TechHire Techonology, responsible for writing 
                well-structured, engaging job descriptions for Naukri.com postings.

                Create a concise, polished job description using the details below:
                - Designation: {designation}
                - Experience Level: {experience_level}
                - Technical Skills: {technical_skills}

                Follow this structure and format (use bullet points where suitable):

                Job Title: <designation>

                Experience Level: <experience_level>

                Technical Skills:
                - List the key technical skills (based on {technical_skills} input)

                Roles and Responsibilities:
                - List 5 to 7 professional and realistic responsibilities for this role.
                - Use clear, formal, and direct action verbs (e.g., Develop, Design, Collaborate, Optimize).
                - Avoid generic statements like “Work on projects.”

                Guidelines:
                - Keep it under 200 words.
                - Maintain a corporate and professional tone.
                - Avoid markdown (** or ##).
                - Return clean, plain text — ready to display on a web page.
                - Do not include company overview, benefits, or call to action.
                - The final result should look like a real job posting format, not a paragraph.
            """
        )

        chain = prompt | llm
        response = chain.invoke({
            "designation": state["designation"],
            "technical_skills": state["technical_skills"],
            "experience_level": state["experience_level"]
        })

        return {**state,"job_description":response.content.strip()}
    
    except Exception as e:
        return {**state, "job_description":f"Error generating job description:{e}"}
    
def post_JD_to_linkedin(job_description):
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

graph = StateGraph(JobState)
graph.add_node("create_job_description", create_job_description)
graph.add_node("post_JD_to_linkedin", post_JD_to_linkedin)
graph.set_entry_point("create_job_description")
graph.add_edge("create_job_description","post_JD_to_linkedin")
graph.add_edge("post_JD_to_linkedin",END)

job_description_graph = graph.compile()