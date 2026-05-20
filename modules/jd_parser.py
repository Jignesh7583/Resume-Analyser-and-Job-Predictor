import re

def parse_jd(jd_text):
   
    text_lower = jd_text.lower()
    job_title = jd_text.split('\n')[0].strip() or "Not specified"
    
    # Expanded skill keywords to match everything in modern data science JDs
    skill_keywords = [
        'python', 'sql', 'excel', 'tableau', 'power bi', 'machine learning', 
        'data analysis', 'analytics', 'statistics', 'reporting', 'dashboard',
        'data visualization', 'data science', 'etl', 'data warehouse',
        'r', 'sas', 'java', 'javascript', 'scala', 'spark', 'hadoop',
        'aws', 'azure', 'gcp', 'docker', 'git', 'api',
        'pandas', 'numpy', 'scipy', 'scikit-learn', 'tensorflow', 'pytorch',
        'jupyter', 'matplotlib', 'seaborn', 'plotly',
        'mysql', 'postgresql', 'mongodb', 'oracle', 'redis', 'nosql',
        'communication', 'leadership', 'teamwork', 'presentation',
        'problem solving', 'critical thinking', 'stakeholder management'
    ]
    
    skills = []
    for skill in skill_keywords:
        if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
            skills.append(skill.title())
    
    if not skills:
        words = re.findall(r'\b[a-z]{3,}\b', text_lower)
        skills = list(set(words[:10]))
    
    experience = "Not specified"
    exp_match = re.search(r'(\d+)\+?\s*(?:to|\-|–)?\s*(\d+)?\s*years?\s*(?:of)?\s*experience', text_lower)
    if exp_match:
        if exp_match.group(2):
            experience = f"{exp_match.group(1)}-{exp_match.group(2)} years"
        else:
            experience = f"{exp_match.group(1)}+ years"
    elif re.search(r'\b(fresher|entry.level|0.years)\b', text_lower):
        experience = "0-1 years (Fresher)"
    
    edu_keywords = ['bachelor', 'master', 'phd', 'mba', 'b.tech', 'm.tech', 'degree', 'diploma']
    education = [e.title() for e in edu_keywords if e in text_lower]
    education = education if education else ["Not specified"]
    
    salary = "Not specified"
    salary_patterns = [
        r'\$\s*(\d+[,\d]*)\s*(?:to|\-|–)\s*\$?\s*(\d+[,\d]*)',
        r'(\d+)k?\s*(?:to|\-|–)\s*(\d+)k?\s*(?:lpa|per\s*annum)',
        r'salary:?\s*\$?\s*(\d+[,\d]*)'
    ]
    for pattern in salary_patterns:
        match = re.search(pattern, text_lower)
        if match:
            if len(match.groups()) > 1 and match.group(2):
                salary = f"{match.group(1)} - {match.group(2)}"
            else:
                salary = match.group(1)
            break
    
    location = "Not specified"
    location_match = re.search(r'location:?\s*([A-Z][a-z]+(?:,?\s+[A-Z][a-z]+)*)', jd_text)
    if location_match:
        location = location_match.group(1).strip()
    elif re.search(r'\b(remote|hybrid|on-site|work\s*from\s*home)\b', text_lower):
        location = re.search(r'\b(remote|hybrid|on-site|work\s*from\s*home)\b', text_lower).group(0).title()
    
    job_type = "Full-Time"
    job_type_keywords = {
        'full-time': ['full.time', 'full time', 'fulltime'],
        'part-time': ['part.time', 'part time', 'parttime'],
        'contract': ['contract', 'contractor'],
        'internship': ['intern', 'internship'],
        'freelance': ['freelance']
    }
    for jt, keywords in job_type_keywords.items():
        if any(kw in text_lower for kw in keywords):
            job_type = jt.title()
            break
    
    company = "Not specified"
    company_match = re.search(r'company:?\s*([A-Z][\w\s&,.]+)', jd_text)
    if company_match:
        company = company_match.group(1).strip()
    
    return {
        "skills": skills,
        "text": jd_text,
        "job_title": job_title,
        "company": company,
        "location": location,
        "job_type": job_type,
        "experience_required": experience,
        "education_required": education,
        "salary_range": salary
    }