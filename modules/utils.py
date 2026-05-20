import re
from fpdf import FPDF

def clean_text(text):
    return re.sub(r'\s+', ' ', text.strip())

def save_report(filename, data):
    """Generate a simple PDF report with analysis summary"""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    pdf.cell(200, 10, txt="Resume Analysis Report", ln=True, align='C')
    pdf.ln(10)

    score = data.get('score', 0)
    matched = data.get('matched', [])
    if not isinstance(matched, list):
        matched = []
    missing_skills = data.get('missing_skills', [])
    if not isinstance(missing_skills, list):
        missing_skills = []

    pdf.multi_cell(0, 10, txt=f"Match Score: {score}%")
    pdf.multi_cell(0, 10, txt=f"Matched Skills: {', '.join(matched)}")
    pdf.multi_cell(0, 10, txt=f"Missing Skills: {', '.join(missing_skills)}")

    pdf.output(filename)
    return filename
