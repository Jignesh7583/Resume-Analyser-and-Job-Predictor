import os
import base64
import requests
import re
import pdfplumber
import docx2txt

# RapidAPI Configuration
RAPIDAPI_KEY2 = os.getenv('RAPIDAPI_KEY2') # Separate key for resume parsing to avoid hitting limits
RAPIDAPI_HOST = "resume-parsing-api2.p.rapidapi.com"
RAPIDAPI_URL = "https://resume-parsing-api2.p.rapidapi.com/processDocument"

def extract_text_fallback(file):
    """Fallback text extraction to catch skills the API misses"""
    text = ""
    filename = file.filename.lower()
    try:
        file.seek(0)
        if filename.endswith('.pdf'):
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
        elif filename.endswith('.docx'):
            text = docx2txt.process(file)
        else:
            text = file.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(f"Fallback extraction error: {e}")
    
    file.seek(0) # Reset file pointer for the API
    return text.lower()

def get_manual_skills(text_lower):
    """Manually search for hard skills in the raw text"""
    skill_keywords = [
        'python', 'sql', 'excel', 'tableau', 'power bi', 'machine learning', 
        'data analysis', 'analytics', 'statistics', 'reporting', 'dashboard',
        'data visualization', 'data science', 'etl', 'data warehouse',
        'pandas', 'numpy', 'scipy', 'scikit-learn', 'tensorflow', 'pytorch',
        'jupyter', 'matplotlib', 'seaborn', 'plotly', 'git', 'aws', 'azure', 'gcp',
        'mysql', 'postgresql', 'mongodb', 'docker', 'kubernetes', 'java', 'c++'
    ]
    
    found_skills = []
    for skill in skill_keywords:
        if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
            found_skills.append(skill.title())
    return found_skills

def parse_resume(file):
    try:
        # 1. Get raw text fallback FIRST to catch missing skills
        raw_text = extract_text_fallback(file)
        manual_skills = get_manual_skills(raw_text)

        # 2. Process with RapidAPI
        file.seek(0)
        file_content = file.read()
        encoded_file = base64.b64encode(file_content).decode('utf-8')
        
        filename = file.filename.lower()
        mime_types = {
            '.pdf': 'application/pdf',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.doc': 'application/msword'
        }
        mime_type = mime_types.get(os.path.splitext(filename)[1].lower(), 'application/pdf')
        
        payload = {
            "extractionDetails": {
                "name": "Resume - Extraction",
                "language": "English",
                "fields": [
                    {"key": "personal_info", "type": "object", "properties": [
                        {"key": "name", "type": "string"},
                        {"key": "email", "type": "string"},
                        {"key": "phone", "type": "string"}
                    ]},
                    {"key": "work_experience", "type": "array", "items": {"type": "object", "properties": [
                        {"key": "start_date", "type": "string"},
                        {"key": "end_date", "type": "string"}
                    ]}},
                    {"key": "education", "type": "array", "items": {"type": "object", "properties": [
                        {"key": "title", "type": "string"}
                    ]}},
                    {"key": "skills", "type": "array", "items": {"type": "string"}}
                ]
            },
            "file": f"data:{mime_type};base64,{encoded_file}"
        }
        
        headers = {
            "x-rapidapi-key": RAPIDAPI_KEY2,
            "x-rapidapi-host": RAPIDAPI_HOST,
            "Content-Type": "application/json"
        }
        
        response = requests.post(RAPIDAPI_URL, json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            personal_info = result.get("personal_info", {})
            
            # 3. MERGE API Skills + Manual Skills to guarantee nothing is missed!
            api_skills = result.get("skills", [])
            combined_skills = list(set(api_skills + manual_skills))
            
            return {
                "name": personal_info.get("name", "Unknown"),
                "email": personal_info.get("email", None),
                "phone": personal_info.get("phone", None),
                "skills": combined_skills,
                "education": result.get("education", []),
                "work_experience": result.get("work_experience", [])
            }
        else:
            return {"error": f"API returned {response.status_code}", "details": response.text}
            
    except Exception as e:
        return {"error": f"Failed to parse resume: {str(e)}"}