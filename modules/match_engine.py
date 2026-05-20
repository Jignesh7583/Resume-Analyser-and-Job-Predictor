import re

def clean_skill_list(skills):
    """Removes parenthesis, splits by comma, and cleans strings"""
    cleaned = []
    for s in skills:
        if not s: continue
        # Strip out parentheses and brackets
        s = re.sub(r'[\(\)\[\]]', '', s)
        # Split by comma just in case the API returned "Pandas, Numpy" as one string
        parts = [p.strip().lower() for p in s.split(',')]
        cleaned.extend([p for p in parts if p])
    # Remove duplicates
    return list(set(cleaned))

def calculate_match(resume, jd):
    
    # Use our new cleaner function
    resume_skills = clean_skill_list(resume.get("skills", []))
    jd_skills = clean_skill_list(jd.get("skills", []))
    
    if not resume_skills or not jd_skills:
        return {
            "score": 0, "matched": [], "missing_skills": jd_skills,
            "note": "Insufficient data to compute similarity"
        }
    
    matched = []
    missing = []
    
    for jd_skill in jd_skills:
        if jd_skill in resume_skills:
            matched.append(jd_skill)
        elif any(is_skill_match(jd_skill, res_skill) for res_skill in resume_skills):
            matched.append(jd_skill)
        else:
            missing.append(jd_skill)
    
    overlap_ratio = len(matched) / len(jd_skills) if jd_skills else 0
    
    experience_score = check_experience_match(
        resume.get('work_experience', []),
        jd.get('experience_required', 'Not specified')
    )
    
    education_score = check_education_match(
        resume.get('education', []),
        jd.get('education_required', [])
    )
    
    final_score = (overlap_ratio * 60 + (experience_score / 100) * 25 + (education_score / 100) * 15)
    
    note = f"Skills Match: {round(overlap_ratio*100, 1)}%, Experience: {round(experience_score, 1)}%, Education: {round(education_score, 1)}%"
    
    return {
        "score": round(final_score, 2),
        "matched": [s.title() for s in matched], # Capitalize for pretty UI
        "missing_skills": [s.title() for s in missing],
        "note": note
    }

def is_skill_match(jd_skill, resume_skill):
    skill_relationships = {
        'python': ['python', 'py'],
        'java': ['java', 'j2ee', 'spring'],
        'javascript': ['javascript', 'js', 'node', 'react', 'angular', 'vue'],
        'sql': ['sql', 'mysql', 'postgresql', 'oracle', 'database'],
        'data analysis': ['data analysis', 'analytics', 'analysis'],
        'analytics': ['analytics', 'data analytics', 'data analysis', 'analysis'],
        'statistics': ['statistics', 'statistical', 'stats'],
        'data science': ['data science', 'data scientist', 'ml', 'machine learning'],
        'machine learning': ['machine learning', 'ml', 'ai', 'deep learning'],
        'power bi': ['power bi', 'powerbi', 'bi', 'dashboard'],
        'aws': ['aws', 'amazon web services', 'cloud'],
        'azure': ['azure', 'microsoft azure', 'cloud'],
        'gcp': ['gcp', 'google cloud', 'cloud'],
        'scikit-learn': ['scikit-learn', 'scikit learn', 'sklearn'], # Added explicit handler
        'communication': ['communication', 'presentation', 'storytelling'],
        'problem solving': ['problem solving', 'analytical thinking']
    }
    
    for key, related_skills in skill_relationships.items():
        if jd_skill == key or jd_skill in related_skills:
            if resume_skill == key or resume_skill in related_skills:
                return True
    
    # Strip hyphens for better substring matching (e.g., scikit-learn vs scikit learn)
    jd_clean = jd_skill.replace('-', ' ')
    res_clean = resume_skill.replace('-', ' ')
    
    if jd_clean in res_clean or res_clean in jd_clean:
        return True
    
    return False

def check_experience_match(resume_experience, jd_experience_required):
    if jd_experience_required == "Not specified": return 100
    jd_years_match = re.search(r'(\d+)', str(jd_experience_required))
    if not jd_years_match: return 100
    
    jd_years = int(jd_years_match.group(1))
    total_years = 0
    
    for exp in resume_experience:
        start = exp.get('start_date', '') if isinstance(exp, dict) else ''
        end = exp.get('end_date', '') if isinstance(exp, dict) else ''
        start_year = re.search(r'(\d{4})', str(start))
        end_year = re.search(r'(\d{4})', str(end))
        
        if start_year and end_year:
            total_years += max(0, int(end_year.group(1)) - int(start_year.group(1)))
        elif start_year:
            total_years += max(0, 2025 - int(start_year.group(1)))
            
    if total_years >= jd_years: return 100
    return (total_years / jd_years) * 100 if jd_years > 0 else 0

def check_education_match(resume_education, jd_education_required):
    if not jd_education_required or jd_education_required == ["Not specified"]: return 100
    
    education_levels = {
        'diploma': 1, 'associate': 1, 'bachelor': 2, 'b.tech': 2, 'b.e': 2, 'bsc': 2,
        'master': 3, 'm.tech': 3, 'm.e': 3, 'msc': 3, 'phd': 4, 'doctorate': 4
    }
    
    resume_level = 0
    for edu in resume_education:
        edu_title = edu.get('title', '').lower() if isinstance(edu, dict) else str(edu).lower()
        for name, val in education_levels.items():
            if name in edu_title: resume_level = max(resume_level, val)
            
    required_level = 0
    for edu in jd_education_required:
        edu_lower = str(edu).lower()
        for name, val in education_levels.items():
            if name in edu_lower: required_level = max(required_level, val)
            
    if resume_level >= required_level: return 100
    elif resume_level == required_level - 1: return 70
    elif resume_level > 0: return 40
    return 0