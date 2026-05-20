from flask import Flask, render_template, request, flash, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

from modules.resume_parser import parse_resume
from modules.jd_parser import parse_jd
from modules.match_engine import calculate_match
from modules.course_suggester import suggest_courses
from modules.question_generator import generate_questions
from modules.visualization import prepare_chart_data
from modules.company_finder import get_companies_hiring 

app = Flask(__name__)
app.secret_key = "supersecretkey"  

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize Extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = "⚠ Please log in to analyze your resume."

# --- DATABASE MODEL ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create DB tables automatically
with app.app_context():
    db.create_all()

# --- AUTH ROUTES ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash("⚠ Email address already exists. Please log in.")
            return redirect(url_for('register'))
            
        # Hash password for security
        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(name=name, email=email, password=hashed_pw)
        
        db.session.add(new_user)
        db.session.commit()
        
        flash("✅ Registration successful! You can now log in.")
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        # Check if user exists and password matches
        if not user or not check_password_hash(user.password, password):
            flash("⚠ Incorrect email or password. Please try again.")
            return redirect(url_for('login'))
            
        login_user(user)
        return redirect(url_for('index'))
        
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


# --- EXISTING CORE ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
@login_required  # Protects this route!
def analyze():
    try:
        resume_file = request.files.get('resume')
        jd_text = request.form.get('jd_text', '').strip()
        location = request.form.get('location', '').strip()  
        
        if not resume_file or resume_file.filename == '':
            flash("⚠ Please upload a resume file (PDF or DOCX).")
            return redirect(url_for('index'))
        if not jd_text:
            flash("⚠ Please paste a Job Description (JD).")
            return redirect(url_for('index'))

        resume_data = parse_resume(resume_file)
        if 'error' in resume_data:
            flash(resume_data['error'])
            return redirect(url_for('index'))

        jd_data = parse_jd(jd_text)
        match_result = calculate_match(resume_data, jd_data)

        courses = suggest_courses(match_result['missing_skills'])
        questions = generate_questions(resume_data, jd_data)
        chart_data = prepare_chart_data(match_result)
        companies_data = get_companies_hiring(resume_data, jd_data, location or "Remote")

        return render_template(
            'result.html', resume=resume_data, jd=jd_data, match=match_result,
            courses=courses, questions=questions, chart=chart_data, companies=companies_data  
        )

    except Exception as e:
        flash(f"⚠ Something went wrong: {e}")
        return redirect(url_for('index'))

@app.route('/api/get-companies', methods=['POST'])
def api_get_companies():
    try:
        data = request.get_json()
        companies_data = get_companies_hiring(data.get('resume_data', {}), data.get('jd_data', {}), data.get('location', 'Remote'))
        return jsonify({'success': True, 'companies': companies_data}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)