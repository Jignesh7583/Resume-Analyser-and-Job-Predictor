import requests

GEMINI_API_KEY = "AIzaSyDX7rursuo6_1NVKBD7n-_5SvnFR4CRHgQ"  # Replace with your actual key
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

def generate_questions(resume, jd):
    """
    Generate 10 short, concise interview questions via Google Gemini API.
    """
    try:
        # Get skills from resume and JD
        resume_skills = resume.get('skills', [])
        jd_skills = jd.get('skills', [])
        
        # Create prompt for SHORT questions
        prompt = (
            f"Generate 10 SHORT technical interview questions (maximum 15 words each) for a candidate skilled in "
            f"{', '.join(resume_skills)} applying for a role requiring "
            f"{', '.join(jd_skills)}. "
            f"Rules: "
            f"1. Each question MUST be short and direct (maximum 15 words) "
            f"2. No explanations or descriptions "
            f"3. Simple, straightforward questions only "
            f"4. Format: numbered list 1-10 "
            f"5. Focus on key concepts and practical skills"
        )
        
        # Call Gemini API
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }]
        }
        
        response = requests.post(
            f"{GEMINI_API_URL}?key={GEMINI_API_KEY}",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code != 200:
            return []
        
        data = response.json()
        
        if 'candidates' not in data or not data['candidates']:
            return []
        
        text = data['candidates'][0]['content']['parts'][0]['text']
        
        # Parse questions from response
        questions = []
        for line in text.split('\n'):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                # Remove numbering and clean up
                question = line.lstrip('0123456789.-•*) ').strip()
                
                # Only add if it's a valid question
                if question and len(question) > 10:
                    # Truncate if too long (keep first sentence only)
                    if '?' in question:
                        question = question.split('?')[0] + '?'
                    elif '.' in question:
                        question = question.split('.')[0] + '?'
                    
                    # Limit to reasonable length
                    if len(question) > 150:
                        question = question[:147] + '..?'
                    
                    questions.append(question)
        
        return questions[:10]
        
    except Exception as e:
        print(f"Error generating questions: {e}")
        return []