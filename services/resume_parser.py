import re, pdfplumber, docx

def extract_text(file):
    text = ""

    if file.endswith(".pdf"):
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

    elif file.endswith(".docx"):
        doc = docx.Document(file)
        text = "\n".join(p.text for p in doc.paragraphs)

    return text.strip()

def extract_email(text):
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    return match.group(0) if match else "Not Found"

def extract_name(text):
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    for line in lines[:5]: 
        if "@" in line or any(char.isdigit() for char in line):
            continue

        if len(line.split()) <= 4:  
            return line

    return "Not Found"    

def extract_role(text):
    roles = [
        "data scientist", "machine learning engineer",
        "software engineer", "backend developer",
        "frontend developer", "full stack developer",
        "analyst", "intern", "developer"
    ]

    text_lower = text.lower()

    for role in roles:
        if role in text_lower:
            return role.title()

    return "Not Specified"
