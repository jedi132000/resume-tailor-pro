# Job Application Assistant - User Guide

## 🎯 Overview
This application helps you create tailored resumes and practice interviews using AI. The system is now fully user-configurable - no more hardcoded information!

## 🚀 Quick Start

### 1. Setup Your Environment
```bash
# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows

# Install dependencies (if not already done)
pip install -r requirements.txt
```

### 2. Configure Your Profile
```bash
# Start the web application
python -m streamlit run streamlit_app.py
```

1. Open your browser to the displayed URL (usually http://localhost:8501)
2. Go to the "👤 User Profile" page
3. Fill in your information:
   - **Required**: Name, Email, Professional Summary
   - **Optional**: GitHub, LinkedIn, Skills, Experience, etc.
4. Click "💾 Save Profile"

### 3. Use the Job Application Tailor
1. Go to the "🚀 Job Application Tailor" page
2. Upload your current resume
3. Enter the job posting URL
4. Click "Generate Application Materials"
5. Download your tailored resume and interview materials

### 4. Practice Interviews
1. Go to the "🎤 Interview Practice" page
2. Select interview category (Technical, Behavioral, etc.)
3. Answer questions and get AI feedback
4. Review your progress in "📊 Progress Analytics"

## 🛠️ Advanced Usage

### Command Line Job Application Generation
```bash
# Run job application generation with your saved profile
python run_with_profile.py
```

### Multiple User Profiles
- The system supports multiple user profiles
- Each profile is saved separately
- Switch between profiles in the User Profile page

### Profile Management
- **Create**: Go to User Profile → "Create New Profile"
- **Edit**: Select existing profile and modify information
- **Delete**: Select profile and click delete button
- **Export**: Profile data is stored in `user_profiles.json`

## 📁 File Structure

```
taylor_job/
├── streamlit_app.py              # Main web application
├── user_profile_manager.py       # Profile management system
├── my_profile.py                 # Your personal profile (alternative)
├── run_with_profile.py           # CLI application runner
├── interview_manager.py          # Interview practice system
├── interview_analytics.py        # Interview performance analytics
├── validate_resume.py            # Resume validation tools
├── config/
│   ├── agents.yaml              # AI agent configurations
│   └── tasks.yaml               # AI task definitions
├── user_profiles.json           # Saved user profiles (created automatically)
├── interview_sessions/          # Interview practice sessions
└── tailored_resume.md           # Generated resume output
```

## 🔧 Configuration Files

### User Profile (`user_profiles.json`)
Automatically created when you save profiles in the web app:
```json
{
  "John Doe": {
    "name": "John Doe",
    "email": "john@example.com",
    "personal_writeup": "Software Engineer with 5 years...",
    "skills": { ... },
    "work_experience": [ ... ]
  }
}
```

### Personal Profile (`my_profile.py`)
Alternative configuration method - edit this file directly:
```python
PERSONAL_PROFILE = {
    'name': 'Your Name',
    'email': 'your.email@example.com',
    'personal_writeup': 'Your professional summary...',
    # ... more fields
}
```

## 🎨 Customization

### Adding New Interview Categories
Edit `interview_manager.py` to add new question categories:
```python
INTERVIEW_CATEGORIES = {
    "Technical": "technical_questions",
    "Behavioral": "behavioral_questions", 
    "Your New Category": "new_category_questions"
}
```

### Modifying AI Agents
Edit files in the `config/` directory:
- `agents.yaml`: Define AI agent personalities and capabilities
- `tasks.yaml`: Configure what tasks each agent performs

## 🔍 Validation & Quality Control

### Resume Validation
```bash
# Check your resume for fictional content
python validate_resume.py
```

### Profile Validation
The system automatically validates:
- ✅ Required fields are filled
- ✅ No placeholder text remains
- ✅ Email format is valid
- ✅ URLs are properly formatted

## 🐛 Troubleshooting

### Common Issues

**"Missing required fields" error:**
- Go to User Profile page and complete all required fields
- Required: Name, Email, Professional Summary

**"No profiles found":**
- Create a new profile in the User Profile page
- Or edit `my_profile.py` with your information

**CrewAI agents generating fictional content:**
- Ensure your profile has real information
- Check that `personal_writeup` field is properly filled
- Run `python validate_resume.py` to check output

**Streamlit app not starting:**
```bash
# Check if port is in use
lsof -i :8501

# Try a different port
python -m streamlit run streamlit_app.py --server.port 8502
```

## 📊 Analytics & Insights

The system tracks:
- Interview practice sessions
- Answer quality over time
- Skill improvement areas
- Performance by interview category

View analytics in the "📊 Progress Analytics" page.

## 🔒 Privacy & Data Storage

- All data is stored locally on your machine
- No data is sent to external servers (except AI API calls)
- Profile information is stored in `user_profiles.json`
- Interview sessions are stored in `interview_sessions/` directory
- You can delete any data by removing the respective files

## 🆘 Support

For issues or questions:
1. Check this README for troubleshooting steps
2. Validate your profile setup
3. Check console output for error messages
4. Ensure all required dependencies are installed

---

## 🚀 Getting Started Checklist

- [ ] Environment activated
- [ ] Dependencies installed
- [ ] Streamlit app running
- [ ] Profile created and saved
- [ ] Profile validation passed
- [ ] First resume generated successfully
- [ ] Interview practice session completed

**You're ready to go! 🎉**