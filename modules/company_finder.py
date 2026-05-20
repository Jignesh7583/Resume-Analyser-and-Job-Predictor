import requests
import os

# Using the same RapidAPI key you already have in resume_parser.py
RAPIDAPI_KEY = "202affb9afmshd498ede4ed2839bp15c59ajsnd2a0fbc2f2e0"
JSEARCH_API_URL = "https://jsearch.p.rapidapi.com/search"

def get_companies_hiring(resume_data, jd_data, location="", num_results=10):
    """Get companies hiring for user's domain using JSearch API (Google for Jobs)"""
    
    job_role = detect_job_role(jd_data, resume_data)
    
    # Force Indian context if no location is provided or if it's "Remote"
    search_location = location
    if not search_location or search_location.lower() in ['remote', 'anywhere', 'worldwide', '']:
        search_location = "India"
        
    companies = search_jsearch(job_role, search_location, num_results)
    
    return {
        'job_role': job_role,
        'location': search_location,
        'companies': companies,
        'total_companies': len(companies)
    }

def detect_job_role(jd_data, resume_data):
    """Detect job role from JD or resume"""
    job_role = jd_data.get('job_title', 'Not specified')
    
    if job_role and job_role != 'Not specified':
        job_role = job_role.replace('Job Title:', '').strip()
    
    if not job_role or job_role == 'Not specified':
        skills = [s.lower() for s in jd_data.get('skills', [])]
        
        if any(s in skills for s in ['python', 'sql', 'excel', 'tableau', 'power bi', 'analytics']):
            job_role = 'Data Analyst'
        elif any(s in skills for s in ['machine learning', 'data science', 'deep learning', 'ai']):
            job_role = 'Data Scientist'
        elif any(s in skills for s in ['react', 'node', 'full stack', 'mern']):
            job_role = 'Full Stack Developer'
        else:
            job_role = 'Software Engineer'
    
    return job_role

def search_jsearch(job_role, location, num_results=10):
    """Search using JSearch API (Aggregates Naukri, LinkedIn India, etc.)"""
    
    # Construct a highly targeted query for the Indian Market
    query = f"{job_role} in {location}"
    print(f"🔍 Searching JSearch for: '{query}'")
    
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }
    
    querystring = {
        "query": query,
        "page": "1",
        "num_pages": "1",
        "date_posted": "week", # Only get fresh jobs
        "country": "in" # Force India region
    }
    
    try:
        response = requests.get(JSEARCH_API_URL, headers=headers, params=querystring, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            jobs = data.get('data', [])
            
            if not jobs:
                print("⚠️ JSearch returned no jobs.")
                return generate_smart_dummy_data(job_role, location, num_results)
                
            companies = []
            seen = set()
            
            for job in jobs:
                company_name = job.get('employer_name', 'N/A')
                
                # Filter out duplicates
                if company_name in seen or company_name == 'N/A':
                    continue
                seen.add(company_name)
                
                # Clean up Location string
                job_city = job.get('job_city')
                job_state = job.get('job_state')
                loc_str = "India"
                if job_city and job_state:
                    loc_str = f"{job_city}, {job_state}"
                elif job_city:
                    loc_str = f"{job_city}, India"
                
                # Format Salary (handling Indian Rupees / Lakhs)
                min_sal = job.get('job_min_salary')
                max_sal = job.get('job_max_salary')
                currency = job.get('job_salary_currency', 'INR')
                salary_str = "Not Disclosed"
                
                if min_sal and max_sal:
                    if currency == 'USD':
                        salary_str = f"${min_sal:,.0f} - ${max_sal:,.0f}"
                    else:
                        salary_str = f"₹{min_sal:,.0f} - ₹{max_sal:,.0f}"
                
                # Clean up date format
                posted_date = job.get('job_posted_at_datetime_utc', '')
                clean_date = posted_date[:10] if posted_date else 'Recently'
                
                companies.append({
                    'company_name': company_name,
                    'job_title': job.get('job_title', 'N/A'),
                    'location': loc_str,
                    'salary': salary_str,
                    'contract_type': job.get('job_employment_type', 'FULLTIME').replace('_', ' ').title(),
                    'posted_date': clean_date,
                    'apply_link': job.get('job_apply_link', '#')
                })
                
                if len(companies) >= num_results:
                    break
                    
            print(f"✅ Extracted {len(companies)} Indian companies from JSearch!")
            return companies
            
        elif response.status_code == 429:
            print("❌ JSearch Rate Limit Exceeded!")
        elif response.status_code == 403:
            print("❌ JSearch API Key invalid or not subscribed.")
        else:
            print(f"⚠️ JSearch API Error: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ JSearch Request Failed: {e}")
        
    # Fallback to Indian dummy data if API limit is reached
    return generate_smart_dummy_data(job_role, location, num_results)

def generate_smart_dummy_data(job_role, location, num_results):
    """Fallback Indian Dummy Data if API limit is reached"""
    print("💡 Using Fallback Indian Data")
    
    company_map = {
        'Data Analyst': ['TCS', 'Infosys', 'Wipro', 'Fractal Analytics', 'Mu Sigma', 'Accenture India', 'Genpact'],
        'Software Engineer': ['Zoho', 'Freshworks', 'Flipkart', 'Paytm', 'Swiggy', 'Zomato', 'Cred'],
        'Data Scientist': ['Tiger Analytics', 'LatentView', 'Reliance Jio', 'Ola', 'Myntra', 'MakeMyTrip']
    }
    
    companies_list = None
    for key in company_map:
        if key.lower() in job_role.lower():
            companies_list = company_map[key]
            break
            
    if not companies_list:
        companies_list = ['Tech Mahindra', 'HCL Technologies', 'Mindtree', 'L&T Infotech', 'Cognizant']
        
    companies = []
    for i, company in enumerate(companies_list[:num_results], 1):
        companies.append({
            'company_name': company,
            'job_title': f'{job_role}',
            'location': 'Bangalore, India' if i % 2 == 0 else 'Hyderabad, India',
            'salary': f'₹{6 + i}L - ₹{12 + i}L PA',
            'contract_type': 'Full Time',
            'posted_date': f'Recently',
            'apply_link': f'https://www.naukri.com/jobs-in-india'
        })
    return companies