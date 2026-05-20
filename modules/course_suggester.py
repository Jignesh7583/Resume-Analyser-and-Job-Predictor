import os

import requests
import re

COURSE_DATABASE = {
    'python': [
        {'title': 'Python for Beginners', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/python', 'level': 'Beginner', 'free': True},
        {'title': 'Python Programming', 'platform': 'freeCodeCamp', 'url': 'https://www.youtube.com/watch?v=rfscVS0vtbw', 'level': 'Beginner', 'free': True}
    ],
    'java': [
        {'title': 'Java Programming Basics', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/java-programming', 'level': 'Beginner', 'free': True},
        {'title': 'Java Tutorial for Beginners', 'platform': 'YouTube', 'url': 'https://www.youtube.com/watch?v=eIrMbAQSU34', 'level': 'Beginner', 'free': True}
    ],
    'javascript': [
        {'title': 'JavaScript Basics', 'platform': 'freeCodeCamp', 'url': 'https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/', 'level': 'Beginner', 'free': True}
    ],
    'sql': [
        {'title': 'SQL for Data Science', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/sql-for-data-science', 'level': 'Beginner', 'free': True},
        {'title': 'SQL Tutorial - Full Course', 'platform': 'freeCodeCamp', 'url': 'https://www.youtube.com/watch?v=HXV3zeQKqGY', 'level': 'Beginner', 'free': True}
    ],
    'statistics': [
        {'title': 'Statistics Fundamentals', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/statistical-inference', 'level': 'Beginner', 'free': True}
    ],
    'data analysis': [
        {'title': 'Data Analysis with Python', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/data-analysis-with-python', 'level': 'Intermediate', 'free': True},
        {'title': 'Google Data Analytics Certificate', 'platform': 'Coursera', 'url': 'https://www.coursera.org/professional-certificates/google-data-analytics', 'level': 'Beginner', 'free': True}
    ],
    'machine learning': [
        {'title': 'Machine Learning by Andrew Ng', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/machine-learning', 'level': 'Intermediate', 'free': True},
        {'title': 'ML Crash Course', 'platform': 'Google', 'url': 'https://developers.google.com/machine-learning/crash-course', 'level': 'Beginner', 'free': True}
    ],
    'data science': [
        {'title': 'Data Science Fundamentals', 'platform': 'Coursera', 'url': 'https://www.coursera.org/specializations/data-science', 'level': 'Beginner', 'free': True}
    ],
    'power bi': [
        {'title': 'Power BI Tutorial', 'platform': 'YouTube', 'url': 'https://www.youtube.com/watch?v=AGrl-H87pRU', 'level': 'Beginner', 'free': True}
    ],
    'tableau': [
        {'title': 'Tableau Fundamentals', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/data-visualization-tableau', 'level': 'Beginner', 'free': True}
    ],
    'excel': [
        {'title': 'Excel Skills for Business', 'platform': 'Coursera', 'url': 'https://www.coursera.org/specializations/excel', 'level': 'Beginner', 'free': True},
        {'title': 'Excel Tutorial', 'platform': 'YouTube', 'url': 'https://www.youtube.com/watch?v=rwbho0CgEAE', 'level': 'Beginner', 'free': True}
    ],
    'aws': [
        {'title': 'AWS Fundamentals', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/aws-fundamentals-going-cloud-native', 'level': 'Beginner', 'free': True}
    ],
    'docker': [
        {'title': 'Docker Tutorial', 'platform': 'YouTube', 'url': 'https://www.youtube.com/watch?v=fqMOX6JJhGo', 'level': 'Beginner', 'free': True}
    ],
    'communication': [
        {'title': 'Communication Skills', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/wharton-communication-skills', 'level': 'Beginner', 'free': True}
    ],
    'leadership': [
        {'title': 'Leadership and Management', 'platform': 'Coursera', 'url': 'https://www.coursera.org/learn/leadership-management', 'level': 'Beginner', 'free': True}
    ],
    'project management': [
        {'title': 'Google Project Management Certificate', 'platform': 'Coursera', 'url': 'https://www.coursera.org/professional-certificates/google-project-management', 'level': 'Beginner', 'free': True}
    ]
}

YOUTUBE_API_KEY = os.getenv('YouTube_API_KEY')
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"

def parse_duration(duration_str):
    """Parse ISO 8601 duration format"""
    hours = re.search(r'(\d+)H', duration_str)
    minutes = re.search(r'(\d+)M', duration_str)
    
    h = int(hours.group(1)) if hours else 0
    m = int(minutes.group(1)) if minutes else 0
    
    if h > 0:
        return f"{h}h {m}m"
    elif m > 0:
        return f"{m}m"
    else:
        return "N/A"

def format_count(count):
    """Format numbers (1000000 -> 1M)"""
    count = int(count)
    if count >= 1000000:
        return f"{count/1000000:.1f}M"
    elif count >= 1000:
        return f"{count/1000:.1f}K"
    return str(count)

def get_video_details(video_ids):
    """Get video duration and views"""
    try:
        params = {
            'key': YOUTUBE_API_KEY,
            'id': ','.join(video_ids),
            'part': 'contentDetails,statistics'
        }
        response = requests.get(YOUTUBE_VIDEO_URL, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            details = {}
            for item in data.get('items', []):
                video_id = item['id']
                details[video_id] = {
                    'duration': parse_duration(item['contentDetails']['duration']),
                    'views': format_count(item.get('statistics', {}).get('viewCount', 0))
                }
            return details
        return {}
    except Exception:
        return {}

def search_youtube_courses(skill, max_results=2):
    """Search YouTube for courses"""
    try:
        params = {
            'key': YOUTUBE_API_KEY,
            'q': f'{skill} tutorial complete course',
            'part': 'snippet',
            'type': 'video',
            'maxResults': max_results,
            'order': 'relevance',
            'videoDuration': 'long'
        }
        
        response = requests.get(YOUTUBE_SEARCH_URL, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            if not data.get('items'):
                return []
            
            courses = []
            video_ids = [item['id']['videoId'] for item in data.get('items', [])]
            video_details = get_video_details(video_ids)
            
            for item in data.get('items', []):
                video_id = item['id']['videoId']
                snippet = item['snippet']
                details = video_details.get(video_id, {})
                
                courses.append({
                    'title': snippet['title'],
                    'platform': 'YouTube',
                    'channel': snippet['channelTitle'],
                    'url': f"https://www.youtube.com/watch?v={video_id}",
                    'level': 'Various',
                    'free': True,
                    'duration': details.get('duration', 'N/A'),
                    'views': details.get('views', 'N/A'),
                    'source': 'YouTube API'
                })
            return courses
        return []
    except Exception:
        return []

def suggest_courses(skills):
   
    suggestions = {}
    
    for s in skills[:5]:
        skill_lower = s.lower().strip()
        courses = []
        
        if skill_lower in COURSE_DATABASE:
            diy_course = COURSE_DATABASE[skill_lower][0]
            courses.append({
                **diy_course,
                'source': 'DIY Database'
            })
        
        if YOUTUBE_API_KEY != "YOUR_YOUTUBE_API_KEY":
            yt_courses = search_youtube_courses(s, max_results=1)
            courses.extend(yt_courses)
        
        if not courses:
            courses = [{
                'title': f'Search for "{s}" courses',
                'platform': 'Multiple',
                'url': f'https://www.coursera.org/search?query={s.replace(" ", "+")}',
                'level': 'Various',
                'free': True,
                'source': 'Fallback'
            }]
        
        suggestions[s] = courses[:2]  
    
    return suggestions

def format_suggestions(suggestions):
    """Format course suggestions for display"""
    if not suggestions:
        return "\n🎉 No skills to learn!\n"
    
    output = "\n" + "="*75 + "\n"
    output += "📚 RECOMMENDED COURSES\n"
    output += "="*75 + "\n\n"
    
    for skill, courses in suggestions.items():
        output += f"🎯 Skill: {skill.upper()}\n"
        output += "-" * 75 + "\n"
        
        for i, course in enumerate(courses, 1):
            output += f"\n  {i}. {course['title']}\n"
            output += f"     Platform: {course['platform']}"
            
            if 'channel' in course:
                output += f" | Channel: {course['channel']}"
            
            output += f"\n     Level: {course['level']}"
            
            if 'duration' in course:
                output += f" | Duration: {course['duration']}"
            
            if 'views' in course:
                output += f" | Views: {course['views']}"
            
            output += f"\n     Free: {'✅ Yes' if course['free'] else '❌ No'} | Source: {course.get('source', 'Unknown')}"
            output += f"\n     URL: {course['url']}\n"
        
        output += "\n"
    
    return output
