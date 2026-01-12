from typing import TypedDict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv
import requests, os

load_dotenv()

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

                Application Instructions:
                - Interested candidates can send their resume directly to: aaru30440@gmail.com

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
    

graph = StateGraph(JobState)
graph.add_node("create_job_description", create_job_description)
graph.set_entry_point("create_job_description")
graph.add_edge("create_job_description",END)


job_description_graph = graph.compile()