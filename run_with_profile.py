#!/usr/bin/env python3
"""
Run Job Application Tailor with User Profile
============================================

This script demonstrates how to use the job application tailor system 
with your own profile information instead of hardcoded examples.

Usage:
1. First, set up your profile using the streamlit app:
   python -m streamlit run streamlit_app.py
   
2. Or, run this script directly with profile data:
   python run_with_profile.py

The system will use your actual information to generate tailored resumes.
"""

import json
import os
from crewai import Crew, Agent, Task
from my_profile import PERSONAL_PROFILE

def load_user_profile_from_file():
    """Load user profile from the streamlit app's saved profiles"""
    try:
        if os.path.exists('user_profiles.json'):
            with open('user_profiles.json', 'r', encoding='utf-8') as f:
                profiles = json.load(f)
                if profiles:
                    # Get the first profile (or you could prompt user to choose)
                    profile_name = list(profiles.keys())[0]
                    print(f"✅ Loading profile: {profile_name}")
                    return profiles[profile_name]
        
        # Fall back to my_profile.py if no streamlit profiles exist
        print("📝 Using profile from my_profile.py")
        return PERSONAL_PROFILE
    
    except Exception as e:
        print(f"❌ Error loading profile: {e}")
        return None

def validate_profile(profile):
    """Validate that required profile fields are filled"""
    required_fields = ['name', 'personal_writeup']
    missing = []
    
    for field in required_fields:
        value = profile.get(field, '')
        if not value or '[' in str(value) or not str(value).strip():
            missing.append(field)
    
    return missing

def run_job_application_with_profile(job_url=None, profile=None):
    """Run the job application process with user profile"""
    
    if profile is None:
        profile = load_user_profile_from_file()
    
    if profile is None:
        print("❌ Could not load user profile!")
        print("💡 Please set up your profile using:")
        print("   1. The streamlit app: python -m streamlit run streamlit_app.py")
        print("   2. Or edit my_profile.py with your information")
        return False
    
    # Validate profile
    missing_fields = validate_profile(profile)
    if missing_fields:
        print(f"⚠️ Missing required profile fields: {', '.join(missing_fields)}")
        print("💡 Please complete your profile setup first.")
        return False
    
    print(f"👤 Running job application for: {profile.get('name')}")
    
    # Use default job URL if none provided
    if not job_url:
        job_url = 'https://jobs.lever.co/AIFund/6c82e23e-d954-4dd8-a734-c0c2c5ee00f1?lever-origin=applied&lever-source%5B%5D=AI+Fund'
    
    # Prepare inputs for CrewAI
    crew_inputs = {
        'job_posting_url': job_url,
        'github_url': profile.get('github_url', ''),
        'personal_writeup': profile.get('personal_writeup', '')
    }
    
    print(f"🔗 Job URL: {job_url}")
    print(f"💼 GitHub: {crew_inputs['github_url'] or 'Not provided'}")
    print(f"📝 Profile length: {len(crew_inputs['personal_writeup'])} characters")
    print()
    
    try:
        # Import and run the job application crew
        from app import job_application_crew
        
        print("🚀 Starting job application generation...")
        print("⏳ This may take a few minutes...")
        
        result = job_application_crew.kickoff(inputs=crew_inputs)
        
        print("✅ Job application generated successfully!")
        print("📄 Check the following files:")
        print("   - tailored_resume.md")
        print("   - interview_materials.md")
        print()
        print("🎯 Your personalized application materials are ready!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error running job application crew: {e}")
        return False

def main():
    """Main function"""
    print("🎯 Job Application Tailor with User Profile")
    print("=" * 50)
    
    # Load and display profile info
    profile = load_user_profile_from_file()
    
    if profile:
        print(f"👤 Profile loaded for: {profile.get('name', 'Unknown')}")
        print(f"📧 Email: {profile.get('email', 'Not set')}")
        print(f"🔗 GitHub: {profile.get('github_url', 'Not set')}")
        print()
        
        # Check if user wants to proceed
        response = input("📋 Proceed with job application generation? (y/N): ").strip().lower()
        
        if response in ['y', 'yes']:
            # Optional: Allow custom job URL
            custom_url = input("🔗 Enter job URL (or press Enter for default): ").strip()
            job_url = custom_url if custom_url else None
            
            success = run_job_application_with_profile(job_url, profile)
            
            if success:
                print("\n🎉 Success! Your tailored application is ready.")
            else:
                print("\n❌ Failed to generate application.")
        else:
            print("👋 Operation cancelled.")
    else:
        print("\n💡 To get started:")
        print("1. Run: python -m streamlit run streamlit_app.py")
        print("2. Set up your profile in the User Profile page")
        print("3. Come back and run this script again")

if __name__ == "__main__":
    main()